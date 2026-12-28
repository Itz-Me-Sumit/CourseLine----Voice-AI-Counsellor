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