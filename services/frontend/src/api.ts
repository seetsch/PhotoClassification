const AUTH_URL = import.meta.env.VITE_AUTH_API_URL || "http://localhost:8001";
const SUBMISSION_URL =
  import.meta.env.VITE_SUBMISSION_API_URL || "http://localhost:8002";

export type User = {
  id: number;
  email: string;
  role: string;
  is_active: boolean;
  created_at: string;
};

export type Submission = {
  id: number;
  user_id: number;
  user_email: string;
  name: string;
  age: number;
  place_of_living: string;
  gender: string;
  country_of_origin: string;
  description: string | null;
  photo_key: string;
  photo_url: string;
  classification_label: string;
  classification_confidence: number;
  classification_details: Record<string, unknown> | null;
  created_at: string;
};

async function parseError(res: Response): Promise<string> {
  try {
    const data = await res.json();
    const detail = data.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      return detail
        .map((item: { msg?: string }) => item.msg ?? JSON.stringify(item))
        .join("; ");
    }
    return JSON.stringify(data);
  } catch {
    return res.statusText;
  }
}

export async function register(email: string, password: string): Promise<User> {
  const res = await fetch(`${AUTH_URL}/api/v1/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function login(
  email: string,
  password: string
): Promise<{ access_token: string }> {
  const res = await fetch(`${AUTH_URL}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function fetchMe(token: string): Promise<User> {
  const res = await fetch(`${AUTH_URL}/api/v1/auth/me`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function createSubmission(
  token: string,
  form: FormData
): Promise<Submission> {
  const res = await fetch(`${SUBMISSION_URL}/api/v1/submissions`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: form,
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function mySubmissions(token: string): Promise<Submission[]> {
  const res = await fetch(`${SUBMISSION_URL}/api/v1/submissions/me`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export type AdminList = {
  items: Submission[];
  total: number;
  page: number;
  page_size: number;
};

export async function adminListSubmissions(
  token: string,
  params: Record<string, string | number>
): Promise<AdminList> {
  const qs = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== "" && v !== undefined) qs.set(k, String(v));
  });
  const res = await fetch(
    `${SUBMISSION_URL}/api/v1/admin/submissions?${qs}`,
    { headers: { Authorization: `Bearer ${token}` } }
  );
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function fetchSafetyConfig(): Promise<Record<string, unknown>> {
  const res = await fetch(`${SUBMISSION_URL}/api/v1/safety/config`);
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}
