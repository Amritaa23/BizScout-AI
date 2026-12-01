import { Link } from "react-router-dom";
import { Bookmark, BookmarkCheck, MapPin } from "lucide-react";
import { scoreBg, scoreTone } from "./ui";

export const FACTOR_LABELS = {
  product_service: "Product / service",
  industry: "Industry",
  location: "Location",
  requirements: "Requirements",
  business: "Business profile",
};
export const FACTOR_WEIGHTS = { product_service: 35, industry: 25, location: 15, requirements: 15, business: 10 };

export function ScoreRing({ value, size = 72 }) {
  const r = (size - 10) / 2;
  const c = 2 * Math.PI * r;
  const color = value >= 70 ? "#14b3a4" : value >= 50 ? "#f59e0b" : "#94a3b8";
  return (
    <div className="relative shrink-0" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={r} stroke="#e2e8f0" strokeWidth="8" fill="none" />
        <circle
          cx={size / 2} cy={size / 2} r={r} stroke={color} strokeWidth="8" fill="none" strokeLinecap="round"
          strokeDasharray={c} strokeDashoffset={c - (c * Math.min(value, 100)) / 100}
        />
      </svg>
      <span className={`absolute inset-0 flex items-center justify-center text-sm font-bold ${scoreTone(value)}`}>
        {Math.round(value)}%
      </span>
    </div>
  );
}

export function FactorBars({ scores, contributions }) {
  return (
    <div className="space-y-3">
      {Object.keys(FACTOR_LABELS).map((k) => (
        <div key={k}>
          <div className="mb-1 flex justify-between text-xs">
            <span className="font-medium text-navy-800">
              {FACTOR_LABELS[k]} <span className="text-slate-400">· weight {FACTOR_WEIGHTS[k]}%</span>
            </span>
            <span className="text-slate-600">
              {scores[k].toFixed(0)}%{contributions && <span className="text-slate-400"> (+{contributions[k].toFixed(1)} pts)</span>}
            </span>
          </div>
          <div className="h-2 overflow-hidden rounded-full bg-slate-100">
            <div className={`h-full rounded-full ${scoreBg(scores[k])}`} style={{ width: `${Math.max(2, scores[k])}%` }} />
          </div>
        </div>
      ))}
    </div>
  );
}

export function OpportunityCard({ item, onToggleSave, busy }) {
  const b = item.business;
  return (
    <div className="card flex flex-col gap-4 transition hover:border-teal-300">
      <div className="flex items-start gap-4">
        <ScoreRing value={item.match_percentage} />
        <div className="min-w-0 flex-1">
          <Link to={`/opportunities/${b.id}`} className="block truncate text-base font-bold text-navy-900 hover:text-teal-600">{b.name}</Link>
          <p className="text-sm text-slate-500">{b.industry}</p>
          <p className="mt-1 flex items-center gap-1 text-xs text-slate-400"><MapPin className="h-3 w-3" />{[b.city, b.state].filter(Boolean).join(", ") || "Location n/a"}</p>
        </div>
        <button
          onClick={() => onToggleSave(item)} disabled={busy} title={item.is_saved ? "Remove from saved" : "Save opportunity"}
          className="rounded-lg p-2 text-teal-600 hover:bg-teal-50 disabled:opacity-50"
        >
          {item.is_saved ? <BookmarkCheck className="h-5 w-5" /> : <Bookmark className="h-5 w-5" />}
        </button>
      </div>
      <span className="badge w-fit bg-navy-50 text-navy-700">{item.relationship_type}</span>
      <p className="line-clamp-2 text-sm text-slate-600">{item.explanation[0]}</p>
      <div className="mt-auto flex items-center justify-between">
        <span className="text-xs text-slate-400">{item.compatibility_gaps.length ? `${item.compatibility_gaps.length} gap(s) flagged` : "No major gaps"}</span>
        <Link to={`/opportunities/${b.id}`} className="btn-navy btn-sm">View analysis</Link>
      </div>
    </div>
  );
}
