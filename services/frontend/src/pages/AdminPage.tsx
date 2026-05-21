import { FormEvent, useEffect, useState } from "react";
import { adminListSubmissions, type Submission } from "../api";
import { useAuth } from "../auth";

export default function AdminPage() {
  const { token } = useAuth();
  const [items, setItems] = useState<Submission[]>([]);
  const [total, setTotal] = useState(0);
  const [error, setError] = useState("");
  const [filters, setFilters] = useState({
    age_min: "",
    age_max: "",
    gender: "",
    place_of_living: "",
    country_of_origin: "",
    page: "1",
  });

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  async function load(params = filters) {
    if (!token) return;
    setError("");
    try {
      const data = await adminListSubmissions(token, {
        page: params.page || 1,
        page_size: 20,
        ...(params.age_min ? { age_min: Number(params.age_min) } : {}),
        ...(params.age_max ? { age_max: Number(params.age_max) } : {}),
        ...(params.gender ? { gender: params.gender } : {}),
        ...(params.place_of_living
          ? { place_of_living: params.place_of_living }
          : {}),
        ...(params.country_of_origin
          ? { country_of_origin: params.country_of_origin }
          : {}),
      });
      setItems(data.items);
      setTotal(data.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load");
    }
  }

  function onFilter(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const fd = new FormData(e.currentTarget);
    const next = {
      age_min: String(fd.get("age_min") || ""),
      age_max: String(fd.get("age_max") || ""),
      gender: String(fd.get("gender") || ""),
      place_of_living: String(fd.get("place_of_living") || ""),
      country_of_origin: String(fd.get("country_of_origin") || ""),
      page: "1",
    };
    setFilters(next);
    load(next);
  }

  return (
    <div className="stack">
      <section className="card">
        <h1>Admin — submissions</h1>
        <form onSubmit={onFilter} className="form grid-2 filter-bar">
          <label>
            Age min
            <input name="age_min" type="number" defaultValue={filters.age_min} />
          </label>
          <label>
            Age max
            <input name="age_max" type="number" defaultValue={filters.age_max} />
          </label>
          <label>
            Gender
            <input name="gender" placeholder="e.g. male" />
          </label>
          <label>
            Place of living
            <input name="place_of_living" placeholder="partial match" />
          </label>
          <label className="full">
            Country of origin
            <input name="country_of_origin" placeholder="partial match" />
          </label>
          <button type="submit" className="btn primary">
            Search / filter
          </button>
          <button type="button" className="btn ghost" onClick={() => load()}>
            Refresh all
          </button>
        </form>
        {error && <p className="error">{error}</p>}
        <p className="muted">{total} record(s) matched</p>
      </section>

      <section className="card">
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>User</th>
                <th>Name</th>
                <th>Age</th>
                <th>Gender</th>
                <th>Location</th>
                <th>Country</th>
                <th>Classification</th>
                <th>Photo</th>
                <th>Created</th>
              </tr>
            </thead>
            <tbody>
              {items.map((s) => (
                <tr key={s.id}>
                  <td>{s.id}</td>
                  <td>{s.user_email}</td>
                  <td>{s.name}</td>
                  <td>{s.age}</td>
                  <td>{s.gender}</td>
                  <td>{s.place_of_living}</td>
                  <td>{s.country_of_origin}</td>
                  <td>
                    <span className="badge">{s.classification_label}</span>
                    <small>{(s.classification_confidence * 100).toFixed(0)}%</small>
                  </td>
                  <td>
                    <a href={s.photo_url} target="_blank" rel="noreferrer">
                      View
                    </a>
                  </td>
                  <td>{new Date(s.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
