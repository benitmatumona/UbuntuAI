import { useState } from "react";
import { confidenceLabel, cn } from "../lib/utils";
import { useRecommendationFeedback } from "../hooks/useApi";
import type { RecommendationOut } from "../lib/api";

const CATEGORY_ICON: Record<string, string> = {
  electricity: "⚡",
  water: "💧",
  waste: "♻️",
};

export default function RecommendationCard({ rec }: { rec: RecommendationOut }) {
  const [feedbackGiven, setFeedbackGiven] = useState<string | null>(null);
  const feedbackMutation = useRecommendationFeedback();
  const { label, color } = confidenceLabel(rec.confidence_score);

  function sendFeedback(feedback: "useful" | "not_useful") {
    feedbackMutation.mutate(
      { id: rec.id, feedback },
      { onSuccess: () => setFeedbackGiven(feedback) }
    );
  }

  return (
    <div className="bg-paper-raised rounded-card border border-line shadow-sm p-4 space-y-2">
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className="text-lg">{CATEGORY_ICON[rec.category] ?? "💡"}</span>
          <span className="text-xs font-medium uppercase tracking-wide text-ink-soft">
            {rec.category}
          </span>
        </div>
        <span className={cn("text-xs font-medium px-2 py-0.5 rounded-full", color)}>
          {label} ({Math.round(rec.confidence_score * 100)}%)
        </span>
      </div>

      <p className="text-sm text-ink">{rec.recommendation_text}</p>

      {rec.evidence_source && (
        <p className="text-xs text-ink-soft italic">Evidence: {rec.evidence_source}</p>
      )}

      <div className="flex gap-2 pt-1">
        <button
          onClick={() => sendFeedback("useful")}
          disabled={!!feedbackGiven}
          className={cn(
            "text-xs px-2 py-1 rounded border",
            feedbackGiven === "useful"
              ? "bg-emerald-50 border-emerald-200 text-emerald-700"
              : "border-line text-ink-soft hover:bg-paper"
          )}
        >
          👍 Useful
        </button>
        <button
          onClick={() => sendFeedback("not_useful")}
          disabled={!!feedbackGiven}
          className={cn(
            "text-xs px-2 py-1 rounded border",
            feedbackGiven === "not_useful"
              ? "bg-red-50 border-red-200 text-red-700"
              : "border-line text-ink-soft hover:bg-paper"
          )}
        >
          👎 Not useful
        </button>
        {feedbackGiven && <span className="text-xs text-ink-soft self-center">Thanks!</span>}
      </div>
    </div>
  );
}
