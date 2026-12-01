import { useState } from "react";
import { EmptyState, ErrorBox, PageHeader, Spinner } from "../components/ui";
import { FilterBar } from "./Discover";
import { OpportunityCard } from "../components/MatchWidgets";
import { useToast } from "../context/ToastContext";
import useFetch, { useDebounce } from "../hooks/useFetch";
import { businessService, opportunityService } from "../services";
import { errorMessage } from "../services/api";

export default function Matches() {
  const [filters, setFilters] = useState({ q: "", industry: "", city: "", min: 0 });
  const [busyId, setBusyId] = useState(null);
  const toast = useToast();
  const q = useDebounce(filters.q);
  const min = useDebounce(filters.min, 300);
  const { data: options } = useFetch(() => businessService.filters(), []);
  const { data, loading, error, reload, setData } = useFetch(
    () => opportunityService.list({ q: q || undefined, industry: filters.industry || undefined, city: filters.city || undefined, min_score: min, limit: 100 }),
    [q, filters.industry, filters.city, min]
  );

  const toggleSave = async (item) => {
    setBusyId(item.business.id);
    try {
      if (item.is_saved) await opportunityService.unsave(item.business.id);
      else await opportunityService.save(item.business.id);
      setData((d) => ({ ...d, items: d.items.map((m) => (m.business.id === item.business.id ? { ...m, is_saved: !m.is_saved } : m)) }));
      toast.success(item.is_saved ? "Removed from saved" : "Saved to your opportunities");
    } catch (e) {
      toast.error(errorMessage(e));
    } finally {
      setBusyId(null);
    }
  };

  return (
    <>
      <PageHeader title="AI opportunity matches" subtitle="Businesses ranked by compatibility with your profile. Weights: product/service 35%, industry 25%, location 15%, requirements 15%, business 10%." />
      <FilterBar filters={filters} setFilters={setFilters} options={options}>
        <div>
          <label className="text-xs font-medium text-slate-500">Minimum match: <span className="font-bold text-navy-800">{filters.min}%</span></label>
          <input type="range" min="0" max="90" step="5" value={filters.min} onChange={(e) => setFilters((f) => ({ ...f, min: Number(e.target.value) }))} className="w-full accent-teal-500" />
        </div>
      </FilterBar>

      <ErrorBox message={error} onRetry={reload} />
      {loading && !data ? <Spinner label="Running AI matching" /> : data && (
        data.items.length === 0 ? (
          <EmptyState title="No matches for these filters" text="Lower the minimum match or clear the filters." />
        ) : (
          <>
            <p className="mb-3 text-sm text-slate-500">{data.total} opportunities, best match first</p>
            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
              {data.items.map((m) => <OpportunityCard key={m.business.id} item={m} onToggleSave={toggleSave} busy={busyId === m.business.id} />)}
            </div>
          </>
        )
      )}
    </>
  );
}
