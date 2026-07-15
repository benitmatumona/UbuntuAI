import { useEffect } from "react";
import { useGenerateRecommendations } from "../hooks/useApi";
import RecommendationCard from "../components/RecommendationCard";
import AuthGate from "../components/AuthGate";
import { useAuth } from "../lib/auth";

const HOUSEHOLD_ID = 1;

export default function Recommendations() {
  const { token } = useAuth();
  const generateRecs = useGenerateRecommendations(HOUSEHOLD_ID);

  // Auto-fetch once on page load so this route is useful standalone
  useEffect(() => {
    if (token) generateRecs.mutate();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  if (!token) {
    return (
      <div className="p-6 max-w-md mx-auto">
        <h1 className="text-xl font-semibold text-ink mb-4">Recommendations</h1>
        <AuthGate requiredRole="household" />
      </div>
    );
  }

  return (
    <div className="p-6 space-y-4 max-w-3xl mx-auto">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold text-ink">Recommendations</h1>
        <button
          onClick={() => generateRecs.mutate()}
          disabled={generateRecs.isPending}
          className="text-sm bg-ink text-paper px-4 py-2 rounded-card hover:opacity-90 disabled:opacity-50"
        >
          {generateRecs.isPending ? "Refreshing…" : "Refresh"}
        </button>
      </div>

      {generateRecs.isPending && <p className="text-ink-soft">Generating personalised recommendations…</p>}

      {generateRecs.isError && (
        <p className="text-xs text-amber-600 bg-amber-50 border border-amber-200 rounded p-2">
          Couldn't generate recommendations — check the backend is running and this household belongs to your account.
        </p>
      )}

      {generateRecs.data && generateRecs.data.length === 0 && (
        <p className="text-ink-soft text-sm">No recommendations yet — this household has no usage history.</p>
      )}

      <div className="space-y-3">
        {generateRecs.data?.map((rec) => (
          <RecommendationCard key={rec.id} rec={rec} />
        ))}
      </div>
    </div>
  );
}
