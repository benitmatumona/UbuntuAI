import { Link } from "react-router-dom";
import { Lock } from "lucide-react";

interface AuthGateProps {
  requiredRole?: "household" | "municipality";
  reason?: string;
}

export default function AuthGate({ requiredRole, reason }: AuthGateProps) {
  return (
    <div className="bg-paper-raised rounded-card border border-line p-6 text-center space-y-2">
      <Lock className="mx-auto text-ink-soft" size={20} />
      <p className="text-sm text-ink">
        {reason ??
          (requiredRole
            ? `Sign in with a ${requiredRole} account to view this.`
            : "Sign in to view this.")}
      </p>
      <Link
        to="/login"
        className="inline-block text-sm bg-ink text-paper px-4 py-2 rounded-card hover:opacity-90"
      >
        Sign in
      </Link>
    </div>
  );
}
