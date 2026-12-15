import mysql.connector
from calendar_sync import (
    add_task_to_calendar,
    mark_task_done_in_calendar,
    carry_forward_in_calendar,
    delete_task_from_calendar,
)
import datetime
import os


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "checklist_db"),
    )


def add_task(task_name, due_date, task_date):
    conn = get_connection()
    cursor = conn.cursor()
    due_date_str = due_date.strftime("%Y-%m-%d %H:%M:%S") if due_date else None
    task_date_str = task_date.strftime("%Y-%m-%d")
    event_id = add_task_to_calendar(task_name, task_date, due_date)
    cursor.execute(
        "INSERT INTO tasks (task_name, due_date, task_date, google_event_id) VALUES (%s, %s, %s, %s)",
        (task_name, due_date_str, task_date_str, event_id)
    )
    conn.commit()
    conn.close()


def get_tasks(date=None):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    if date:
        cursor.execute(
            "SELECT id, task_name, due_date, status, task_date, google_event_id FROM tasks WHERE task_date = %s ORDER BY id",
            (date,)
        )
    else:
        cursor.execute(
            "SELECT id, task_name, due_date, status, task_date, google_event_id FROM tasks ORDER BY task_date, id"
        )
    tasks = cursor.fetchall()
    conn.close()
    for task in tasks:
        if task["due_date"]:
            task["due_date"] = task["due_date"].strftime("%Y-%m-%d %H:%M")
        if task["task_date"]:
            task["task_date"] = task["task_date"].strftime("%Y-%m-%d")
    return tasks


def get_overdue_tasks():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    today = datetime.date.today().isoformat()
    cursor.execute(
        "SELECT id, task_name, due_date, status, task_date, google_event_id FROM tasks WHERE task_date < %s AND status = 'pending' ORDER BY task_date, id",
        (today,)
    )
    tasks = cursor.fetchall()
    conn.close()
    for task in tasks:
        if task["due_date"]:
            task["due_date"] = task["due_date"].strftime("%Y-%m-%d %H:%M")
        if task["task_date"]:
            task["task_date"] = task["task_date"].strftime("%Y-%m-%d")
    return tasks


def mark_task_done(task_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT google_event_id, task_name FROM tasks WHERE id=%s", (task_id,))
    row = cursor.fetchone()
    cursor.execute("UPDATE tasks SET status='done' WHERE id=%s", (task_id,))
    conn.commit()
    conn.close()
    if row and row[0]:
        mark_task_done_in_calendar(row[0], row[1])


def delete_task(task_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT google_event_id FROM tasks WHERE id=%s", (task_id,))
    row = cursor.fetchone()
    cursor.execute("DELETE FROM tasks WHERE id=%s", (task_id,))
    conn.commit()
    conn.close()
    if row and row[0]:
        delete_task_from_calendar(row[0])


def carry_forward_pending(today, tomorrow):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT task_name, due_date, google_event_id FROM tasks WHERE task_date=%s AND status='pending'",
        (today.isoformat(),)
    )
    pending = cursor.fetchall()
    for task_name, due_date, event_id in pending:
        new_event_id = add_task_to_calendar(task_name, tomorrow, due_date)
        cursor.execute(
            "INSERT INTO tasks (task_name, due_date, task_date, google_event_id) VALUES (%s, %s, %s, %s)",
            (task_name, due_date, tomorrow.isoformat(), new_event_id)
        )
        if event_id:
            carry_forward_in_calendar(event_id, task_name, tomorrow)
    conn.commit()
    conn.close()


def auto_add_tomorrow(today, tomorrow, default_tasks):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM tasks WHERE task_date=%s AND status='pending'",
        (today.isoformat(),)
    )
    pending_count = cursor.fetchone()[0]
    if pending_count == 0:
        for task_name in default_tasks:
            event_id = add_task_to_calendar(task_name, tomorrow)
            cursor.execute(
                "INSERT INTO tasks (task_name, task_date, google_event_id) VALUES (%s, %s, %s)",
                (task_name, tomorrow.isoformat(), event_id)
            )
        conn.commit()
    conn.close()