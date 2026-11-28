/*
 * FaithWalk front end <-> backend connection.
 * Add to each page, just before </body>:  <script src="js/api.js"></script>
 */

const API_BASE = "http://127.0.0.1:5000/api";
const TOKEN_KEY = "faithwalk_token";

// Wrapper around fetch: adds the login token and turns server errors into readable messages.
async function api(path, { method = "GET", body = null } = {}) {
  const headers = { "Content-Type": "application/json" };
  const token = localStorage.getItem(TOKEN_KEY);
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const response = await fetch(API_BASE + path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.error || "Something went wrong. Please try again.");
  }
  return data;
}

function isLoggedIn() {
  return localStorage.getItem(TOKEN_KEY) !== null;
}

async function logout() {
  try {
    await api("/auth/logout", { method: "POST" });
  } catch (_) {
    // Even if the server is unreachable, forget the token on this device.
  }
  localStorage.removeItem(TOKEN_KEY);
}

// ----- Login page -----
// Needs these element ids: username, password (inputs), loginBtn, signupBtn.
function initLoginPage() {
  const usernameInput = document.getElementById("username");
  const passwordInput = document.getElementById("password");
  const loginBtn = document.getElementById("loginBtn");
  const signupBtn = document.getElementById("signupBtn");
  if (!usernameInput || !passwordInput) return;

  const credentials = () => ({
    username: usernameInput.value.trim(),
    password: passwordInput.value,
  });

  async function submit(path) {
    try {
      const data = await api(path, { method: "POST", body: credentials() });
      localStorage.setItem(TOKEN_KEY, data.token);
      window.location.href = "FaithWalk.html"; // change to your home page's file name if different
    } catch (err) {
      alert(err.message);
    }
  }

  if (loginBtn) loginBtn.addEventListener("click", () => submit("/auth/login"));
  if (signupBtn) signupBtn.addEventListener("click", () => submit("/auth/signup"));
}

// ----- Shared helpers -----

function makeElement(tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text) el.textContent = text;
  return el;
}

// Stored times look like "2026-11-08 09:00". Replacing the space makes them parse in every browser.
function parseStoredDate(value) {
  return new Date(value.replace(" ", "T"));
}

// ----- Events page -----
// Needs a container with id="events-list".

function buildEventRow(ev) {
  const row = makeElement("article", "event-row");

  const start = parseStoredDate(ev.starts_at);
  const time = start.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });
  row.appendChild(makeElement("div", "event-time", time));

  const info = makeElement("div", "event-info");
  info.appendChild(makeElement("h3", "", ev.title));
  if (ev.location) info.appendChild(makeElement("p", "event-location", ev.location));
  if (ev.description) info.appendChild(makeElement("p", "", ev.description));
  row.appendChild(info);

  return row;
}

// Groups events under a heading for each day, in the order the server sends them.
function renderEvents(container, events) {
  container.replaceChildren();

  if (events.length === 0) {
    container.textContent = "No upcoming events yet. Check back soon.";
    return;
  }

  let currentDay = null;
  let dayEvents = null;

  events.forEach((ev) => {
    const day = ev.starts_at.slice(0, 10); // "YYYY-MM-DD"
    if (day !== currentDay) {
      currentDay = day;
      const group = makeElement("section", "day-group");
      const label = parseStoredDate(ev.starts_at).toLocaleDateString([], {
        weekday: "long",
        month: "long",
        day: "numeric",
      });
      group.appendChild(makeElement("h2", "day-label", label));
      dayEvents = makeElement("div", "day-events");
      group.appendChild(dayEvents);
      container.appendChild(group);
    }
    dayEvents.appendChild(buildEventRow(ev));
  });
}

async function loadEvents() {
  const container = document.getElementById("events-list");
  if (!container) return;

  try {
    const data = await api("/events");
    renderEvents(container, data.events);
  } catch (err) {
    container.textContent = "Could not load events right now. Please try again later.";
  }
}

// ----- Teachings page -----
// Needs a container with id="teachings-list".

function buildTeachingCard(t, index) {
  const card = makeElement("article", "teaching-card");
  card.appendChild(makeElement("span", "teaching-number", String(index + 1).padStart(2, "0")));
  if (t.scripture) card.appendChild(makeElement("p", "teaching-scripture", t.scripture));
  card.appendChild(makeElement("h3", "", t.title));
  return card;
}

async function loadTeachings() {
  const container = document.getElementById("teachings-list");
  if (!container) return;

  try {
    const data = await api("/teachings");
    if (data.teachings.length === 0) {
      container.textContent = "No teachings yet. Check back soon.";
      return;
    }
    container.replaceChildren(...data.teachings.map(buildTeachingCard));
  } catch (err) {
    container.textContent = "Could not load teachings right now. Please try again later.";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  initLoginPage();
  loadEvents();
  loadTeachings();
});