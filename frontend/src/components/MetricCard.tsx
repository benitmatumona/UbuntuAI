interface MetricCardProps {
  label: string;
  value: string | number;
  unit?: string;
  accent?: "electric" | "water" | "waste" | "ink";
}

const ACCENT_CLASS: Record<string, string> = {
  electric: "text-electric",
  water: "text-water",
  waste: "text-waste",
  ink: "text-ink",
};

export default function MetricCard({ label, value, unit, accent = "ink" }: MetricCardProps) {
  return (
    <div className="bg-paper-raised rounded-card border border-line p-4">
      <p className="text-sm text-ink-soft">{label}</p>
      <p className={`font-meter text-2xl font-semibold mt-1 ${ACCENT_CLASS[accent]}`}>
        {value}
        {unit && <span className="text-base font-normal text-ink-soft ml-1">{unit}</span>}
      </p>
    </div>
  );
}
