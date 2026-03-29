import os
import datetime
import pickle
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar"]
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CREDENTIALS_PATH = os.path.join(BASE_DIR, "credentials.json")
TOKEN_PATH = os.path.join(BASE_DIR, "token.pkl")


def get_calendar_service():
    creds = None
    if os.path.exists(TOKEN_PATH):
        with open(TOKEN_PATH, "rb") as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, "wb") as token:
            pickle.dump(creds, token)
    return build("calendar", "v3", credentials=creds)


def add_task_to_calendar(task_name, task_date, due_date=None):
    service = get_calendar_service()
    event_date = due_date if due_date else task_date
    if isinstance(event_date, datetime.date) and not isinstance(event_date, datetime.datetime):
        event_date = datetime.datetime.combine(event_date, datetime.time(9, 0))
    start = event_date.isoformat()
    end = (event_date + datetime.timedelta(hours=1)).isoformat()
    event = {
        "summary": task_name,
        "description": "Added from Daily Checklist App",
        "start": {"dateTime": start, "timeZone": "Asia/Kolkata"},
        "end": {"dateTime": end, "timeZone": "Asia/Kolkata"},
        "reminders": {"useDefault": False, "overrides": [{"method": "popup", "minutes": 30}]},
    }
    created_event = service.events().insert(calendarId="primary", body=event).execute()
    print(f"✅ Added to Google Calendar: {task_name}")
    return created_event["id"]


def delete_task_from_calendar(event_id):
    service = get_calendar_service()
    try:
        service.events().delete(calendarId="primary", eventId=event_id).execute()
        print(f"🗑️ Deleted from Google Calendar: {event_id}")
    except Exception as e:
        print(f"Could not delete event: {e}")


def mark_task_done_in_calendar(event_id, task_name):
    service = get_calendar_service()
    try:
        event = service.events().get(calendarId="primary", eventId=event_id).execute()
        event["summary"] = f"✅ {task_name}"
        event["colorId"] = "2"
        service.events().update(calendarId="primary", eventId=event_id, body=event).execute()
        print(f"✅ Marked done in Google Calendar: {task_name}")
    except Exception as e:
        print(f"Could not update event: {e}")


def carry_forward_in_calendar(event_id, task_name, new_date):
    service = get_calendar_service()
    try:
        event = service.events().get(calendarId="primary", eventId=event_id).execute()
        if isinstance(new_date, datetime.date) and not isinstance(new_date, datetime.datetime):
            new_date = datetime.datetime.combine(new_date, datetime.time(9, 0))
        start = new_date.isoformat()
        end = (new_date + datetime.timedelta(hours=1)).isoformat()
        event["summary"] = f"🔄 {task_name} (carried forward)"
        event["start"] = {"dateTime": start, "timeZone": "Asia/Kolkata"}
        event["end"] = {"dateTime": end, "timeZone": "Asia/Kolkata"}
        service.events().update(calendarId="primary", eventId=event_id, body=event).execute()
        print(f"🔄 Carried forward in Google Calendar: {task_name}")
    except Exception as e:
        print(f"Could not carry forward event: {e}")