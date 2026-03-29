const today = new Date();
const tomorrow = new Date(today);
tomorrow.setDate(tomorrow.getDate() + 1);

const fmt = d => d.toISOString().split("T")[0];
const todayStr = fmt(today);
const tomorrowStr = fmt(tomorrow);

// Set dates
document.getElementById("task-date").value = todayStr;
document.getElementById("today-date").textContent = today.toLocaleDateString("en-IN", {
    weekday: "long", year: "numeric", month: "long", day: "numeric"
});
document.getElementById("tomorrow-date").textContent = tomorrow.toLocaleDateString("en-IN", {
    weekday: "long", year: "numeric", month: "long", day: "numeric"
});
document.getElementById("sidebar-date").textContent = today.toLocaleDateString("en-IN", {
    weekday: "long", day: "numeric", month: "long", year: "numeric"
});

// Load on start
loadToday();
loadTomorrow();
loadOverdue();

function showSection(name) {
    document.querySelectorAll(".section").forEach(s => s.classList.remove("active"));
    document.querySelectorAll(".nav-item").forEach(n => n.classList.remove("active"));
    document.getElementById("section-" + name).classList.add("active");
    event.target.classList.add("active");
}

async function loadToday() {
    const res = await fetch(`/api/tasks?date=${todayStr}`);
    const tasks = await res.json();
    const total = tasks.length;
    const done = tasks.filter(t => t.status === "done").length;
    const pending = total - done;
    document.getElementById("today-stats").innerHTML = `
        <div class="stat-card"><div class="stat-number">${total}</div><div class="stat-label">Total</div></div>
        <div class="stat-card"><div class="stat-number" style="color:#48bb78">${done}</div><div class="stat-label">Done</div></div>
        <div class="stat-card"><div class="stat-number" style="color:#f6ad55">${pending}</div><div class="stat-label">Pending</div></div>
    `;
    renderTasks("today-list", tasks, false);
}

async function loadTomorrow() {
    const res = await fetch(`/api/tasks?date=${tomorrowStr}`);
    const tasks = await res.json();
    renderTasks("tomorrow-list", tasks, false);
}

async function loadOverdue() {
    const res = await fetch(`/api/tasks/overdue`);
    const tasks = await res.json();
    renderTasks("overdue-list", tasks, true);
}

function renderTasks(containerId, tasks, isOverdue) {
    const el = document.getElementById(containerId);
    if (tasks.length === 0) {
        el.innerHTML = `<div class="empty"><div class="empty-icon">${isOverdue ? "🎉" : "📭"}</div>${isOverdue ? "No overdue tasks!" : "No tasks here yet."}</div>`;
        return;
    }
    el.innerHTML = tasks.map(task => `
        <div class="task-item ${task.status === "done" ? "done" : ""} ${isOverdue ? "overdue-item" : ""}" id="task-${task.id}">
            <div class="checkbox ${task.status === "done" ? "checked" : ""}" onclick="markDone(${task.id})">
                ${task.status === "done" ? "✓" : ""}
            </div>
            <div class="task-info">
                <div class="task-name">${task.task_name}</div>
                <div class="task-meta">
                    ${task.due_date ? `<span>⏰ ${task.due_date}</span>` : ""}
                    <span>📅 ${task.task_date}</span>
                </div>
            </div>
            <span class="badge ${task.status === "done" ? "badge-done" : isOverdue ? "badge-overdue" : "badge-pending"}">
                ${task.status === "done" ? "✅ Done" : isOverdue ? "⚠️ Overdue" : "⏳ Pending"}
            </span>
            <div class="task-actions">
                <button class="btn-icon" onclick="deleteTask(${task.id})" title="Delete">🗑️</button>
            </div>
        </div>
    `).join("");
}

async function addTask() {
    const task_name = document.getElementById("task-name").value.trim();
    const due_date = document.getElementById("due-date").value;
    const task_date = document.getElementById("task-date").value;

    if (!task_name) { showToast("⚠️ Please enter a task name!"); return; }

    const res = await fetch("/api/tasks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ task_name, due_date, task_date })
    });

    if (res.ok) {
        document.getElementById("task-name").value = "";
        document.getElementById("due-date").value = "";
        showToast("✅ Task added to calendar!");
        loadToday();
        loadTomorrow();
    } else {
        showToast("❌ Failed to add task");
    }
}

async function markDone(taskId) {
    const res = await fetch(`/api/tasks/${taskId}/done`, { method: "PATCH" });
    if (res.ok) {
        showToast("✅ Task marked as done!");
        loadToday();
        loadTomorrow();
        loadOverdue();
    }
}

async function deleteTask(taskId) {
    if (!confirm("Delete this task?")) return;
    const res = await fetch(`/api/tasks/${taskId}`, { method: "DELETE" });
    if (res.ok) {
        showToast("🗑️ Task deleted!");
        loadToday();
        loadTomorrow();
        loadOverdue();
    }
}

async function carryForward() {
    const res = await fetch("/api/carry-forward", { method: "POST" });
    const data = await res.json();
    showToast("🔄 " + data.message);
    loadToday();
    loadTomorrow();
}

function showToast(msg) {
    const toast = document.getElementById("toast");
    toast.textContent = msg;
    toast.classList.add("show");
    setTimeout(() => toast.classList.remove("show"), 3000);
}