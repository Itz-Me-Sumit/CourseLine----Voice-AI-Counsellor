import { useEffect, useState } from "react";
import LiveCalls from "./LiveCalls";
import Landing from "./Landing";
import AdminPanel from "./AdminPanel";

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
  const [error, setError] = useState(null);

  useEffect(() => {
    const load = () =>
      fetch("/api/escalations/")
        .then((res) => {
          // A redirect means signed out, 403 means not approved
          if (res.redirected || res.status === 403) return setError(true);
          if (!res.ok) return Promise.reject();
          return res.json().then((data) => {
            setCases(data.cases);
            setError(false);
          });
        })
        // Temporary failure: keep the screen that is already open
        .catch(() => setError((previous) => previous ?? true));

    load();
    const timer = setInterval(load, 3000);
    return () => clearInterval(timer);
  }, []);

  if (error === null) return null;
  if (error) return <Landing server={SERVER} />;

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
        <AdminPanel />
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