import { useEffect, useState } from "react";

const API = "http://localhost:8000";
const COLORS = { high: "#dc2626", medium: "#d97706", low: "#16a34a" };

const css = `
body { margin: 0; display: block; background: #0f172a; font-family: system-ui, sans-serif; }
#root { width: 100%; max-width: none; margin: 0; padding: 0; border: 0; text-align: left; }
.wrap { max-width: 640px; margin: 0 auto; padding: 32px 16px; color: #e2e8f0; }
.wrap h1 { margin: 0; color: #fff; font-size: 28px; }
.card { background: #fff; color: #0f172a; border-radius: 12px; padding: 20px; margin-top: 20px; }
textarea { width: 100%; box-sizing: border-box; padding: 12px; font-size: 16px; border: 1px solid #cbd5e1; border-radius: 8px; }
button { margin-top: 12px; width: 100%; padding: 12px; font-size: 16px; border: 0; border-radius: 8px; background: #2563eb; color: #fff; cursor: pointer; }
button:disabled { opacity: 0.5; cursor: default; }
.bar { height: 10px; background: #e2e8f0; border-radius: 5px; overflow: hidden; }
`;

export default function App() {
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [online, setOnline] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch(`${API}/api/health`)
      .then((r) => setOnline(r.ok))
      .catch(() => setOnline(false));
  }, []);

  async function analyze() {
    setError("");
    setResult(null);
    try {
      const r = await fetch(`${API}/api/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      if (!r.ok) throw new Error();
      setResult(await r.json());
    } catch {
      setError("Could not reach the backend. Is it running?");
    }
  }

  return (
    <div className="wrap">
      <style>{css}</style>
      <h1>TamilCyber Sentinel</h1>
      <p>Check a suspicious message or link. {online ? "🟢 Online" : "🔴 Offline"}</p>

      <div className="card">
        <textarea
          rows={5}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Paste the message here (Tamil or English)"
        />
        <button onClick={analyze} disabled={!text.trim()}>Analyze</button>
        {error && <p style={{ color: COLORS.high }}>{error}</p>}
      </div>

      {result && (
        <div className="card">
          <h2 style={{ color: COLORS[result.risk], marginTop: 0 }}>
            {result.risk.toUpperCase()} RISK ({result.score}/100)
          </h2>
          <div className="bar">
            <div style={{ width: `${result.score}%`, height: "100%", background: COLORS[result.risk] }} />
          </div>
          {result.reasons?.length > 0 && (
            <>
              <h3>Why?</h3>
              <ul>{result.reasons.map((x) => <li key={x}>{x}</li>)}</ul>
            </>
          )}
          <h3>What to do</h3>
          <p>{result.advice}</p>
        </div>
      )}
    </div>
  );
}