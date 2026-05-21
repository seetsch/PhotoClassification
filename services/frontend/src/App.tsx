import { Link, Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth";
import AdminPage from "./pages/AdminPage";
import AuthPage from "./pages/AuthPage";
import HomePage from "./pages/HomePage";
import SubmitPage from "./pages/SubmitPage";

function Nav() {
  const { user, logout } = useAuth();
  return (
    <header className="nav">
      <Link to="/" className="brand">
        Photo<span>Classify</span>
      </Link>
      <nav>
        {user ? (
          <>
            <Link to="/submit">New submission</Link>
            {user.role === "admin" && <Link to="/admin">Admin</Link>}
            <span className="user-pill">{user.email}</span>
            <button type="button" className="btn ghost" onClick={logout}>
              Log out
            </button>
          </>
        ) : (
          <Link to="/auth">Sign in</Link>
        )}
      </nav>
    </header>
  );
}

function Protected({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="center">Loading…</div>;
  if (!user) return <Navigate to="/auth" replace />;
  return <>{children}</>;
}

function AdminOnly({ children }: { children: React.ReactNode }) {
  const { user } = useAuth();
  if (user?.role !== "admin") return <Navigate to="/" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <div className="app">
      <Nav />
      <main className="main">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/auth" element={<AuthPage />} />
          <Route
            path="/submit"
            element={
              <Protected>
                <SubmitPage />
              </Protected>
            }
          />
          <Route
            path="/admin"
            element={
              <Protected>
                <AdminOnly>
                  <AdminPage />
                </AdminOnly>
              </Protected>
            }
          />
        </Routes>
      </main>
    </div>
  );
}
