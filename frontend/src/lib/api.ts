// Shared API client — Member C's endpoints go here.
// TODO: point this at VITE_API_BASE_URL and add typed fetch helpers,
// e.g. getHouseholdUsage(id), getMunicipalityKpis(id), postRecommendation(payload)

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  detail: string | null;
  constructor(message: string, status: number, detail: string | null = null) {
    super(message);
    this.status = status;
    this.detail = detail;
  }
}

function authHeaders(): Record<string, string> {
  const token = localStorage.getItem("ubuntuai_token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

// Pulls FastAPI's { "detail": "..." } body out of a failed response so
// callers (and users) can see the real reason a request failed instead of
// just a status code. Falls back gracefully if the body isn't JSON (e.g.
// the API is unreachable, or a proxy/CORS error returned an HTML page).
async function extractErrorDetail(res: Response): Promise<string | null> {
  try {
    const data = await res.json();
    if (typeof data?.detail === "string") return data.detail;
    return null;
  } catch {
    return null;
  }
}

export async function apiGet<T>(path: string): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${BASE_URL}${path}`, { headers: authHeaders() });
  } catch (err) {
    throw new ApiError(`GET ${path}: could not reach the server`, 0, null);
  }
  if (!res.ok) {
    const detail = await extractErrorDetail(res);
    throw new ApiError(detail ?? `GET ${path} failed: ${res.status}`, res.status, detail);
  }
  return res.json();
}

export async function apiPost<T>(path: string, body: unknown): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${BASE_URL}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify(body)
    });
  } catch (err) {
    throw new ApiError(`POST ${path}: could not reach the server`, 0, null);
  }
  if (!res.ok) {
    const detail = await extractErrorDetail(res);
    throw new ApiError(detail ?? `POST ${path} failed: ${res.status}`, res.status, detail);
  }
  return res.json();
}

// Matches backend/app/schemas/municipality.py::MunicipalityKPIOut exactly
export interface MunicipalityKpis {
  municipality_id: number;
  name: string;
  peak_demand_kwh: number;
  water_stress_index: number;
  recycling_rate_pct: number;
  household_count: number;
}

export interface ZoneFeatureCollection {
  type: "FeatureCollection";
  features: any[];
  suppressed_zone_count?: number;
  suppressed_household_count?: number;
}

export async function getMunicipalityKpis(municipalityId: number) {
  return apiGet<MunicipalityKpis>(`/municipalities/${municipalityId}/kpis`);
}

export async function getMunicipalityZones(municipalityId: number) {
  return apiGet<ZoneFeatureCollection>(`/municipalities/${municipalityId}/zones`);
}

// --- Household + Recommendations (Member A) ---

export interface UsageReadingOut {
  reading_type: string;
  value: number;
  unit: string;
  source?: string;
  recorded_at: string;
}

export interface HouseholdUsageOut {
  household_id: number;
  zone_name: string | null;
  readings: UsageReadingOut[];
}

export interface RecommendationOut {
  id: number;
  household_id: number;
  category: string;
  recommendation_text: string;
  confidence_score: number;
  evidence_source: string | null;
  created_at: string;
}

export async function getHouseholdUsage(householdId: number) {
  return apiGet<HouseholdUsageOut>(`/households/${householdId}/usage`);
}

export interface NearestRecyclingPointOut {
  name: string;
  latitude: number;
  longitude: number;
  distance_km: number;
  distance_type: "driving" | "straight_line";
}

export async function getNearestRecyclingPoint(householdId: number) {
  return apiGet<NearestRecyclingPointOut>(`/households/${householdId}/nearest-recycling-point`);
}

export async function generateRecommendations(householdId: number) {
  return apiPost<RecommendationOut[]>(`/recommendations`, { household_id: householdId });
}

export async function sendRecommendationFeedback(recommendationId: number, feedback: "useful" | "not_useful") {
  return apiPost<{ status: string }>(`/recommendations/feedback`, {
    recommendation_id: recommendationId,
    feedback,
  });
}

// --- Waste photo classification (Phase 4 — CV Agent) ---

export interface WasteClassificationOut {
  id: number;
  household_id: number;
  category: string;
  source: string;
  confidence: number | null;
  created_at: string;
}

export async function classifyWastePhoto(householdId: number, file: File) {
  const form = new FormData();
  form.append("household_id", String(householdId));
  form.append("file", file);

  const res = await fetch(`${BASE_URL}/waste/classify`, {
    method: "POST",
    headers: authHeaders(), // no Content-Type — the browser sets the multipart boundary
    body: form,
  });
  if (!res.ok) throw new ApiError(`POST /waste/classify failed: ${res.status}`, res.status);
  return res.json() as Promise<WasteClassificationOut>;
}