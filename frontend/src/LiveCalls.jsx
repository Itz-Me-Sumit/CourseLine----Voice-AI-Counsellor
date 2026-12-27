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
      {calls.map((call) => (
        <div key={call.id} className="case">
          <strong>{call.name || "Unknown caller"}</strong> ({call.phone})
          <small>Course: {call.course || "not known yet"} | Interest: {call.interest}</small>
          {call.messages.map((m) => (
            <p key={m.id}><b>{m.speaker === "agent" ? "Agent" : "Caller"}:</b> {m.text}</p>
          ))}
        </div>
      ))}
    </section>
  );
}