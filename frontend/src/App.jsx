import { useEffect, useState } from "react";
import LiveCalls from "./LiveCalls";

const SERVER = import.meta.env.DEV ? "http://127.0.0.1:8000" : "";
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