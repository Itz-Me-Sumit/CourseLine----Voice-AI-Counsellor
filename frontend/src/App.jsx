import { useEffect, useState } from "react";
import LiveCalls from "./LiveCalls";

const LOGIN_URL = "http://127.0.0.1:8000/accounts/google/login/";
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
    const timer = setInterval(load, 3000); // refresh every 3 seconds
    return () => clearInterval(timer);
  }, []);

  return (
    <>
      <header>CourseLine</header>
      <main>
        <LiveCalls />
        <h2>Escalations</h2>
        {error ? (
          <p><a href={LOGIN_URL}>Sign in with an approved account</a></p>
        ) : (
          <>
            <div className="stats">
              {STATUSES.map((status) => (
                <div key={status} className="stat">
                  <b>{cases.filter((c) => c.status === status).length}</b>
                  {status}
                </div>
              ))}
            </div>
            {cases.length === 0 && <p>No cases yet.</p>}
            {cases.map((c) => (
              <div key={c.id} className={`case ${c.status}`}>
                <strong>{c.name || "Unknown caller"}</strong> ({c.phone}) {c.summary && <p>{c.summary}</p>}
                <small>{c.reason} | {c.status} | {c.counsellor || "not assigned"}</small>
                {c.status === "assigned" && (
                  <button onClick={() => resolveCase(c.id)}>Mark resolved</button>
                )}
              </div>
            ))}
          </>
        )}
      </main>
    </>
  );
}