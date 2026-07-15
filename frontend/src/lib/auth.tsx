import { createContext, useContext, useState, useCallback, ReactNode } from "react";
import { apiPost } from "./api";

interface AuthState {
  token: string | null;
  role: "household" | "municipality" | null;
  email: string | null;
}

interface AuthContextValue extends AuthState {
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, role: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

function decodeRole(token: string): { role: string; sub: string } | null {
  try {
    const payload = JSON.parse(atob(token.split(".")[1]));
    return { role: payload.role, sub: payload.sub };
  } catch {
    return null;
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>(() => {
    const token = localStorage.getItem("ubuntuai_token");
    if (!token) return { token: null, role: null, email: null };
    const decoded = decodeRole(token);
    return { token, role: (decoded?.role as any) ?? null, email: decoded?.sub ?? null };
  });

  const applyToken = useCallback((token: string) => {
    const decoded = decodeRole(token);
    localStorage.setItem("ubuntuai_token", token);
    setState({ token, role: (decoded?.role as any) ?? null, email: decoded?.sub ?? null });
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const res = await apiPost<{ access_token: string }>("/auth/login", { email, password });
    applyToken(res.access_token);
  }, [applyToken]);

  const register = useCallback(async (email: string, password: string, role: string) => {
    const res = await apiPost<{ access_token: string }>("/auth/register", { email, password, role });
    applyToken(res.access_token);
  }, [applyToken]);

  const logout = useCallback(() => {
    localStorage.removeItem("ubuntuai_token");
    setState({ token: null, role: null, email: null });
  }, []);

  return (
    <AuthContext.Provider value={{ ...state, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
