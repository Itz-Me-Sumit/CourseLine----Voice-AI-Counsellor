import { useEffect, useState } from "react";

function resolveCase(id) {
  const token = document.cookie.match(/csrftoken=([^;]+)/)?.[1];
  fetch(`/api/escalations/${id}/resolve/`, {
    method: "POST",
    headers: { "X-CSRFToken": token },
  });
}

export default function Students() {
  const [students, setStudents] = useState([]);
  const [selected, setSelected] = useState(null);
  const [showChat, setShowChat] = useState(false);

  useEffect(() => {
    const load = () =>
      fetch("/api/students/")
        .then((res) => (res.ok ? res.json() : Promise.reject()))
        .then((data) => setStudents(data.students))
        .catch(() => {});

    load();
    const timer = setInterval(load, 3000);
    return () => clearInterval(timer);
  }, []);

  const student = students.find((s) => s.id === selected) || students[0];
  if (!student) return <p className="muted">No students yet.</p>;

  const pick = (id) => {
    setSelected(id);
    setShowChat(false);
  };

  return (
    <div className="students">
      <aside>
        {students.map((s) => (
          <button key={s.id} className={`student ${s.id === student.id ? "active" : ""}`} onClick={() => pick(s.id)}>
            <strong>{s.name || "Unknown caller"}</strong>
            <span className="muted">{s.phone}</span>
            <span className="muted">{s.cases.find((c) => c.status !== "resolved")?.status || "no open case"}</span>
          </button>
        ))}
      </aside>

      <section className="detail">
        <div className="detail-top">
          <div>
            <h2>{student.name || "Unknown caller"}</h2>
            <div className="muted">
              {student.phone} | course: {student.course || "not chosen"} | interest: {student.interest}
              {student.goal && ` | goal: ${student.goal}`}
            </div>
          </div>
          <button onClick={() => setShowChat(!showChat)}>{showChat ? "View summary" : "View chat"}</button>
        </div>

        {student.cases.map((c) => (
          <div key={c.id} className={`case ${c.status}`}>
            <div className="muted">{c.reason} | {c.status} | {c.counsellor || "not assigned"}</div>
            {c.can_resolve && <button onClick={() => resolveCase(c.id)}>Mark resolved</button>}
          </div>
        ))}

        {student.calls.map((call) => (
          <div key={call.id}>
            <h3>{new Date(call.started_at).toLocaleString()}</h3>
            {showChat ? (
              call.messages.map((m) => (
                <div key={m.id} className={`bubble ${m.speaker}`}>{m.text}</div>
              ))
            ) : (
              <p>{call.summary || "No summary yet. It is written when the call ends."}</p>
            )}
          </div>
        ))}
      </section>
    </div>
  );
}
