import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { fetchSafetyConfig, mySubmissions, type Submission } from "../api";
import { useAuth } from "../auth";

export default function HomePage() {
  const { user, token } = useAuth();
  const [subs, setSubs] = useState<Submission[]>([]);
  const [safety, setSafety] = useState<Record<string, unknown> | null>(null);

  useEffect(() => {
    fetchSafetyConfig().then(setSafety).catch(() => {});
  }, []);

  useEffect(() => {
    if (!token) return;
    mySubmissions(token).then(setSubs).catch(() => setSubs([]));
  }, [token]);

  return (
    <div className="stack">
      <section className="hero">
        <h1>Photo Classification Platform</h1>
        <p>
          Cloud-ready microservices demo: register, submit a profile with photo
          metadata, and get an instant classification. Admins can search and
          filter all submissions.
        </p>
        {!user && (
          <Link to="/auth" className="btn primary">
            Get started
          </Link>
        )}
        {user && (
          <Link to="/submit" className="btn primary">
            New submission
          </Link>
        )}
      </section>

      {safety && (
        <section className="card">
          <h2>Active safety limits</h2>
          <ul className="kv-list">
            <li>
              <span>Rate limit</span>
              <code>{String(safety.rate_limit)}</code>
            </li>
            <li>
              <span>Max photo size</span>
              <code>{Number(safety.max_photo_bytes) / 1024 / 1024} MB</code>
            </li>
            <li>
              <span>Submissions / day</span>
              <code>{String(safety.max_submissions_per_day)}</code>
            </li>
            <li>
              <span>Age range</span>
              <code>
                {String(safety.min_age)}–{String(safety.max_age)}
              </code>
            </li>
          </ul>
        </section>
      )}

      {user && (
        <section className="card">
          <h2>Your submissions</h2>
          {subs.length === 0 ? (
            <p className="muted">No submissions yet.</p>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Classification</th>
                    <th>Confidence</th>
                    <th>Submitted</th>
                  </tr>
                </thead>
                <tbody>
                  {subs.map((s) => (
                    <tr key={s.id}>
                      <td>{s.name}</td>
                      <td>
                        <span className="badge">{s.classification_label}</span>
                      </td>
                      <td>{(s.classification_confidence * 100).toFixed(0)}%</td>
                      <td>{new Date(s.created_at).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
