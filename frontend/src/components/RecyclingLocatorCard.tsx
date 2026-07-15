import { MapPin, Navigation } from "lucide-react";
import { useNearestRecyclingPoint } from "../hooks/useApi";

export default function RecyclingLocatorCard({ householdId }: { householdId: number }) {
  const { data, isLoading, isError } = useNearestRecyclingPoint(householdId, true);

  if (isLoading) {
    return (
      <div className="bg-paper-raised rounded-card border border-line p-4 text-sm text-ink-soft">
        Finding your nearest recycling point…
      </div>
    );
  }

  if (isError || !data) {
    return null; // non-critical widget — fail quietly rather than clutter the dashboard
  }

  return (
    <div className="bg-paper-raised rounded-card border border-line p-4 space-y-1">
      <div className="flex items-center gap-2">
        <MapPin className="text-water" size={16} />
        <p className="text-sm font-medium text-ink">Nearest recycling drop-off</p>
      </div>
      <p className="text-sm text-ink">{data.name}</p>
      <div className="flex items-center gap-1.5 text-xs text-ink-soft">
        <Navigation size={12} />
        {data.distance_km} km {data.distance_type === "driving" ? "by road" : "away (straight-line estimate)"}
      </div>
    </div>
  );
}
