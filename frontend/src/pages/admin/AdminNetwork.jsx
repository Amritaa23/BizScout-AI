import { Link2, Network, ShieldCheck, Users } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { ErrorBox, PageHeader, Spinner, StatCard } from "../../components/ui";
import useFetch from "../../hooks/useFetch";
import { intelService } from "../../services";

export default function AdminNetwork() {
  const { data, loading, error, reload } = useFetch(() => intelService.network(), []);
  return (
    <>
      <PageHeader title="Supply Network" subtitle="Directory-wide view of the supplier → customer graph built by the AI engine." />
      <ErrorBox message={error} onRetry={reload} />
      {loading && !data && <Spinner label="Analysing network" />}
      {data && (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard icon={Users} label="Businesses" value={data.businesses} />
            <StatCard icon={Link2} label="Supply links" value={data.supply_links} tone="navy" />
            <StatCard icon={Network} label="Needs listed" value={data.needs_total} />
            <StatCard icon={ShieldCheck} label="Needs with a supplier" value={`${data.coverage_rate}%`} hint={`${data.needs_covered} of ${data.needs_total}`} tone="navy" />
          </div>
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="card">
              <h2 className="mb-3 font-bold text-navy-900">Most connected businesses</h2>
              <table className="w-full text-sm"><thead className="text-left text-xs text-slate-400"><tr><th>Business</th><th>Industry</th><th>Suppliers</th><th>Customers</th></tr></thead>
                <tbody>{data.hubs.map((h) => <tr key={h.id} className="border-t border-slate-100"><td className="py-1.5 font-medium">{h.name}</td><td>{h.industry}</td><td>{h.suppliers}</td><td>{h.customers}</td></tr>)}</tbody></table>
            </div>
            <div className="card">
              <h2 className="mb-3 font-bold text-navy-900">Industries with unserved needs</h2>
              <div className="h-80"><ResponsiveContainer><BarChart data={data.uncovered_by_industry} layout="vertical" margin={{ left: 30 }}>
                <CartesianGrid strokeDasharray="3 3" horizontal={false} /><XAxis type="number" allowDecimals={false} /><YAxis type="category" dataKey="industry" width={110} interval={0} tick={{ fontSize: 11 }} />
                <Tooltip /><Bar dataKey="uncovered" name="Unserved needs" fill="#0d9488" radius={[0, 4, 4, 0]} /></BarChart></ResponsiveContainer></div>
            </div>
          </div>
          <div className="card">
            <h2 className="mb-1 font-bold text-navy-900">Market gaps</h2>
            <p className="mb-3 text-sm text-slate-500">Needs no business in the directory can supply — opportunities for onboarding new suppliers.</p>
            <ul className="grid gap-2 md:grid-cols-2 text-sm">{data.uncovered_examples.map((u, i) => <li key={i} className="rounded-lg bg-slate-50 px-3 py-2"><b>{u.business}</b> needs <span className="text-rose-600">{u.need}</span></li>)}</ul>
          </div>
        </div>
      )}
    </>
  );
}
