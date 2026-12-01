import { useState } from "react";
import { Link } from "react-router-dom";
import { MapPin, Trash2 } from "lucide-react";
import { EmptyState, ErrorBox, PageHeader, Spinner } from "../components/ui";
import { ScoreRing } from "../components/MatchWidgets";
import { useToast } from "../context/ToastContext";
import useFetch from "../hooks/useFetch";
import { opportunityService } from "../services";
import { errorMessage } from "../services/api";

export default function Saved() {
  const { data, loading, error, reload, setData } = useFetch(() => opportunityService.saved(), []);
  const [busyId, setBusyId] = useState(null);
  const toast = useToast();

  const remove = async (row) => {
    setBusyId(row.business_id);
    try {
      await opportunityService.unsave(row.business_id);
      setData((d) => d.filter((x) => x.id !== row.id));
      toast.success("Removed from saved");
    } catch (e) {
      toast.error(errorMessage(e));
    } finally {
      setBusyId(null);
    }
  };

  return (
    <>
      <PageHeader title="Saved opportunities" subtitle="Businesses you bookmarked. The score is the match at the time you saved." />
      <ErrorBox message={error} onRetry={reload} />
      {loading ? <Spinner label="Loading saved" /> : data && (
        data.length === 0 ? (
          <EmptyState title="Nothing saved yet" text="Save promising businesses from your AI matches to come back to them." action={<Link to="/matches" className="btn-primary">Browse matches</Link>} />
        ) : (
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {data.map((row) => (
              <div key={row.id} className="card flex flex-col gap-3">
                <div className="flex items-start gap-4">
                  <ScoreRing value={row.match_score} />
                  <div className="min-w-0 flex-1">
                    <Link to={`/opportunities/${row.business.id}`} className="block truncate font-bold text-navy-900 hover:text-teal-600">{row.business.name}</Link>
                    <p className="text-sm text-slate-500">{row.business.industry}</p>
                    <p className="mt-1 flex items-center gap-1 text-xs text-slate-400"><MapPin className="h-3 w-3" />{[row.business.city, row.business.state].filter(Boolean).join(", ")}</p>
                  </div>
                </div>
                {row.notes && <p className="rounded-lg bg-slate-50 p-2 text-sm text-slate-600">{row.notes}</p>}
                <p className="text-xs text-slate-400">Saved {new Date(row.created_at).toLocaleDateString()}</p>
                <div className="mt-auto flex justify-between">
                  <Link to={`/opportunities/${row.business.id}`} className="btn-navy btn-sm">View analysis</Link>
                  <button className="btn-ghost btn-sm text-red-600" onClick={() => remove(row)} disabled={busyId === row.business_id}><Trash2 className="h-4 w-4" /> Remove</button>
                </div>
              </div>
            ))}
          </div>
        )
      )}
    </>
  );
}
