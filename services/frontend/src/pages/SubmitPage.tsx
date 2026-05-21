import { FormEvent, useState } from "react";
import { createSubmission, type Submission } from "../api";
import { useAuth } from "../auth";

const GENDERS = [
  "male",
  "female",
  "non-binary",
  "other",
  "prefer_not_to_say",
];

export default function SubmitPage() {
  const { token } = useAuth();
  const [result, setResult] = useState<Submission | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!token) return;
    const formEl = e.currentTarget;
    setError("");
    setBusy(true);
    setResult(null);
    const form = new FormData(formEl);
    try {
      const sub = await createSubmission(token, form);
      setResult(sub);
      formEl.reset();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Submission failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="stack">
      <section className="card">
        <h1>Profile submission</h1>
        <p className="muted">
          Upload a photo and metadata. A classification runs automatically on
          upload.
        </p>
        <form onSubmit={onSubmit} className="form grid-2">
          <label>
            Full name
            <input name="name" required />
          </label>
          <label>
            Age
            <input name="age" type="number" min={13} max={120} required />
          </label>
          <label>
            Place of living
            <input name="place_of_living" required />
          </label>
          <label>
            Country of origin
            <input name="country_of_origin" required />
          </label>
          <label>
            Gender
            <select name="gender" required>
              {GENDERS.map((g) => (
                <option key={g} value={g}>
                  {g.replace(/_/g, " ")}
                </option>
              ))}
            </select>
          </label>
          <label>
            Photo (JPEG, PNG, WebP)
            <input name="photo" type="file" accept="image/*" required />
          </label>
          <label className="full">
            Description (optional)
            <textarea name="description" rows={3} maxLength={2000} />
          </label>
          {error && <p className="error full">{error}</p>}
          <button type="submit" className="btn primary full" disabled={busy}>
            {busy ? "Uploading…" : "Submit profile"}
          </button>
        </form>
      </section>

      {result && (
        <section className="card success">
          <h2>Classification result</h2>
          <p>
            <strong>{result.classification_label}</strong> —{" "}
            {(result.classification_confidence * 100).toFixed(1)}% confidence
          </p>
          <img src={result.photo_url} alt="Submitted" className="preview" />
          <pre>{JSON.stringify(result.classification_details, null, 2)}</pre>
        </section>
      )}
    </div>
  );
}
