# UbuntuAI — 5-Day Sustainathon Execution Plan

**Rule of engagement:** Days 1–2 are 100% hand-coded (no Copilot/AI code-gen) to build a solid, understood foundation. From Day 3 onward, the team uses AI tools (GPT-5.5, Copilot, agent scaffolds, etc.) to accelerate the harder AI/agent work — LangGraph agents, CV model, live data agents, deployment.

**Team of 4:**
- **A — Frontend Lead** (Household experience)
- **B — Frontend/Map Lead** (Municipality dashboard + mapping)
- **C — Backend Lead** (API + DB architecture)
- **D — Backend/Data Lead** (Data ingestion + core logic stubs)

---

## DAY 1 — Hand-Coded Foundation & Scaffolding

Goal: every layer of the stack exists, runs locally, and talks to at least one other layer with dummy data. No AI agents yet — just clean, working plumbing.

### Member A — Frontend Lead (Household UI)
| Time | Task |
|---|---|
| Hr 1–2 | Scaffold project: Vite + React + TypeScript + Tailwind CSS + shadcn/ui. Set up folder structure (`/components`, `/pages`, `/hooks`, `/lib`). Configure ESLint/Prettier. |
| Hr 3–4 | Build app shell: top nav, sidebar, routing (React Router) with placeholder pages — Home, Household Dashboard, Recommendations, Settings. |
| Hr 5–6 | Build Household Dashboard skeleton: cards for "Electricity Usage", "Water Usage", "Waste Score" with static/mock numbers. Responsive grid layout with Tailwind. |
| Hr 7–8 | Build reusable UI components: `<MetricCard>`, `<TrendChart>` (placeholder, no data yet), `<RecommendationCard>` with confidence-score badge (static). |

### Member B — Frontend/Map Lead (Municipality UI)
| Time | Task |
|---|---|
| Hr 1–2 | Add MapLibre GL JS to the same Vite project. Get a basic OpenStreetMap tile layer rendering centered on a South African municipality (e.g., Johannesburg). |
| Hr 3–4 | Build Municipality Dashboard page: layout with map on left, KPI panel on right (mock anonymised stats: peak demand, water stress index, recycling rate). |
| Hr 5–6 | Add static GeoJSON markers/layers for demo municipal zones (hand-write a small sample GeoJSON file with 5–8 points). Style markers by category (electricity/water/waste). |
| Hr 7–8 | Build shared component library entries with Member A (agree on shadcn/ui theme, color tokens, typography) to keep both dashboards visually consistent. |

### Member C — Backend Lead (API + DB Architecture)
| Time | Task |
|---|---|
| Hr 1–2 | Scaffold FastAPI project structure (`/routers`, `/models`, `/schemas`, `/services`, `/db`). Set up virtualenv, requirements.txt, `.env` config. |
| Hr 3–4 | Stand up PostgreSQL locally (Docker), enable `pgvector` and `PostGIS` extensions. Write initial schema: `users`, `households`, `municipalities`, `usage_readings`, `recommendations`. |
| Hr 5–6 | Write SQLAlchemy models + Alembic migration for the schema above. Seed script with sample rows so frontend has real data to hit. |
| Hr 7–8 | Build first real endpoints by hand: `GET /households/{id}/usage`, `GET /municipalities/{id}/kpis`, `POST /recommendations/feedback`. Return data straight from Postgres (no AI logic yet). Enable CORS so Members A/B can call it locally. |

### Member D — Backend/Data Lead (Ingestion + Core Logic Stubs)
| Time | Task |
|---|---|
| Hr 1–2 | Write small hand-coded Python scripts to pull **sample** static data from Eskom load-shedding schedules, NERSA tariff tables, and Open-Meteo (just enough rows to populate the DB — not the live agent pipeline yet). |
| Hr 3–4 | Load this sample data into the `usage_readings` table Member C created (simple CSV → Postgres loader script). |
| Hr 5–6 | Hand-write a simple, non-ML **rule-based** prediction stub: e.g. a linear/weighted-average forecast for next-day electricity/water demand based on the seeded historical rows. This stub is what Prediction Agents will later replace. |
| Hr 7–8 | Hand-write a simple **rule-based** waste classification stub (e.g. keyword/category lookup table standing in for the future YOLOv11 Computer Vision Agent) so the Recommendation flow has something to call end-to-end. |

**End of Day 1 checkpoint (all 4, 30 min sync):** Frontend renders real data from the backend for at least one household metric and one municipality KPI. Confirm API contracts (request/response shapes) so Day 2 integration is friction-free.

---

## DAY 2 — Hand-Coded Integration & Working Demo Slice

Goal: a thin but real end-to-end slice works locally: user opens the app → sees real usage data → gets a rule-based recommendation with a confidence score and a cited "evidence" source → municipality dashboard shows aggregated, anonymised stats on the map.

### Member A — Frontend Lead
| Time | Task |
|---|---|
| Hr 1–2 | Wire Household Dashboard to real API (`GET /households/{id}/usage`) using `fetch`/React Query. Replace mock numbers with live values. |
| Hr 3–4 | Build the Recommendation panel: call `POST /recommendations` (built by Member C/D), render recommendation text, confidence score, and "evidence" source link/tag. |
| Hr 5–6 | Add basic trend chart (Recharts or Chart.js) showing 7-day mock/seeded usage history per household. |
| Hr 7–8 | Polish: loading states, empty states, error states, mobile responsiveness pass. Write a short README section documenting the household flow for judges. |

### Member B — Frontend/Map Lead
| Time | Task |
|---|---|
| Hr 1–2 | Wire Municipality Dashboard to real API (`GET /municipalities/{id}/kpis`). Replace mock KPI numbers with seeded DB values. |
| Hr 3–4 | Make the map data-driven: pull zone-level stats from backend and color/size markers by severity (e.g., water stress, peak demand) instead of static styling. |
| Hr 5–6 | Add a simple filter/legend UI (toggle electricity/water/waste layers) — pure frontend state, no AI needed. |
| Hr 7–8 | Cross-test with Member A on shared design tokens; fix visual inconsistencies; write README section for the municipality flow. |

### Member C — Backend Lead
| Time | Task |
|---|---|
| Hr 1–2 | Build `POST /recommendations` endpoint that calls Member D's rule-based prediction + waste stub, and returns a structured JSON: `{recommendation, confidence, evidence_source}`. |
| Hr 3–4 | Add authentication scaffold (basic OAuth or JWT stub — not full POPIA-grade security yet, just the plumbing) so the architecture is in place for Day 3+ hardening. |
| Hr 5–6 | Add municipality aggregation endpoint: `GET /municipalities/{id}/zones` returning anonymised, zone-level GeoJSON-friendly stats for Member B's map. |
| Hr 7–8 | Write basic integration tests (pytest) for all endpoints; fix bugs surfaced by A/B's frontend integration; document API in a simple OpenAPI/Swagger page (FastAPI gives this for free). |

### Member D — Backend/Data Lead
| Time | Task |
|---|---|
| Hr 1–2 | Expand the rule-based prediction stub to produce a confidence score (e.g., based on variance of recent readings) — still hand-coded logic, no ML model. |
| Hr 3–4 | Attach an "evidence" field to each recommendation (e.g., "Based on Eskom stage-2 load-shedding schedule + your last 7 days usage") — hand-written templated strings pulling real seeded fields, previewing the "explainable AI" differentiator. |
| Hr 5–6 | Build the zone-aggregation logic behind Member C's `GET /municipalities/{id}/zones` (group households by zone, compute anonymised averages — simple SQL/GROUP BY, no AI). |
| Hr 7–8 | Stress-test the full seeded dataset (increase sample size), fix data-quality issues, and write a short data-dictionary doc describing every seeded field so real data sources (Day 3+) can map cleanly onto it. |

**End of Day 2 checkpoint (all 4):** Full demo runs locally end-to-end — household view, recommendation with evidence/confidence, municipality map with real aggregated data. Tag this commit as `v0-hand-coded-baseline` in git. This is the fallback demo if AI-assisted work runs into trouble later.

---

## DAY 3–5 — AI-Assisted Development Phases

From here, the team uses AI tools (LangGraph agent scaffolds, GPT-5.5/Azure OpenAI, Copilot-style code-gen, browser-use + Playwright, YOLOv11 training/inference helpers) to replace the hand-coded stubs with the real multi-agent architecture, and to move fast on breadth.

### Phase 1 — Day 3: Bring in the Real AI Agents
- **Research Agent:** AI-assisted LangGraph agent that continuously pulls from trusted SA sources (Eskom, NERSA, Open-Meteo, municipal open-data portals, OpenAQ, PETCO) — replaces Member D's static sample-data script.
- **Browser Agent:** browser-use + Playwright agent to verify/refresh source data from live websites.
- **Knowledge Agent:** builds/updates the knowledge base (Postgres + pgvector) from Research/Browser Agent outputs.
- **Prediction Agent:** AI-assisted forecasting model replacing the Day 1 rule-based stub for electricity/water demand.
- **Computer Vision Agent:** integrate YOLOv11 for real waste-image classification, replacing the keyword-lookup stub.
- **Recommendation Agent:** GPT-5.5/Azure OpenAI-driven agent generating personalised, explainable recommendations with confidence scores and source attribution, replacing the templated strings.
- Keep the Day 2 hand-coded endpoints as a fallback branch throughout.

### Phase 2 — Day 4: Integration, Municipality Intelligence & Hardening
- Wire all agents into the FastAPI backend via LangGraph orchestration; connect Recommendation Agent output to Member A's frontend panel (same JSON contract as Day 2 — minimal frontend changes needed).
- Feed real aggregated agent outputs into the municipality KPI/zone endpoints Member B's map already consumes.
- Add real security layer: OAuth authentication, role-based access control, POPIA-aware data handling (anonymisation, consent fields), audit logging, encryption in transit/at rest.
- Add confidence-score calibration and source-citation UI polish.
- Full regression test against the Day 2 baseline demo to ensure nothing broke.

### Phase 3 — Day 5: Deployment, QA & Demo Prep
- Provision Azure: Azure App Service (backend + frontend), Azure Blob Storage (for CV images/artifacts), set up GitHub Actions CI/CD pipeline (build → test → deploy).
- Deploy PostgreSQL (with pgvector/PostGIS) to a managed instance; migrate seed + live data.
- End-to-end smoke test on the deployed environment (household flow, municipality flow, agent pipeline latency).
- Prepare judging materials: problem/solution slide recap, live demo script, architecture diagram, fallback plan (Day 2 baseline tag) in case live agents are flaky during judging.
- Final UI polish pass (Members A & B), final API doc pass (Member C), final data/agent accuracy pass (Member D).

---

## Quick Reference: Fallback Strategy
If any AI-agent integration is unstable on Day 5, revert that specific service to its Day 2 hand-coded stub (prediction, waste classification, or recommendation text) — the API contracts were designed identically on purpose, so this is a drop-in swap, not a rebuild.
