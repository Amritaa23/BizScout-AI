import { useState } from "react";
import { Loader2 } from "lucide-react";
import { ErrorBox, Field, Modal } from "./ui";
import { inquiryService } from "../services";
import { errorMessage } from "../services/api";
import { useToast } from "../context/ToastContext";

export default function InquiryModal({ business, onClose, onSent }) {
  const toast = useToast();
  const [form, setForm] = useState({ subject: `Partnership inquiry for ${business.name}`, message: "" });
  const [errors, setErrors] = useState({});
  const [serverError, setServerError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    const errs = {};
    if (form.subject.trim().length < 3) errs.subject = "Subject must be at least 3 characters";
    if (form.message.trim().length < 10) errs.message = "Please write at least 10 characters";
    setErrors(errs);
    if (Object.keys(errs).length) return;
    setBusy(true);
    setServerError("");
    try {
      const inq = await inquiryService.create({ receiver_business_id: business.id, ...form });
      toast.success(`Inquiry sent to ${business.name}`);
      onSent?.(inq);
      onClose();
    } catch (err) {
      setServerError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <Modal title={`Send inquiry to ${business.name}`} onClose={onClose}>
      <form onSubmit={submit} className="space-y-4" noValidate>
        <ErrorBox message={serverError} />
        <Field label="Subject" required error={errors.subject}><input className={`input ${errors.subject ? "input-error" : ""}`} value={form.subject} onChange={(e) => setForm((f) => ({ ...f, subject: e.target.value }))} /></Field>
        <Field label="Message" required error={errors.message}><textarea rows={5} className={`input ${errors.message ? "input-error" : ""}`} value={form.message} onChange={(e) => setForm((f) => ({ ...f, message: e.target.value }))} placeholder="Introduce your business and what you would like to discuss..." /></Field>
        <div className="flex justify-end gap-2">
          <button type="button" className="btn-outline" onClick={onClose}>Cancel</button>
          <button className="btn-primary" disabled={busy}>{busy && <Loader2 className="h-4 w-4 animate-spin" />} Send inquiry</button>
        </div>
      </form>
    </Modal>
  );
}
