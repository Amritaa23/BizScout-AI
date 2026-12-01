import { useRef, useState } from "react";
import { AlertCircle, CheckCircle2, FileUp, Loader2, UploadCloud } from "lucide-react";
import { ErrorBox, PageHeader } from "../../components/ui";
import { useToast } from "../../context/ToastContext";
import { adminService } from "../../services";
import { errorMessage } from "../../services/api";

const COLUMNS = "name, industry, description, products_offered, services_offered, needs, requirements, city, state, country, business_size, years_operating, annual_revenue_lakhs, website, contact_email, contact_phone";

export default function AdminUpload() {
  const [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [drag, setDrag] = useState(false);
  const input = useRef();
  const toast = useToast();

  const pick = (f) => {
    setResult(null);
    setError("");
    if (f && !f.name.toLowerCase().endsWith(".csv")) {
      setFile(null);
      setError("Please choose a .csv file.");
      return;
    }
    setFile(f || null);
  };

  const upload = async () => {
    if (!file) return;
    setBusy(true);
    setError("");
    setResult(null);
    try {
      const res = await adminService.upload(file);
      setResult(res);
      if (res.imported) toast.success(`Imported ${res.imported} business${res.imported === 1 ? "" : "es"}`);
      else toast.error("No rows were imported");
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <PageHeader title="CSV upload" subtitle="Bulk-add businesses. Every row is validated; valid rows are imported and invalid rows are reported with reasons." />
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="card lg:col-span-2">
          <div
            onDragOver={(e) => { e.preventDefault(); setDrag(true); }} onDragLeave={() => setDrag(false)}
            onDrop={(e) => { e.preventDefault(); setDrag(false); pick(e.dataTransfer.files[0]); }}
            onClick={() => input.current.click()}
            className={`flex cursor-pointer flex-col items-center rounded-xl border-2 border-dashed p-10 text-center transition ${drag ? "border-teal-500 bg-teal-50" : "border-slate-300 hover:border-teal-400"}`}
          >
            <UploadCloud className="mb-3 h-10 w-10 text-teal-500" />
            <p className="font-semibold text-navy-900">{file ? file.name : "Drop a CSV here or click to browse"}</p>
            <p className="text-xs text-slate-400">{file ? `${(file.size / 1024).toFixed(1)} KB` : "UTF-8 CSV, up to 5 MB / 5000 rows"}</p>
            <input ref={input} type="file" accept=".csv,text/csv" hidden onChange={(e) => pick(e.target.files[0])} />
          </div>
          <div className="mt-4"><ErrorBox message={error} /></div>
          <div className="mt-4 flex justify-end">
            <button className="btn-primary" disabled={!file || busy} onClick={upload}>
              {busy ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileUp className="h-4 w-4" />} Validate and import
            </button>
          </div>
        </div>
        <div className="card text-sm text-slate-600">
          <h2 className="mb-2 font-bold text-navy-900">Expected columns</h2>
          <p className="mb-2"><b>Required:</b> name, industry</p>
          <p className="text-xs">{COLUMNS}</p>
          <ul className="mt-3 list-disc space-y-1 pl-5 text-xs">
            <li>business_size: micro, small, medium or large</li>
            <li>years_operating: whole number</li>
            <li>Duplicates (same name and city) are rejected</li>
          </ul>
        </div>
      </div>

      {result && (
        <div className="mt-6 space-y-4">
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="card"><p className="text-sm text-slate-500">Rows read</p><p className="text-2xl font-bold text-navy-900">{result.total_rows}</p></div>
            <div className="card"><p className="flex items-center gap-1 text-sm text-teal-700"><CheckCircle2 className="h-4 w-4" /> Imported</p><p className="text-2xl font-bold text-teal-600">{result.imported}</p></div>
            <div className="card"><p className="flex items-center gap-1 text-sm text-red-700"><AlertCircle className="h-4 w-4" /> Invalid</p><p className="text-2xl font-bold text-red-600">{result.skipped}</p></div>
          </div>
          {result.invalid_rows.length > 0 && (
            <div className="card overflow-x-auto p-0">
              <h2 className="border-b border-slate-100 p-4 font-bold text-navy-900">Invalid rows (not imported)</h2>
              <table className="min-w-full divide-y divide-slate-100">
                <thead className="bg-slate-50"><tr><th className="th">CSV row</th><th className="th">Name</th><th className="th">Problems</th></tr></thead>
                <tbody className="divide-y divide-slate-100">
                  {result.invalid_rows.map((r) => (
                    <tr key={r.row}>
                      <td className="td font-semibold">{r.row}</td>
                      <td className="td">{r.data?.name || <i className="text-slate-400">(empty)</i>}</td>
                      <td className="td"><ul className="list-disc space-y-0.5 pl-4 text-red-700">{r.errors.map((e, i) => <li key={i}>{e}</li>)}</ul></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </>
  );
}
