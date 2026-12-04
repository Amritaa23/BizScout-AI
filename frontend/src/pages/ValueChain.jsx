import { useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, CheckCircle2, XCircle } from "lucide-react";
import { EmptyState, ErrorBox, PageHeader, Spinner } from "../components/ui";
import useFetch from "../hooks/useFetch";
import { intelService } from "../services";

function Node({ n, me }) {
  return (
    <Link to={me ? "/profile" : `/opportunities/${n.id}`} className={`min-w-[8.5rem] rounded-lg border px-3 py-2 text-center text-xs transition hover:border-teal-400 ${me ? "border-teal-500 bg-teal-50" : "border-slate-200 bg-white"}`}>
      <span className="block font-bold text-navy-900">{n.name}</span>
      <span className="text-slate-500">{n.industry}</span>
    </Link>
  );
}

function Chain({ c, meId }) {
  return (
    <div className="card">
      <div className="mb-3 flex items-center justify-between text-xs">
        <span className="badge bg-navy-50 text-navy-700">{c.hops}-hop {c.direction === "up" ? "supply" : "customer"} chain</span>
        <span className="font-bold text-teal-600">chain strength {c.score}%</span>
      </div>
      <div className="flex flex-wrap items-center gap-1.5">
        {c.nodes.map((n, k) => (
          <div key={n.id} className="flex items-center gap-1.5">
            <Node n={n} me={n.id === meId} />
            {k < c.edges.length && (
              <div className="flex flex-col items-center text-[10px] text-slate-400" title={c.edges[k].terms.join(", ")}>
                <ArrowRight className="h-4 w-4 text-teal-500" />{c.edges[k].score}%
              </div>
            )}
          </div>
        ))}
      </div>
      <p className="mt-3 text-xs text-slate-500">{c.edges.map((e) => `${e.supplier.name} → ${e.customer.name}: ${e.terms.join(", ") || "related offering"}`).join("  •  ")}</p>
    </div>
  );
}

export default function ValueChain() {
  const [dir, setDir] = useState("both");
  const { data, loading, error, reload } = useFetch(() => intelService.chains({ direction: dir }), [dir]);
  return (
    <>
      <PageHeader title="Value Chain Explorer" subtitle="BizScout builds a supplier → customer graph over the whole directory and finds multi-hop chains through your business, plus which of your needs have a supplier and who wants what you offer.">
        <select className="input w-44" value={dir} onChange={(e) => setDir(e.target.value)} aria-label="Direction">
          <option value="both">Both directions</option><option value="up">Upstream (suppliers)</option><option value="down">Downstream (customers)</option>
        </select>
      </PageHeader>
      <ErrorBox message={error} onRetry={reload} />
      {loading && !data && <Spinner label="Tracing supply chains" />}
      {data && (
        <div className="space-y-8">
          <section>
            <h2 className="mb-3 text-lg font-bold text-navy-900">Chains through {data.business.name}</h2>
            {data.chains.length === 0 ? <EmptyState title="No chains found" text="Add more detail to your products and needs to connect to the network." /> :
              <div className="grid gap-3 xl:grid-cols-2">{data.chains.map((c, i) => <Chain key={i} c={c} meId={data.business.id} />)}</div>}
          </section>
          <section>
            <h2 className="mb-3 text-lg font-bold text-navy-900">Do your needs have suppliers?</h2>
            <div className="grid gap-3 md:grid-cols-2">
              {data.needs_coverage.map((n) => (
                <div key={n.need} className="card">
                  <p className="flex items-center gap-2 font-semibold text-navy-900">
                    {n.covered ? <CheckCircle2 className="h-4 w-4 text-teal-500" /> : <XCircle className="h-4 w-4 text-rose-500" />}{n.need}
                    <span className="ml-auto text-xs font-bold text-slate-400">{n.best_score}%</span>
                  </p>
                  {n.suppliers.length === 0 ? <p className="mt-2 text-sm text-rose-600">No supplier found in the directory — a market gap.</p> :
                    <ul className="mt-2 space-y-1 text-sm">{n.suppliers.map((s) => <li key={s.business.id}><Link className="text-teal-700 hover:underline" to={`/opportunities/${s.business.id}`}>{s.business.name}</Link> <span className="text-slate-400">· {s.business.industry} · {s.score}%</span></li>)}</ul>}
                </div>
              ))}
            </div>
          </section>
          <section>
            <h2 className="mb-3 text-lg font-bold text-navy-900">Demand for what you offer</h2>
            <div className="grid gap-3 md:grid-cols-2">
              {data.demand.map((d) => (
                <div key={d.offer} className="card">
                  <p className="font-semibold text-navy-900">{d.offer} <span className="badge ml-1 bg-teal-50 text-teal-700">{d.buyers_found} buyers</span></p>
                  <ul className="mt-2 space-y-1 text-sm">{d.buyers.map((s) => <li key={s.business.id}><Link className="text-teal-700 hover:underline" to={`/opportunities/${s.business.id}`}>{s.business.name}</Link> <span className="text-slate-400">· {s.business.industry} · {s.score}%</span></li>)}</ul>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}
    </>
  );
}
