import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { formatDate } from "../lib/utils";
import type { UsageReadingOut } from "../lib/api";

interface TrendChartProps {
  readings: UsageReadingOut[];
  readingType: "electricity" | "water";
}

const COLORS: Record<string, string> = {
  electricity: "#f59e0b",
  water: "#3b82f6",
};

export default function TrendChart({ readings, readingType }: TrendChartProps) {
  const data = readings
    .filter((r) => r.reading_type === readingType)
    .map((r) => ({
      date: formatDate(r.recorded_at),
      value: r.value,
    }));

  if (data.length === 0) {
    return (
      <div className="h-48 flex items-center justify-center text-sm text-ink-soft border border-dashed border-line rounded-card">
        No {readingType} history yet
      </div>
    );
  }

  return (
    <div className="h-48">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 8, right: 8, left: -20, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
          <XAxis dataKey="date" tick={{ fontSize: 11 }} stroke="#94a3b8" />
          <YAxis tick={{ fontSize: 11 }} stroke="#94a3b8" />
          <Tooltip />
          <Line
            type="monotone"
            dataKey="value"
            stroke={COLORS[readingType]}
            strokeWidth={2}
            dot={{ r: 3 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
