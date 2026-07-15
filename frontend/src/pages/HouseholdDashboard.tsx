import { useHouseholdUsage, useGenerateRecommendations } from "../hooks/useApi";
import MetricCard from "../components/MetricCard";
import TrendChart from "../components/TrendChart";
import RecommendationCard from "../components/RecommendationCard";
import AuthGate from "../components/AuthGate";
import WastePhotoUpload from "../components/WastePhotoUpload";
import RecyclingLocatorCard from "../components/RecyclingLocatorCard";
import { useAuth } from "../lib/auth";

// Matches a household seeded in seed_data.sql (Soweto, municipality_id=1)
const HOUSEHOLD_ID = 1;

function latestReading(readings: { reading_type: string; value: number; unit: string }[], type: string) {
  const filtered = readings.filter((r) => r.reading_type === type);
  return filtered.length ? filtered[filtered.length - 1] : null;
}

export default function HouseholdDashboard() {
  const { token } = useAuth();
  const { data: usage, isLoading, isError } = useHouseholdUsage(HOUSEHOLD_ID);
  const generateRecs = useGenerateRecommendations(HOUSEHOLD_ID);

  if (!token) {
    return (
      <div className="p-6 max-w-md mx-auto">
        <h1 className="text-xl font-semibold text-ink mb-4">Household Dashboard</h1>
        <AuthGate requiredRole="household" />
      </div>
    );
  }

  const readings = usage?.readings ?? [];
  const latestElectricity = latestReading(readings, "electricity");
  const latestWater = latestReading(readings, "water");

  return (
    <div className="p-6 space-y-6 max-w-5xl mx-auto">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-semibold text-ink">Household Dashboard</h1>
          <p className="text-sm text-ink-soft">
            {usage?.zone_name ? `Zone: ${usage.zone_name}` : "Loading zone…"}
          </p>
        </div>
        <button
          onClick={() => generateRecs.mutate()}
          disabled={generateRecs.isPending}
          className="text-sm bg-ink text-paper px-4 py-2 rounded-card hover:opacity-90 disabled:opacity-50"
        >
          {generateRecs.isPending ? "Generating…" : "Get Recommendations"}
        </button>
      </div>

      {isError && (
        <p className="text-xs text-amber-600 bg-amber-50 border border-amber-200 rounded p-2">
          Couldn't load usage data — check the backend is running and this household belongs to your account.
        </p>
      )}

      {isLoading ? (
        <p className="text-ink-soft">Loading usage data…</p>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <MetricCard
              label="Latest Electricity Use"
              value={latestElectricity ? latestElectricity.value : "—"}
              unit={latestElectricity?.unit}
            />
            <MetricCard
              label="Latest Water Use"
              value={latestWater ? latestWater.value : "—"}
              unit={latestWater?.unit}
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="bg-paper-raised rounded-card border border-line shadow-sm p-4">
              <p className="text-sm font-medium text-ink mb-2">Electricity (7 days)</p>
              <TrendChart readings={readings} readingType="electricity" />
            </div>
            <div className="bg-paper-raised rounded-card border border-line shadow-sm p-4">
              <p className="text-sm font-medium text-ink mb-2">Water (7 days)</p>
              <TrendChart readings={readings} readingType="water" />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <WastePhotoUpload householdId={HOUSEHOLD_ID} />
            <RecyclingLocatorCard householdId={HOUSEHOLD_ID} />
          </div>
        </>
      )}

      {generateRecs.data && (
        <div className="space-y-3">
          <h2 className="text-sm font-semibold text-ink">Your Recommendations</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {generateRecs.data.map((rec) => (
              <RecommendationCard key={rec.id} rec={rec} />
            ))}
          </div>
        </div>
      )}

      {generateRecs.isError && (
        <p className="text-xs text-red-600">
          Couldn't generate recommendations — check the backend is running and this household has usage data.
        </p>
      )}
    </div>
  );
}
