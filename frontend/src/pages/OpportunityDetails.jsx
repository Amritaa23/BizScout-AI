import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { AlertTriangle, ArrowLeft, Bookmark, BookmarkCheck, CheckCircle2, Lightbulb, Send } from "lucide-react";
import { ErrorBox, Spinner } from "../components/ui";
import { FactorBars, ScoreRing } from "../components/MatchWidgets";
import InquiryModal from "../components/InquiryModal";
import { BusinessSummary } from "./Profile";
import { useToast } from "../context/ToastContext";
import useFetch from "../hooks/useFetch";
import { opportunityService } from "../services";
import { errorMessage } from "../services/api";

export default function OpportunityDetails() {
  const { id } = useParams();
  const toast = useToast();
  const { data, loading, error, reload, setData } = useFetch(() => opportunityService.get(id), [id]);
  const [showInquiry, setShowInquiry] = useState(false);
  const [busy, setBusy] = useState(false);

  const toggleSave = async () => {
    setBusy(true);
    try {
      if (data.is_saved) await opportunityService.unsave(data.business.id);
      else await opportunityService.save(data.business.id);
      setData((d) => ({ ...d, is_saved: !d.is_saved }));
      toast.success(data.is_saved ? "Removed from saved" : "Saved to your opportunities");
    } catch (e) {
      toast.error(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <Spinner label="Scoring opportunity" />;
  if (error) return <div className="space-y-4"><Link to="/matches" className="btn-ghost"><ArrowLeft className="h-4 w-4" /> Back</Link><ErrorBox message={error} onRetry={reload} /></div>;
  const b = data.business;

  return (
    <>
      <Link to="/matches" className="btn-ghost -ml-3 mb-2"><ArrowLeft className="h-4 w-4" /> Back to matches</Link>
      <div className="card mb-6 flex flex-col gap-5 sm:flex-row sm:items-center">
        <ScoreRing value={data.match_percentage} size={96} />
        <div className="flex-1">
          <h1 className="text-2xl font-bold text-navy-900">{b.name}</h1>
          <p className="text-sm text-slate-500">{b.industry} · {[b.city, b.state].filter(Boolean).join(", ")}</p>
          <span className="badge mt-2 bg-navy-50 text-navy-700">{data.relationship_type}</span>
        </div>
        <div className="flex gap-2">
          <button className="btn-outline" onClick={toggleSave} disabled={busy}>
            {data.is_saved ? <BookmarkCheck className="h-4 w-4 text-teal-600" /> : <Bookmark className="h-4 w-4" />}
            {data.is_saved ? "Saved" : "Save"}
          </button>
          <button className="btn-primary" onClick={() => setShowInquiry(true)}><Send className="h-4 w-4" /> Send inquiry</button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h2 className="mb-4 font-bold text-navy-900">Factor scores</h2>
          <FactorBars scores={data.factor_scores} contributions={data.weighted_contributions} />
          <p className="mt-4 text-xs text-slate-400">Match % = Σ (factor score × weight). Contribution points add up to the overall match.</p>
        </div>
        <div className="space-y-6">
          <div className="card">
            <h2 className="mb-3 flex items-center gap-2 font-bold text-navy-900"><CheckCircle2 className="h-5 w-5 text-teal-500" /> Why this match</h2>
            <ul className="list-disc space-y-2 pl-5 text-sm text-slate-700">{data.explanation.map((x, i) => <li key={i}>{x}</li>)}</ul>
          </div>
          <div className="card">
            <h2 className="mb-3 flex items-center gap-2 font-bold text-navy-900"><AlertTriangle className="h-5 w-5 text-amber-500" /> Potential compatibility gaps</h2>
            {data.compatibility_gaps.length ? (
              <ul className="list-disc space-y-2 pl-5 text-sm text-slate-700">{data.compatibility_gaps.map((x, i) => <li key={i}>{x}</li>)}</ul>
            ) : <p className="text-sm text-slate-500">No significant gaps detected.</p>}
          </div>
          <div className="card">
            <h2 className="mb-3 flex items-center gap-2 font-bold text-navy-900"><Lightbulb className="h-5 w-5 text-teal-500" /> Recommended next actions</h2>
            <ol className="list-decimal space-y-2 pl-5 text-sm text-slate-700">{data.next_actions.map((x, i) => <li key={i}>{x}</li>)}</ol>
          </div>
        </div>
      </div>

      <h2 className="mb-3 mt-8 text-lg font-bold text-navy-900">Business profile</h2>
      <BusinessSummary b={b} />
      {showInquiry && <InquiryModal business={b} onClose={() => setShowInquiry(false)} />}
    </>
  );
}
