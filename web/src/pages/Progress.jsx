import React, { useEffect, useState } from 'react';
import { api } from '../api.js';

// Day-wise tracker: the same checks the evaluator runs at 5:25 pm. Refresh after: python tools/check_progress.py
export default function Progress() {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => { api.progress().then(setData).catch((e) => setError(e.message)); }, []);

  if (error) return <p className="error">{error}</p>;
  if (!data) return <p>Loading...</p>;
  if (!data.days?.length) return <div className="card"><p>No progress yet. {data.hint}</p></div>;

  return (
    <section>
      <p className="hint">Last checked: {data.generated_at}</p>
      {data.days.map((d) => (
        <div className="card" key={d.day}>
          <h3>Day {d.day} · {d.title} <span className="badge">{d.status === 'locked' ? 'Locked' : `${d.auto_points}/${d.auto_max} automated points · reviewer adds up to ${d.review_max}`}</span></h3>
          {d.status !== 'locked' && (
            <table>
              <thead><tr><th>#</th><th>Check</th><th>Kind</th><th>Status</th></tr></thead>
              <tbody>
                {d.checks.map((c) => (
                  <tr key={c.n}><td>{c.n}</td><td>{c.check}</td><td>{c.kind}</td><td className={c.status}>{c.status}</td></tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      ))}
    </section>
  );
}
