import { useEffect, useState } from "react";

function post(url, body) {
  const token = document.cookie.match(/csrftoken=([^;]+)/)?.[1];
  return fetch(url, {
    method: "POST",
    headers: { "X-CSRFToken": token, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  }).then((res) => res.json());
}

export default function AdminPanel() {
  const [isAdmin, setIsAdmin] = useState(false);
  const [team, setTeam] = useState([]);
  const [email, setEmail] = useState("");
  const [note, setNote] = useState("");

  const load = () =>
    fetch("/api/team/")
      .then((res) => (res.ok ? res.json() : Promise.reject()))
      .then((data) => setTeam(data.team))
      .catch(() => setNote("Could not load the team."));

  useEffect(() => {
    fetch("/api/me/")
      .then((res) => res.json())
      .then((data) => setIsAdmin(data.is_admin))
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!isAdmin) return;
    load();
    const timer = setInterval(load, 5000);
    return () => clearInterval(timer);
  }, [isAdmin]);

  if (!isAdmin) return null;

  const send = (url, body) =>
    post(url, body)
      .then((data) => {
        setNote(data.error || (data.mail_sent === false ? "Saved, but the mail failed." : "Saved."));
        load();
      })
      .catch(() => setNote("Something went wrong."));

  const add = () => {
    send("/api/team/", { email });
    setEmail("");
  };

  return (
    <section className="team">
      <h2>Counsellors</h2>
      <div className="add">
        <input type="email" value={email} placeholder="counsellor@gmail.com" onChange={(e) => setEmail(e.target.value)} />
        <button onClick={add}>Add counsellor</button>
        <span className="muted">{note}</span>
      </div>
      <div className="scroll">
        <table>
          <thead>
            <tr><th>Email</th><th>Access</th><th>Taking cases</th><th>Open</th><th>Limit</th></tr>
          </thead>
          <tbody>
            {team.map((u) => (
              <tr key={u.id}>
                <td>{u.email}</td>
                <td>
                  <button onClick={() => (!u.approved || window.confirm(`Remove access for ${u.email}?`)) && send(`/api/team/${u.id}/`, { approved: !u.approved })}>
                    {u.approved ? "Remove access" : "Approve"}
                  </button>
                </td>
                <td>
                  <input type="checkbox" checked={u.available} disabled={!u.approved} onChange={(e) => send(`/api/team/${u.id}/`, { available: e.target.checked })} />
                </td>
                <td>{u.open}</td>
                <td>
                  <input type="number" min="1" max="50" key={u.limit} defaultValue={u.limit} onBlur={(e) => Number(e.target.value) !== u.limit && send(`/api/team/${u.id}/`, { limit: Number(e.target.value) })} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {team.length === 0 && <p className="muted">No counsellors yet. Add one by email above.</p>}
      </div>
    </section>
  );
}
