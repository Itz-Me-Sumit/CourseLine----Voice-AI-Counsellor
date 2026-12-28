$ErrorActionPreference = "Stop"

function Save($path, $text) {
    $full = Join-Path $PSScriptRoot $path
    New-Item -ItemType Directory -Force (Split-Path $full) | Out-Null
    [IO.File]::WriteAllText($full, $text)
}

Save "frontend/src/index.css" @'
:root { --bg: #f7f4ee; --card: #fffdf9; --ink: #1f2a27; --muted: #6b7570; --brand: #14453d; --accent: #c7771a; --line: #e6dfd2; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink); font-family: "Segoe UI", system-ui, sans-serif; }
header { display: flex; justify-content: space-between; align-items: center; background: var(--brand); color: #fff; padding: 14px 32px; font-size: 20px; font-weight: 600; }
header a { color: #fff; font-size: 14px; }
main { max-width: 1180px; margin: 24px auto; padding: 0 16px; }
.stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
.columns { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 24px; }
.stat, .case, .login { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 16px; box-shadow: 0 2px 8px rgba(31, 42, 39, 0.05); }
.stat b { display: block; font-size: 30px; color: var(--brand); }
.case { border-left: 4px solid var(--brand); margin-bottom: 12px; }
.case.waiting { border-left-color: var(--accent); }
.muted { color: var(--muted); font-size: 14px; }
.bubble { max-width: 85%; margin: 8px 0; padding: 8px 12px; border-radius: 12px; background: var(--bg); }
.bubble.agent { margin-left: auto; background: #e3eee9; }
.login { max-width: 380px; margin: 80px auto; text-align: center; }
button, .btn { display: inline-block; margin-top: 8px; padding: 8px 18px; border: 0; border-radius: 8px; background: var(--brand); color: #fff; text-decoration: none; cursor: pointer; }
'@

Save "frontend/src/LiveCalls.jsx" @'
import { useEffect, useState } from "react";

export default function LiveCalls() {
  const [calls, setCalls] = useState([]);

  useEffect(() => {
    const load = () =>
      fetch("/api/calls/")
        .then((res) => (res.ok ? res.json() : Promise.reject()))
        .then((data) => setCalls(data.calls))
        .catch(() => setCalls([]));

    load();
    const timer = setInterval(load, 2000);
    return () => clearInterval(timer);
  }, []);

  return (
    <section>
      <h2>Recent calls</h2>
      {calls.length === 0 && <p className="muted">No calls yet.</p>}
      {calls.map((call) => (
        <div key={call.id} className="case">
          <strong>{call.name || "Unknown caller"}</strong> <span className="muted">{call.phone}</span>
          <div className="muted">{call.course || "Course not known yet"} | Interest: {call.interest}</div>
          {call.messages.map((m) => (
            <div key={m.id} className={`bubble ${m.speaker}`}>{m.text}</div>
          ))}
        </div>
      ))}
    </section>
  );
}
'@

Save "frontend/src/App.jsx" @'
import { useEffect, useState } from "react";
import LiveCalls from "./LiveCalls";

const SERVER = "http://127.0.0.1:8000";
const STATUSES = ["waiting", "assigned", "resolved"];

function resolveCase(id) {
  const token = document.cookie.match(/csrftoken=([^;]+)/)?.[1];
  fetch(`/api/escalations/${id}/resolve/`, {
    method: "POST",
    headers: { "X-CSRFToken": token },
  });
}

export default function App() {
  const [cases, setCases] = useState([]);
  const [error, setError] = useState(false);

  useEffect(() => {
    const load = () =>
      fetch("/api/escalations/")
        .then((res) => (res.ok ? res.json() : Promise.reject()))
        .then((data) => {
          setCases(data.cases);
          setError(false);
        })
        .catch(() => setError(true));

    load();
    const timer = setInterval(load, 3000);
    return () => clearInterval(timer);
  }, []);

  if (error) {
    return (
      <div className="login">
        <h1>CourseLine</h1>
        <p className="muted">Counsellor dashboard</p>
        <a className="btn" href={`${SERVER}/accounts/login/`}>Sign in</a>
      </div>
    );
  }

  return (
    <>
      <header>
        CourseLine
        <a href={`${SERVER}/accounts/logout/`}>Sign out</a>
      </header>
      <main>
        <div className="stats">
          {STATUSES.map((status) => (
            <div key={status} className="stat">
              <b>{cases.filter((c) => c.status === status).length}</b>
              {status}
            </div>
          ))}
        </div>
        <div className="columns">
          <section>
            <h2>Escalations</h2>
            {cases.length === 0 && <p className="muted">No cases yet.</p>}
            {cases.map((c) => (
              <div key={c.id} className={`case ${c.status}`}>
                <strong>{c.name || "Unknown caller"}</strong> <span className="muted">{c.phone}</span>
                {c.summary && <p>{c.summary}</p>}
                <div className="muted">{c.reason} | {c.status} | {c.counsellor || "not assigned"}</div>
                {c.status === "assigned" && (
                  <button onClick={() => resolveCase(c.id)}>Mark resolved</button>
                )}
              </div>
            ))}
          </section>
          <LiveCalls />
        </div>
      </main>
    </>
  );
}
'@

Save "backend/accounts/templates/allauth/layouts/base.html" @'
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block head_title %}{% endblock %} | CourseLine</title>
  <style>
    body { margin: 0; background: #f7f4ee; color: #1f2a27; font-family: "Segoe UI", system-ui, sans-serif; }
    main { max-width: 380px; margin: 56px auto; padding: 28px; background: #fffdf9; border: 1px solid #e6dfd2; border-radius: 12px; }
    h1, a { color: #14453d; }
    input:not([type=checkbox]):not([type=hidden]) { display: block; width: 100%; box-sizing: border-box; margin-top: 4px; padding: 10px; border: 1px solid #e6dfd2; border-radius: 8px; }
    button { width: 100%; padding: 10px; border: 0; border-radius: 8px; background: #14453d; color: #fff; cursor: pointer; }
  </style>
  {% block extra_head %}{% endblock %}
</head>
<body>
  <main>
    <strong>CourseLine</strong>
    {% block content %}{% endblock %}
  </main>
  {% block extra_body %}{% endblock %}
</body>
</html>
'@

$index = Join-Path $PSScriptRoot "frontend/index.html"
$html = [IO.File]::ReadAllText($index).Replace("<title>frontend</title>", "<title>CourseLine</title>")
[IO.File]::WriteAllText($index, $html)
Write-Host "UI updated."