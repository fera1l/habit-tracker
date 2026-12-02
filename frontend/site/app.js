// app.js — фронтенд трекера привычек.
// Все запросы идут на тот же хост (nginx), а тот маршрутизирует:
//   /api/habits* -> habits-api,  /api/stats* -> stats-api

const listEl = document.getElementById("habit-list");
const statsEl = document.getElementById("stats-output");
const form = document.getElementById("add-form");
const nameInput = document.getElementById("habit-name");

async function api(path, options = {}) {
    const res = await fetch(path, {
        headers: { "Content-Type": "application/json" },
        ...options,
    });
    if (!res.ok) throw new Error("HTTP " + res.status);
    return res.json();
}

async function loadHabits() {
    const habits = await api("/api/habits");
    listEl.innerHTML = "";
    for (const h of habits) {
        const li = document.createElement("li");
        if (h.done_today) li.classList.add("done");
        li.innerHTML =
            '<span class="name"></span>' +
            '<span class="streak"></span>' +
            '<button class="btn-check">' + (h.done_today ? "Снять ✓" : "Сделано!") + "</button>" +
            '<button class="btn-del">✕</button>';
        li.querySelector(".name").textContent = h.name;
        li.querySelector(".streak").textContent = "🔥 " + h.current_streak + " дн.";
        li.querySelector(".btn-check").onclick = () => toggleHabit(h);
        li.querySelector(".btn-del").onclick = () => deleteHabit(h);
        listEl.appendChild(li);
    }
    if (habits.length === 0) {
        listEl.innerHTML = "<li><span class='name'>Пока пусто — добавь первую привычку</span></li>";
    }
}

async function loadStats() {
    try {
        const stats = await api("/api/stats");
        statsEl.textContent = JSON.stringify(stats, null, 2);
    } catch (e) {
        statsEl.textContent = "stats-api не отвечает: " + e;
    }
}

async function toggleHabit(h) {
    if (h.done_today) {
        await api("/api/habits/" + h.id + "/check/today", { method: "DELETE" });
    } else {
        await api("/api/habits/" + h.id + "/check", { method: "POST", body: "{}" });
    }
    refresh();
}

async function deleteHabit(h) {
    if (!confirm('Удалить привычку "' + h.name + '"?')) return;
    await api("/api/habits/" + h.id, { method: "DELETE" });
    refresh();
}

form.onsubmit = async (e) => {
    e.preventDefault();
    const name = nameInput.value.trim();
    if (!name) return;
    await api("/api/habits", { method: "POST", body: JSON.stringify({ name }) });
    nameInput.value = "";
    refresh();
};

function refresh() {
    loadHabits().catch((e) => (statsEl.textContent = "Ошибка: " + e));
    loadStats();
}

refresh();
