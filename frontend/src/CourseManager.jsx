import { useEffect, useState } from "react";

const EMPTY = {
  name: "", category: "programming", level: "beginner", fees: "", duration_weeks: "",
  next_batch_date: "", end_date: "", language: "English and Hindi", description: "",
  skills: "", audience: "", guidance: "", has_recordings: true, is_active: true,
};

const TEXT_AREAS = [
  ["description", "Short description", "One or two lines about the course"],
  ["skills", "Topics, subjects or skills", "History, polity, economy, CSAT"],
  ["audience", "Who is it for", "Graduates preparing for civil services"],
  ["guidance", "What a student should know", "How to prepare before and during the course"],
];

export default function CourseManager() {
  const [data, setData] = useState({ courses: [], categories: [], levels: [] });
  const [form, setForm] = useState(EMPTY);
  const [editing, setEditing] = useState(null);
  const [note, setNote] = useState("");

  const load = () =>
    fetch("/api/courses/")
      .then((res) => (res.ok ? res.json() : Promise.reject()))
      .then(setData)
      .catch(() => setNote("Could not load the courses."));

  useEffect(() => {
    load();
  }, []);

  const change = (e) => {
    const { name, type, value, checked } = e.target;
    setForm({ ...form, [name]: type === "checkbox" ? checked : value });
  };

  const reset = () => {
    setForm(EMPTY);
    setEditing(null);
  };

  const edit = (course) => {
    const values = Object.keys(EMPTY).map((key) => [key, course[key] ?? ""]);
    setForm(Object.fromEntries(values));
    setEditing(course.id);
    setNote("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const save = (e) => {
    e.preventDefault();
    const token = document.cookie.match(/csrftoken=([^;]+)/)?.[1];
    fetch(editing ? `/api/courses/${editing}/` : "/api/courses/", {
      method: "POST",
      headers: { "X-CSRFToken": token, "Content-Type": "application/json" },
      body: JSON.stringify(form),
    })
      .then((res) => res.json())
      .then((result) => {
        if (!result.course) {
          const errors = Object.entries(result.errors || {}).map(([field, list]) => `${field}: ${list.join(" ")}`);
          return setNote(errors.join(" | ") || result.error);
        }
        setNote(`Saved ${result.course.name}.`);
        reset();
        load();
      })
      .catch(() => setNote("Something went wrong."));
  };

  const label = (pairs, value) => pairs.find(([key]) => key === value)?.[1] || value;
  const input = (name, title, props) => (
    <label>
      {title}
      <input name={name} value={form[name]} onChange={change} {...props} />
    </label>
  );
  const select = (name, title, pairs) => (
    <label>
      {title}
      <select name={name} value={form[name]} onChange={change}>
        {pairs.map(([key, text]) => <option key={key} value={key}>{text}</option>)}
      </select>
    </label>
  );

  return (
    <section className="team">
      <h2>{editing ? "Edit course" : "Add a course"}</h2>
      <form className="course-form" onSubmit={save}>
        {input("name", "Course name", { required: true, maxLength: 150 })}
        {select("category", "Course type", data.categories)}
        {select("level", "Experience level", data.levels)}
        {input("fees", "Fees (rupees)", { type: "number", min: 0, required: true })}
        {input("duration_weeks", "Duration (weeks)", { type: "number", min: 1, required: true })}
        {input("language", "Language", { required: true, maxLength: 50 })}
        {input("next_batch_date", "Start date", { type: "date" })}
        {input("end_date", "End date (optional)", { type: "date" })}
        {TEXT_AREAS.map(([name, title, hint]) => (
          <label key={name} className="wide">
            {title}
            <textarea name={name} value={form[name]} placeholder={hint} rows="2" onChange={change} />
          </label>
        ))}
        <label className="check">
          <input type="checkbox" name="has_recordings" checked={form.has_recordings} onChange={change} />
          Recordings available
        </label>
        <label className="check">
          <input type="checkbox" name="is_active" checked={form.is_active} onChange={change} />
          Published (the AI agent can suggest it)
        </label>
        <div className="wide add">
          <button type="submit">{editing ? "Save changes" : "Add course"}</button>
          {editing && <button type="button" onClick={reset}>Cancel</button>}
          <span className="muted">{note}</span>
        </div>
      </form>

      <h2>Courses ({data.courses.length})</h2>
      <div className="scroll">
        <table>
          <thead>
            <tr><th>Course</th><th>Type</th><th>Fees</th><th>Start</th><th>Status</th><th></th></tr>
          </thead>
          <tbody>
            {data.courses.map((c) => (
              <tr key={c.id}>
                <td>{c.name}{!c.is_active && <span className="muted"> (hidden)</span>}</td>
                <td>{label(data.categories, c.category)}</td>
                <td>{Number(c.fees)}</td>
                <td>{c.next_batch_date || "-"}</td>
                <td>{c.status.replaceAll("_", " ")}</td>
                <td><button onClick={() => edit(c)}>Edit</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
