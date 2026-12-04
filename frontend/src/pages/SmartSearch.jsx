import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Brain, MapPin, Search, Type } from "lucide-react";
import { EmptyState, ErrorBox, PageHeader, Spinner, scoreBg, scoreTone } from "../components/ui";
import useFetch from "../hooks/useFetch";
import { intelService } from "../services";

const EXAMPLES = [
  "chilled transport for dairy",
  "logistics companies in Karnataka with 3+ years",
  "customers for organic snacks in Pune",
  "solar installation companies",
  "who needs corrugated cartons",
];

function Chip({ children, tone = "slate" }) {
  const t = { slate: "bg-slate-100 text-slate-600", teal: "bg-teal-50 text-teal-700", navy: "bg-navy-50 text-navy-700" }[tone];
  return <span className={`badge ${t}`}>{children}</span>;
}

export default function SmartSearch() {
  const [params, setParams] = useSearchParams();
  const q = params.get("q") || "";
  const [text, setText] = useState(q);
  const { data, loading, error, reload } = useFetch(() => (q.length >= 2 ? intelService.search(q) : Promise.resolve(null)), [q]);
  const submit = (value) => setParams(value.trim() ? { q: value.trim() } : {});
  const f = data?.interpreted?.filters;
  const activeFilters = f ? [...f.cities, ...f.states, ...f.sizes.map((s) => `${s} size`), ...(f.min_years != null ? [`${f.min_years}+ years`] : [])] : [];

  return (
    <>
      <PageHeader title="Smart Search" subtitle="Describe what you need in plain language. Keyword matching and semantic (LSA) similarity are combined, and filters are understood from your sentence." />
      <form className="card mb-4 flex gap-2" onSubmit={(e) => { e.preventDefault(); setText(text); submit(text); }}>
        <div className="relative flex-1">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input className="input pl-9" value={text} onChange={(e) => setText(e.target.value)} placeholder='Try "logistics companies in Karnataka with 3+ years"' aria-label="Search query" />
        </div>
        <button className="btn-navy" type="submit">Search</button>
      </form>
      <div className="mb-6 flex flex-wrap gap-2">
        {EXAMPLES.map((e) => <button key={e} className="badge bg-white text-slate-600 ring-1 ring-slate-200 hover:bg-teal-50" onClick={() => { setText(e); submit(e); }}>{e}</button>)}
      </div>

      <ErrorBox message={error} onRetry={reload} />
      {loading && <Spinner label="Searching" />}
      {!loading && data && (
        <>
          <div className="card mb-4 text-sm">
            <p className="font-semibold text-navy-900">How I read your query</p>
            <p className="mt-1 text-slate-600">Searching for <b>“{data.interpreted.text || "any business"}”</b> among {data.interpreted.intent}.</p>
            {activeFilters.length > 0 && <div className="mt-2 flex flex-wrap gap-2">{activeFilters.map((a) => <Chip key={a} tone="navy">{a}</Chip>)}</div>}
            <p className="mt-2 text-xs text-slate-400">{data.total} result{data.total === 1 ? "" : "s"}</p>
          </div>
          {data.items.length === 0 ? <EmptyState title="Nothing matched" text="Try different words or fewer filters." /> : (
            <div className="grid gap-4 md:grid-cols-2">
              {data.items.map((i) => {
                const b = i.business;
                return (
                  <div key={b.id} className="card">
                    <div className="flex items-start justify-between gap-3">
                      <div className="min-w-0">
                        <Link to={`/opportunities/${b.id}`} className="block truncate font-bold text-navy-900 hover:text-teal-600">{b.name}</Link>
                        <p className="mt-0.5 flex items-center gap-1 text-xs text-slate-400"><MapPin className="h-3 w-3" />{[b.city, b.state].filter(Boolean).join(", ")} · <span className="capitalize">{b.business_size}</span> · {b.years_operating} yrs</p>
                      </div>
                      {i.relevance != null && <span className={`text-lg font-extrabold ${scoreTone(i.relevance * 1.4)}`}>{i.relevance}%</span>}
                    </div>
                    <div className="mt-2 flex flex-wrap gap-1.5"><Chip tone="teal">{b.industry}</Chip>
                      <Chip>{i.match_type === "semantic" ? <><Brain className="mr-1 inline h-3 w-3" />semantic match</> : i.match_type === "keyword" ? <><Type className="mr-1 inline h-3 w-3" />keyword match</> : "filter match"}</Chip>
                      {i.matched_terms.map((t) => <Chip key={t} tone="navy">{t}</Chip>)}</div>
                    <p className="mt-3 line-clamp-2 text-sm text-slate-600">{b.description}</p>
                    {i.relevance != null && (
                      <div className="mt-3 space-y-1 text-xs text-slate-500">
                        {[["Keyword", i.keyword_score], ["Semantic", i.semantic_score]].map(([l, v]) => (
                          <div key={l} className="flex items-center gap-2"><span className="w-16">{l}</span>
                            <div className="h-1.5 flex-1 rounded-full bg-slate-100"><div className={`h-1.5 rounded-full ${scoreBg(v)}`} style={{ width: `${Math.min(100, v)}%` }} /></div><span className="w-9 text-right">{v}</span></div>
                        ))}
                      </div>
                    )}
                    <Link to={`/opportunities/${b.id}`} className="btn-outline btn-sm mt-4 w-fit">See compatibility</Link>
                  </div>
                );
              })}
            </div>
          )}
        </>
      )}
    </>
  );
}
