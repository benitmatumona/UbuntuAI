import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../lib/auth";
import { cn } from "../lib/utils";
import { ApiError } from "../lib/api";

export default function Login() {
  const { login, register, token, role, logout } = useAuth();
  const navigate = useNavigate();

  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [accountRole, setAccountRole] = useState<"household" | "municipality">("household");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  if (token) {
    return (
      <div className="p-6 max-w-sm mx-auto space-y-4">
        <h1 className="text-xl font-semibold text-ink">Signed in</h1>
        <p className="text-sm text-ink-soft">
          Signed in as <span className="text-ink">{role}</span>.
        </p>
        <button
          onClick={logout}
          className="text-sm bg-ink text-paper px-4 py-2 rounded-card hover:opacity-90"
        >
          Sign out
        </button>
      </div>
    );
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      if (mode === "login") {
        await login(email, password);
      } else {
        await register(email, password, accountRole);
      }
      navigate("/");
    } catch (err) {
      if (err instanceof ApiError) {
        if (err.status === 0) {
          setError("Can't reach the server. Is the backend running?");
        } else if (err.status === 401) {
          setError("Incorrect email or password.");
        } else if (err.status === 400 && mode === "register") {
          setError(err.detail ?? "That email may already be in use.");
        } else {
          setError(err.detail ?? `Something went wrong (status ${err.status}).`);
        }
      } else {
        setError("Something went wrong. Please try again.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="p-6 max-w-sm mx-auto space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-ink">
          {mode === "login" ? "Sign in" : "Create an account"}
        </h1>
        <p className="text-sm text-ink-soft mt-1">
          {mode === "login"
            ? "Household accounts see their own usage. Municipality accounts see aggregated, anonymised zone data."
            : "Choose the account type that matches how you'll use UbuntuAI."}
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="text-xs text-ink-soft">Email</label>
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full mt-1 px-3 py-2 rounded-card border border-line bg-paper-raised text-sm text-ink focus:outline-none focus:border-electric"
          />
        </div>
        <div>
          <label className="text-xs text-ink-soft">Password</label>
          <input
            type="password"
            required
            minLength={8}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full mt-1 px-3 py-2 rounded-card border border-line bg-paper-raised text-sm text-ink focus:outline-none focus:border-electric"
          />
        </div>

        {mode === "register" && (
          <div>
            <label className="text-xs text-ink-soft">Account type</label>
            <div className="flex gap-2 mt-1">
              {(["household", "municipality"] as const).map((r) => (
                <button
                  type="button"
                  key={r}
                  onClick={() => setAccountRole(r)}
                  className={cn(
                    "flex-1 text-sm px-3 py-2 rounded-card border",
                    accountRole === r
                      ? "bg-ink text-paper border-ink"
                      : "border-line text-ink-soft hover:bg-paper"
                  )}
                >
                  {r === "household" ? "Household" : "Municipality"}
                </button>
              ))}
            </div>
          </div>
        )}

        {error && <p className="text-xs text-alert">{error}</p>}

        <button
          type="submit"
          disabled={submitting}
          className="w-full text-sm bg-ink text-paper px-4 py-2 rounded-card hover:opacity-90 disabled:opacity-50"
        >
          {submitting ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}
        </button>
      </form>

      <button
        onClick={() => setMode(mode === "login" ? "register" : "login")}
        className="text-xs text-ink-soft hover:text-ink underline"
      >
        {mode === "login" ? "Need an account? Register" : "Already have an account? Sign in"}
      </button>
    </div>
  );
}
