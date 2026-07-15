import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  getMunicipalityKpis,
  getMunicipalityZones,
  getHouseholdUsage,
  getNearestRecyclingPoint,
  NearestRecyclingPointOut,
  generateRecommendations,
  sendRecommendationFeedback,
  MunicipalityKpis,
  ZoneFeatureCollection,
  HouseholdUsageOut,
  RecommendationOut,
  ApiError,
} from "../lib/api";
import sampleZones from "../data/sample-zones.json";

export function useMunicipalityKpis(municipalityId: number) {
  return useQuery<MunicipalityKpis>({
    queryKey: ["municipality-kpis", municipalityId],
    queryFn: () => getMunicipalityKpis(municipalityId),
    retry: false,
  });
}

export function useMunicipalityZones(municipalityId: number) {
  return useQuery<ZoneFeatureCollection>({
    queryKey: ["municipality-zones", municipalityId],
    queryFn: async () => {
      try {
        return await getMunicipalityZones(municipalityId);
      } catch (err) {
        // Auth errors should surface so the UI can prompt sign-in —
        // only fall back to sample data when the backend itself is unreachable.
        if (err instanceof ApiError) throw err;
        return sampleZones as unknown as ZoneFeatureCollection;
      }
    },
    retry: false,
  });
}

export function useHouseholdUsage(householdId: number) {
  return useQuery<HouseholdUsageOut>({
    queryKey: ["household-usage", householdId],
    queryFn: () => getHouseholdUsage(householdId),
    retry: false,
  });
}

export function useNearestRecyclingPoint(householdId: number, enabled: boolean) {
  return useQuery<NearestRecyclingPointOut>({
    queryKey: ["nearest-recycling-point", householdId],
    queryFn: () => getNearestRecyclingPoint(householdId),
    retry: false,
    enabled,
  });
}

export function useGenerateRecommendations(householdId: number) {
  const queryClient = useQueryClient();
  return useMutation<RecommendationOut[], Error>({
    mutationFn: () => generateRecommendations(householdId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["household-usage", householdId] });
    },
  });
}

export function useRecommendationFeedback() {
  return useMutation({
    mutationFn: ({ id, feedback }: { id: number; feedback: "useful" | "not_useful" }) =>
      sendRecommendationFeedback(id, feedback),
  });
}
