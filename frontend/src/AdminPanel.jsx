import { useEffect, useState } from "react";

const GROUPS = [
  ["counsellor", "Counsellors"],
  ["manager", "Course managers"],
];

function post(url, body) {
  const token = document.cookie.match(/csrftoken=([^;]+)/)?.[1];
  return fetch(url, {
    method: "POST",
    headers: { "X-CSRFToken": token, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  }).then((res) => res.json());
}

export default function AdminPanel() {
  const [team, setTeam] = useState([]);
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("counsellor");
  const [note, setNote] = useState("");

  const load = () =>
    fetch("/api/team/")
      .then((res) => (res.ok ? res.json() : Promise.reject()))
      .then((data) => setTeam(data.team))
      .catch(() => setNote("Could not load the users."));

  useEffect(() => {
    load();
    const timer = setInterval(load, 5000);
    return () => clearInterval(timer);
  }, []);

  const send = (url, body) =>
    post(url, body)
      .then((data) => {
        setNote(data.error || (data.mail_sent === false ? "Saved, but the mail failed." : "Saved."));
        load();
      })
      .catch(() => setNote("Something went wrong."));

  const add = (e) => {
    e.preventDefault();
    send("/api/team/", { email, role });
    setEmail("");
  };

  const toggle = (u) => {
    if (u.approved && !window.confirm(`Remove access for ${u.email}?`)) return;
    send(`/api/team/${u.id}/`, { approved: !u.approved });
  };

  const remove = (u) => {
    if (!window.confirm(`Delete ${u.email} permanently? This cannot be undone.`)) return;
    send(`/api/team/${u.id}/`, { delete: true });
  };

  return (
    <section className="team">
      <h2>Add a person</h2>
      <form className="user-form" onSubmit={add}>
        <input type="email" value={email} required placeholder="person@gmail.com" onChange={(e) => setEmail(e.target.value)} />
        <select value={role} onChange={(e) => setRole(e.target.value)}>
          <option value="counsellor">Counsellor</option>
          <option value="manager">Course manager</option>
        </select>
        <button type="submit">Create account</button>
        <span className="muted">{note}</span>
      </form>

      <div className="columns">
        {GROUPS.map(([key, title]) => {
          const people = team.filter((u) => u.role === key);
          return (
            <div key={key}>
              <h3>{title} ({people.length})</h3>
              {people.length === 0 && <p className="muted">Nobody yet.</p>}
              {people.map((u) => (
                <div key={u.id} className={`case ${u.approved ? "" : "waiting"}`}>
                  <strong>{u.email}</strong>
                  <div className="muted">{u.approved ? "Approved" : "Waiting for approval"}</div>
                  {key === "counsellor" && u.approved && (
                    <div className="add">
                      <label>
                        <input type="checkbox" checked={u.available} onChange={(e) => send(`/api/team/${u.id}/`, { available: e.target.checked })} /> Taking cases
                      </label>
                      <span className="muted">Open: {u.open}</span>
                      <label>
                        Limit <input className="limit" type="number" min="1" max="50" key={u.limit} defaultValue={u.limit} onBlur={(e) => Number(e.target.value) !== u.limit && send(`/api/team/${u.id}/`, { limit: Number(e.target.value) })} />
                      </label>
                    </div>
                  )}
                  <div className="actions">
                    <button className={u.approved ? "ghost" : ""} onClick={() => toggle(u)}>{u.approved ? "Remove access" : "Approve"}</button>
                    <button className="danger" onClick={() => remove(u)}>Delete</button>
                  </div>
                </div>
              ))}
            </div>
          );
        })}
      </div>
    </section>
  );
}
