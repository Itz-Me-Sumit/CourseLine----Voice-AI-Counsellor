import "./landing.css";

const TALK = [
  ["caller", "I am new to coding. What should I take?"],
  ["agent", "Python Foundations is made for beginners. Shall I tell you the fee?"],
  ["caller", "Yes, and my last payment failed."],
  ["agent", "A counsellor can fix that. May I know your name?"],
];

export default function Landing({ server }) {
  const signIn = `${server}/accounts/login/`;
  return (
    <div className="land">
      <nav>
        <b>CourseLine</b>
        <a href={signIn}>Counsellor sign in</a>
      </nav>
      <section className="hero">
        <div>
          <h1>Ask about a course by phone. Get a straight answer.</h1>
          <p>CourseLine is a voice counsellor that explains courses, fees and levels, and brings in a person when you need one.</p>
          <a className="btn" href={signIn}>Open the dashboard</a>
        </div>
        <div className="call">
          <p className="call-title">A sample call</p>
          {TALK.map(([who, text]) => (
            <p key={text} className={`line ${who}`}>{text}</p>
          ))}
        </div>
      </section>
      <section className="facts">
        <article><h3>Honest course advice</h3><p>It only quotes courses and fees from the catalogue, and says no when a course is not offered.</p></article>
        <article><h3>A person when it matters</h3><p>Payment trouble or a hard choice goes to an available counsellor, or waits in a queue.</p></article>
        <article><h3>No repeating yourself</h3><p>The counsellor sees a short summary and the conversation before calling back.</p></article>
      </section>
    </div>
  );
}