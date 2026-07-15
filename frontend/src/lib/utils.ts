import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString("en-ZA", {
    month: "short",
    day: "numeric",
  });
}

export function confidenceLabel(score: number): { label: string; color: string } {
  if (score >= 0.75) return { label: "High confidence", color: "text-emerald-700 bg-emerald-50" };
  if (score >= 0.5) return { label: "Medium confidence", color: "text-amber-700 bg-amber-50" };
  return { label: "Low confidence", color: "text-red-700 bg-red-50" };
}
