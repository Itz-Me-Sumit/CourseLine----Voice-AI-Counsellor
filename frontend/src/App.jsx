import { useEffect, useState } from "react";
import Students from "./Students";
import Landing from "./Landing";
import AdminPanel from "./AdminPanel";
import CourseManager from "./CourseManager";

const SERVER = import.meta.env.DEV ? "http://127.0.0.1:8000" : "";
const STATUSES = ["waiting", "assigned", "resolved"];

export default function App() {
  const [cases, setCases] = useState([]);
  const [error, setError] = useState(null);
  const [me, setMe] = useState({});
  const [tab, setTab] = useState("cases");

  useEffect(() => {
    if (error !== false) return;
    fetch("/api/me/")
      .then((res) => res.json())
      .then(setMe)
      .catch(() => {});
  }, [error]);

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

  // A course manager has no cases, so only the courses screen is shown
  const view = me.is_manager ? "courses" : tab;

  const role = me.is_admin ? "Admin" : me.is_manager ? "Course manager" : "Counsellor";
  const tabs = [["cases", "Students"], ["courses", "Courses"]];
  if (me.is_admin) tabs.push(["users", "Manage users"]);
  const showTabs = !me.is_manager && (me.can_manage_courses || me.is_admin);

  return (
    <div className="shell">
      <header className="side">
        <div className="brand">CourseLine</div>
        <nav>
          {showTabs && tabs.map(([key, text]) => (
            <button key={key} className={view === key ? "on" : ""} onClick={() => setTab(key)}>{text}</button>
          ))}
        </nav>
        <div className="who">
          <strong>{role}</strong>
          <span>{me.email}</span>
          <a href={`${SERVER}/accounts/logout/`}>Sign out</a>
        </div>
      </header>
      <main>
        <h1>{role} dashboard</h1>
        {view === "courses" && <CourseManager />}
        {view === "users" && <AdminPanel />}
        {view === "cases" && (
          <>
            <div className="stats">
              {STATUSES.map((status) => (
                <div key={status} className={`stat ${status}`}>
                  <b>{cases.filter((c) => c.status === status).length}</b>
                  {status[0].toUpperCase() + status.slice(1)} cases
                </div>
              ))}
            </div>
            <Students />
          </>
        )}
      </main>
    </div>
  );
}
