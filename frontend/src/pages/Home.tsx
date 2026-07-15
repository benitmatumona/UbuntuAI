import { Link } from "react-router-dom";
import { ArrowRight, Zap, Droplets, Recycle } from "lucide-react";

const CARDS = [
  {
    to: "/household",
    title: "Household Dashboard",
    description: "Track your electricity and water use, and get personalised, explainable recommendations.",
    icon: Zap,
    accent: "text-electric",
  },
  {
    to: "/municipality",
    title: "Municipality Dashboard",
    description: "Anonymised zone-level insights for planning and resource optimisation.",
    icon: Droplets,
    accent: "text-water",
  },
  {
    to: "/recommendations",
    title: "Recommendations",
    description: "See all your latest AI-generated sustainability recommendations in one place.",
    icon: Recycle,
    accent: "text-waste",
  },
];

export default function Home() {
  return (
    <div className="p-6 max-w-4xl mx-auto space-y-10">
      <div className="max-w-xl">
        <p className="font-meter text-xs uppercase tracking-widest text-ink-soft">Predict. Detect. Recommend. Measure.</p>
        <h1 className="mt-2 text-2xl font-semibold text-ink">
          One panel for everything your home — and your municipality — consumes.
        </h1>
        <p className="mt-2 text-sm leading-relaxed text-ink-soft">
          Electricity, water, and waste, read the way a meter reads them: plainly,
          explainably, and backed by real South African data.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {CARDS.map((card) => (
          <Link
            key={card.to}
            to={card.to}
            className="bg-paper-raised rounded-card border border-line p-5 hover:border-line-strong transition-colors"
          >
            <card.icon className={card.accent} size={22} />
            <h2 className="font-semibold text-ink mt-3">{card.title}</h2>
            <p className="text-sm text-ink-soft mt-1">{card.description}</p>
            <span className="inline-flex items-center gap-1 text-xs text-ink-soft mt-3">
              Open <ArrowRight size={12} />
            </span>
          </Link>
        ))}
      </div>
    </div>
  );
}
