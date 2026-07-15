# UbuntuAI Frontend

Stack: React + TypeScript + Vite + Tailwind CSS + shadcn/ui + MapLibre GL JS.

## Setup
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

## Who owns what (Day 1–2)

**Member A — Household experience**
- `src/pages/Home.tsx`, `HouseholdDashboard.tsx`, `Recommendations.tsx`, `Settings.tsx`
- `src/components/MetricCard.tsx`, `TrendChart.tsx`, `RecommendationCard.tsx`

**Member B — Municipality + map experience**
- `src/pages/MunicipalityDashboard.tsx`
- `src/components/MapView.tsx`, `ZoneLegend.tsx`
- `src/data/sample-zones.json` (add sample zone points here for Day 1)

Shared:
- `src/lib/api.ts` — call the FastAPI backend here (Member C's endpoints)
- `src/App.tsx` — routes already wired, add nav shell here
- `tailwind.config.js` — agree on shared color tokens before styling

See `/docs/UbuntuAI_5Day_Sprint_Plan.md` at the project root for the full hour-by-hour task list.
