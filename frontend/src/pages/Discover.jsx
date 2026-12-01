import { useState } from "react";
import { Link } from "react-router-dom";
import { MapPin, Search } from "lucide-react";
import { EmptyState, ErrorBox, PageHeader, Pagination, Spinner } from "../components/ui";
import useFetch, { useDebounce } from "../hooks/useFetch";
import { businessService } from "../services";

const PAGE_SIZE = 12;

export function FilterBar({ filters, setFilters, options, children }) {
  const set = (k) => (e) => setFilters((f) => ({ ...f, [k]: e.target.value, page: 1 }));
  return (
    <div className="card mb-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
      <div className="relative sm:col-span-2 lg:col-span-1">
        <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
        <input className="input pl-9" placeholder="Search name, product, service..." value={filters.q} onChange={set("q")} aria-label="Search" />
      </div>
      <select className="input" value={filters.industry} onChange={set("industry")} aria-label="Industry">
        <option value="">All industries</option>{options?.industries.map((i) => <option key={i}>{i}</option>)}
      </select>
      <select className="input" value={filters.city} onChange={set("city")} aria-label="City">
        <option value="">All cities</option>{options?.cities.map((c) => <option key={c}>{c}</option>)}
      </select>
      {children}
    </div>
  );
}

export default function Discover() {
  const [filters, setFilters] = useState({ q: "", industry: "", city: "", size: "", page: 1 });
  const debouncedQ = useDebounce(filters.q);
  const { data: options } = useFetch(() => businessService.filters(), []);
  const { data, loading, error, reload } = useFetch(
    () => businessService.list({ q: debouncedQ || undefined, industry: filters.industry || undefined, city: filters.city || undefined, size: filters.size || undefined, page: filters.page, page_size: PAGE_SIZE }),
    [debouncedQ, filters.industry, filters.city, filters.size, filters.page]
  );

  return (
    <>
      <PageHeader title="Discover businesses" subtitle="Browse the full directory. Open a business to see its AI compatibility analysis with yours." />
      <FilterBar filters={filters} setFilters={setFilters} options={options}>
        <select className="input" value={filters.size} onChange={(e) => setFilters((f) => ({ ...f, size: e.target.value, page: 1 }))} aria-label="Size">
          <option value="">Any size</option>{options?.sizes.map((s) => <option key={s} value={s} className="capitalize">{s}</option>)}
        </select>
      </FilterBar>

      <ErrorBox message={error} onRetry={reload} />
      {loading && !data ? <Spinner label="Loading businesses" /> : data && (
        data.items.length === 0 ? <EmptyState title="No businesses found" text="Try removing a filter or searching for something broader." /> : (
          <>
            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
              {data.items.map((b) => (
                <div key={b.id} className="card flex flex-col transition hover:border-teal-300">
                  <div className="flex items-start justify-between gap-2">
                    <h3 className="font-bold text-navy-900">{b.name}</h3>
                    <span className="badge shrink-0 bg-teal-50 text-teal-700">{b.industry}</span>
                  </div>
                  <p className="mt-1 flex items-center gap-1 text-xs text-slate-400"><MapPin className="h-3 w-3" />{[b.city, b.state].filter(Boolean).join(", ")} · <span className="capitalize">{b.business_size}</span></p>
                  <p className="mt-3 line-clamp-2 text-sm text-slate-600">{b.description || b.products_offered}</p>
                  <p className="mt-2 line-clamp-1 text-xs text-slate-500"><span className="font-semibold">Offers:</span> {[b.products_offered, b.services_offered].filter(Boolean).join("; ")}</p>
                  <Link to={`/opportunities/${b.id}`} className="btn-outline btn-sm mt-4 w-fit">See compatibility</Link>
                </div>
              ))}
            </div>
            <Pagination page={data.page} pageSize={data.page_size} total={data.total} onChange={(p) => setFilters((f) => ({ ...f, page: p }))} />
          </>
        )
      )}
    </>
  );
}
