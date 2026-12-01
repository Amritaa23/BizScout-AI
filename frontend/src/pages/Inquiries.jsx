import { useState } from "react";
import { ArrowDownLeft, ArrowUpRight, Check, CheckCheck, X } from "lucide-react";
import { EmptyState, ErrorBox, Modal, PageHeader, Spinner, StatusBadge } from "../components/ui";
import { useToast } from "../context/ToastContext";
import useFetch from "../hooks/useFetch";
import { inquiryService } from "../services";
import { errorMessage } from "../services/api";

const TABS = [["all", "All"], ["received", "Received"], ["sent", "Sent"]];
const STATUSES = ["", "pending", "accepted", "declined", "completed"];

export default function Inquiries() {
  const [box, setBox] = useState("all");
  const [status, setStatus] = useState("");
  const [open, setOpen] = useState(null);
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  const toast = useToast();
  const { data, loading, error, reload, setData } = useFetch(() => inquiryService.list({ box, status: status || undefined }), [box, status]);

  const act = async (inq, newStatus) => {
    setBusy(true);
    try {
      const updated = await inquiryService.setStatus(inq.id, newStatus, note);
      setData((d) => d.map((x) => (x.id === inq.id ? updated : x)));
      setOpen(updated);
      setNote("");
      toast.success(`Inquiry marked ${newStatus}`);
    } catch (e) {
      toast.error(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <PageHeader title="Business inquiries" subtitle="Messages you sent to other businesses and ones you received." />
      <div className="mb-4 flex flex-wrap items-center gap-3">
        <div className="inline-flex rounded-lg border border-slate-200 bg-white p-1">
          {TABS.map(([k, label]) => (
            <button key={k} onClick={() => setBox(k)} className={`rounded-md px-4 py-1.5 text-sm font-medium ${box === k ? "bg-navy-800 text-white" : "text-slate-600 hover:bg-slate-50"}`}>{label}</button>
          ))}
        </div>
        <select className="input w-auto" value={status} onChange={(e) => setStatus(e.target.value)} aria-label="Status">
          {STATUSES.map((s) => <option key={s} value={s}>{s ? s[0].toUpperCase() + s.slice(1) : "Any status"}</option>)}
        </select>
      </div>

      <ErrorBox message={error} onRetry={reload} />
      {loading ? <Spinner label="Loading inquiries" /> : data && (
        data.length === 0 ? (
          <EmptyState title="No inquiries" text="Send an inquiry from any opportunity page to start a conversation." />
        ) : (
          <div className="card overflow-x-auto p-0">
            <table className="min-w-full divide-y divide-slate-100">
              <thead className="bg-slate-50"><tr><th className="th"></th><th className="th">Business</th><th className="th">Subject</th><th className="th">Match</th><th className="th">Status</th><th className="th">Date</th><th className="th"></th></tr></thead>
              <tbody className="divide-y divide-slate-100">
                {data.map((i) => (
                  <tr key={i.id} className="hover:bg-slate-50">
                    <td className="td">{i.direction === "sent" ? <ArrowUpRight className="h-4 w-4 text-navy-500" title="Sent" /> : <ArrowDownLeft className="h-4 w-4 text-teal-500" title="Received" />}</td>
                    <td className="td font-medium">{i.direction === "sent" ? i.receiver_name : i.sender_name}</td>
                    <td className="td max-w-xs truncate">{i.subject}</td>
                    <td className="td">{Math.round(i.match_score)}%</td>
                    <td className="td"><StatusBadge status={i.status} /></td>
                    <td className="td whitespace-nowrap">{new Date(i.created_at).toLocaleDateString()}</td>
                    <td className="td"><button className="btn-outline btn-sm" onClick={() => { setOpen(i); setNote(""); }}>Open</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )
      )}

      {open && (
        <Modal title={open.subject} onClose={() => setOpen(null)}>
          <div className="space-y-3 text-sm">
            <div className="flex flex-wrap items-center gap-2"><StatusBadge status={open.status} /><span className="text-slate-500">{open.direction === "sent" ? `To ${open.receiver_name}` : `From ${open.sender_name}`} · {Math.round(open.match_score)}% match</span></div>
            <p className="whitespace-pre-line rounded-lg bg-slate-50 p-3 text-slate-700">{open.message}</p>
            {open.response_note && <p className="rounded-lg border border-teal-200 bg-teal-50 p-3 text-teal-900"><b>Response:</b> {open.response_note}</p>}
            {(open.status === "pending" && open.direction === "received") && (
              <>
                <textarea className="input" rows={3} placeholder="Optional reply note" value={note} onChange={(e) => setNote(e.target.value)} />
                <div className="flex justify-end gap-2">
                  <button className="btn-outline" disabled={busy} onClick={() => act(open, "declined")}><X className="h-4 w-4" /> Decline</button>
                  <button className="btn-primary" disabled={busy} onClick={() => act(open, "accepted")}><Check className="h-4 w-4" /> Accept</button>
                </div>
              </>
            )}
            {open.status === "accepted" && (
              <div className="flex justify-end"><button className="btn-navy" disabled={busy} onClick={() => act(open, "completed")}><CheckCheck className="h-4 w-4" /> Mark completed</button></div>
            )}
          </div>
        </Modal>
      )}
    </>
  );
}
