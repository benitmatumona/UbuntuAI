interface ZoneLegendProps {
  visibleCategories: string[];
  onChange: (categories: string[]) => void;
}


const CATEGORIES = [
  { key: "electricity", label: "Electricity", color: "#f59e0b" },
  { key: "water", label: "Water", color: "#3b82f6" },
  { key: "waste", label: "Waste", color: "#10b981" },
];

export default function ZoneLegend({ visibleCategories, onChange }: ZoneLegendProps) {
  function toggle(key: string) {
    if (visibleCategories.includes(key)) {
      onChange(visibleCategories.filter((c) => c !== key));
    } else {
      onChange([...visibleCategories, key]);
    }
  }

  return (
    <div className="flex gap-4 p-3 bg-paper-raised rounded-card border border-line shadow-sm">
      {CATEGORIES.map(({ key, label, color }) => {
        const active = visibleCategories.includes(key);
        return (
          <button
            key={key}
            onClick={() => toggle(key)}
            className={`flex items-center gap-2 text-sm px-2 py-1 rounded transition-opacity ${
              active ? "opacity-100" : "opacity-40"
            }`}
          >
            <span className="inline-block w-3 h-3 rounded-full" style={{ backgroundColor: color }} />
            {label}
          </button>
        );
      })}
    </div>
  );
}
