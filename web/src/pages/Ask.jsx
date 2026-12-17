import React, { useState } from 'react';
import { api, streamRun } from '../api.js';

// Ask a question and see each step. Day 3: a run that wants the risky action waits for a manager.
export default function Ask({ project }) {
  const [question, setQuestion] = useState('');
  const [result, setResult] = useState(null);
  const [steps, setSteps] = useState([]);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError(''); setResult(null); setSteps([]); setBusy(true);
    try {
      const r = await api.ask(question);
      setResult(r);
      streamRun(r.run_id, (s) => setSteps((prev) => [...prev, s]), () => setBusy(false));
    } catch (err) {
      setError(err.message); setBusy(false);
    }
  };

  return (
    <section>
      <form className="card" onSubmit={submit}>
        <label htmlFor="q">Ask the agent{project ? ` (${project.labels.join(', ')})` : ''}</label>
        <textarea id="q" rows={3} value={question} onChange={(e) => setQuestion(e.target.value)}
          placeholder="Type a question from your project" />
        <button type="submit" disabled={busy || question.trim().length < 3}>{busy ? 'Running...' : 'Ask'}</button>
        {error && <p className="error" role="alert">{error}</p>}
      </form>

      {result && (
        <div className="card">
          {result.status === 'awaiting_approval' && (
            <p className="badge warn" role="status">
              Waiting for a manager: the agent wants to run <strong>{result.pending?.action}</strong>
            </p>
          )}
          <p className="answer">{result.answer}</p>
          <div className="badges">
            <span className={`badge ${result.route?.model_used}`}>Answered by {result.route?.model_used?.toUpperCase()} · {result.model}</span>
            <span className="badge">Label: {result.route?.label}</span>
            <span className="badge">{result.tokens} tokens</span>
            <span className="badge">{result.latency_ms} ms</span>
            <span className="badge">${result.cost_usd}</span>
            {result.simulated && <span className="badge warn">Mock mode: simulated numbers</span>}
          </div>
          <p className="hint">Router: {result.route?.reason}</p>
        </div>
      )}

      {steps.length > 0 && (
        <div className="card">
          <h3>Steps (from the stream)</h3>
          <ol className="steps">
            {steps.map((s, i) => (
              <li key={i}><strong>{s.name}</strong> · {s.tokens} tokens · {s.latency_ms} ms {s.models?.length ? `· ${s.models.join(', ')}` : ''}</li>
            ))}
          </ol>
        </div>
      )}
    </section>
  );
}
