import { useState } from "react";
import { ShieldCheck } from "lucide-react";
import MapView from "../components/MapView";
import ZoneLegend from "../components/ZoneLegend";
import MetricCard from "../components/MetricCard";
import AuthGate from "../components/AuthGate";
import { useMunicipalityKpis, useMunicipalityZones } from "../hooks/useApi";
import { ApiError } from "../lib/api";
import { useAuth } from "../lib/auth";

// Matches the seeded municipality row (id=1, "City of Johannesburg") in seed_data.sql
const MUNICIPALITY_ID = 1;

export default function MunicipalityDashboard() {
  const [visibleCategories, setVisibleCategories] = useState<string[]>([
    "electricity",
    "water",
    "waste",
  ]);
  const { token } = useAuth();

  const kpisQuery = useMunicipalityKpis(MUNICIPALITY_ID);
  const zonesQuery = useMunicipalityZones(MUNICIPALITY_ID);

  const isAuthError =
    (kpisQuery.error instanceof ApiError && [401, 403].includes(kpisQuery.error.status)) ||
    (zonesQuery.error instanceof ApiError && [401, 403].includes(zonesQuery.error.status));

  if (!token || isAuthError) {
    return (
      <div className="p-6 max-w-md mx-auto">
        <h1 className="text-xl font-semibold text-ink mb-4">Municipality Dashboard</h1>
        <AuthGate
          requiredRole="municipality"
          reason="Municipality data is restricted to municipality accounts to protect household privacy. Sign in with a municipality account to view aggregated, anonymised zone data."
        />
      </div>
    );
  }

  const { data: kpis, isLoading: kpisLoading } = kpisQuery;
  const { data: zones, isLoading: zonesLoading } = zonesQuery;

  return (
    <div className="p-6 space-y-4">
      <h1 className="text-xl font-semibold text-ink">Municipality Dashboard</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 space-y-3">
          <ZoneLegend visibleCategories={visibleCategories} onChange={setVisibleCategories} />
          {zonesLoading ? (
            <div className="w-full h-[70vh] flex items-center justify-center text-ink-soft">
              Loading map…
            </div>
          ) : (
            <>
              <MapView zones={zones!} visibleCategories={visibleCategories} />
              {(zones?.suppressed_zone_count ?? 0) > 0 && (
                <div className="flex items-start gap-2 text-xs text-ink-soft bg-paper-raised border border-line rounded-card p-2">
                  <ShieldCheck size={14} className="text-waste shrink-0 mt-0.5" />
                  <span>
                    {zones!.suppressed_zone_count} zone{zones!.suppressed_zone_count === 1 ? "" : "s"} (
                    {zones!.suppressed_household_count} household{zones!.suppressed_household_count === 1 ? "" : "s"})
                    withheld — too few households to show an anonymised average without risking
                    identifying individual homes.
                  </span>
                </div>
              )}
            </>
          )}
        </div>

        <div className="space-y-4">
          {kpisLoading || !kpis ? (
            <p className="text-ink-soft">Loading KPIs…</p>
          ) : (
            <>
              <MetricCard label="Peak Demand" value={kpis.peak_demand_kwh} unit="kWh" />
              <MetricCard label="Water Stress Index" value={kpis.water_stress_index.toFixed(2)} />
              <MetricCard label="Recycling Rate" value={`${Math.round(kpis.recycling_rate_pct)}%`} />
              <MetricCard label="Households Tracked" value={kpis.household_count} />
            </>
          )}
        </div>
      </div>
    </div>
  );
}
