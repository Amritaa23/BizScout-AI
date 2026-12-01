import { useState } from "react";
import { Pencil, Plus, Search, Trash2 } from "lucide-react";
import BusinessForm from "../../components/BusinessForm";
import { ConfirmDialog, EmptyState, ErrorBox, Modal, PageHeader, Pagination, Spinner } from "../../components/ui";
import { useToast } from "../../context/ToastContext";
import useFetch, { useDebounce } from "../../hooks/useFetch";
import { adminService, businessService } from "../../services";
import { errorMessage, fieldErrors } from "../../services/api";

const PAGE_SIZE = 15;

export default function AdminBusinesses() {
  const [filters, setFilters] = useState({ q: "", industry: "", page: 1 });
  const [editing, setEditing] = useState(null); // null | "new" | business
  const [deleting, setDeleting] = useState(null);
  const [busy, setBusy] = useState(false);
  const [serverErrors, setServerErrors] = useState({});
  const [serverMsg, setServerMsg] = useState("");
  const toast = useToast();
  const q = useDebounce(filters.q);
  const { data: options, reload: reloadOptions } = useFetch(() => businessService.filters(), []);
  const { data, loading, error, reload } = useFetch(
    () => adminService.businesses({ q: q || undefined, industry: filters.industry || undefined, page: filters.page, page_size: PAGE_SIZE }),
    [q, filters.industry, filters.page]
  );

  const closeEditor = () => { setEditing(null); setServerErrors({}); setServerMsg(""); };

  const save = async (payload) => {
    setBusy(true);
    setServerErrors({});
    setServerMsg("");
    try {
      if (editing === "new") await adminService.create(payload);
      else await adminService.update(editing.id, payload);
      toast.success(editing === "new" ? "Business added" : "Business updated");
      closeEditor();
      reload();
      reloadOptions();
    } catch (e) {
      setServerErrors(fieldErrors(e));
      setServerMsg(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const confirmDelete = async () => {
    setBusy(true);
    try {
      await adminService.remove(deleting.id);
      toast.success(`Deleted ${deleting.name}`);
      setDeleting(null);
      reload();
      reloadOptions();
    } catch (e) {
      toast.error(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <PageHeader title="Business management" subtitle="Add, edit, search and delete businesses in the directory.">
        <button className="btn-primary" onClick={() => setEditing("new")}><Plus className="h-4 w-4" /> Add business</button>
      </PageHeader>

      <div className="card mb-4 grid gap-3 sm:grid-cols-3">
        <div className="relative sm:col-span-2">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input className="input pl-9" placeholder="Search by name, city, product..." value={filters.q} onChange={(e) => setFilters((f) => ({ ...f, q: e.target.value, page: 1 }))} aria-label="Search" />
        </div>
        <select className="input" value={filters.industry} onChange={(e) => setFilters((f) => ({ ...f, industry: e.target.value, page: 1 }))} aria-label="Industry">
          <option value="">All industries</option>{options?.industries.map((i) => <option key={i}>{i}</option>)}
        </select>
      </div>

      <ErrorBox message={error} onRetry={reload} />
      {loading && !data ? <Spinner label="Loading businesses" /> : data && (
        data.items.length === 0 ? <EmptyState title="No businesses match" text="Adjust the search or add a new business." /> : (
          <>
            <div className="card overflow-x-auto p-0">
              <table className="min-w-full divide-y divide-slate-100">
                <thead className="bg-slate-50"><tr><th className="th">Name</th><th className="th">Industry</th><th className="th">City</th><th className="th">Size</th><th className="th">Owner</th><th className="th">Status</th><th className="th text-right">Actions</th></tr></thead>
                <tbody className="divide-y divide-slate-100">
                  {data.items.map((b) => (
                    <tr key={b.id} className="hover:bg-slate-50">
                      <td className="td font-medium text-navy-900">{b.name}</td>
                      <td className="td">{b.industry}</td>
                      <td className="td">{b.city}</td>
                      <td className="td capitalize">{b.business_size}</td>
                      <td className="td">{b.owner_id ? "Registered" : "Directory"}</td>
                      <td className="td"><span className={`badge ${b.is_active ? "bg-teal-100 text-teal-800" : "bg-slate-200 text-slate-600"}`}>{b.is_active ? "Active" : "Hidden"}</span></td>
                      <td className="td">
                        <div className="flex justify-end gap-1">
                          <button className="btn-ghost btn-sm" onClick={() => setEditing(b)} aria-label={`Edit ${b.name}`}><Pencil className="h-4 w-4" /></button>
                          <button className="btn-ghost btn-sm text-red-600" onClick={() => setDeleting(b)} aria-label={`Delete ${b.name}`}><Trash2 className="h-4 w-4" /></button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <Pagination page={data.page} pageSize={data.page_size} total={data.total} onChange={(p) => setFilters((f) => ({ ...f, page: p }))} />
          </>
        )
      )}

      {editing && (
        <Modal title={editing === "new" ? "Add business" : `Edit ${editing.name}`} onClose={closeEditor} wide>
          {serverMsg && <div className="mb-4"><ErrorBox message={serverMsg} /></div>}
          <BusinessForm initial={editing === "new" ? undefined : editing} onSubmit={save} busy={busy} serverErrors={serverErrors} showActive submitLabel={editing === "new" ? "Add business" : "Save changes"}>
            <button type="button" className="btn-outline" onClick={closeEditor}>Cancel</button>
          </BusinessForm>
        </Modal>
      )}
      {deleting && (
        <ConfirmDialog title="Delete business" message={`Permanently delete "${deleting.name}"? Saved items and inquiries involving it will also be removed. This cannot be undone.`} confirmLabel="Delete" busy={busy} onConfirm={confirmDelete} onCancel={() => setDeleting(null)} />
      )}
    </>
  );
}
