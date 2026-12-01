import { useState } from "react";
import { Loader2 } from "lucide-react";
import { ErrorBox, Field, PageHeader } from "../components/ui";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import { authService } from "../services";
import { errorMessage } from "../services/api";

export default function Account() {
  const { user, refresh } = useAuth();
  const toast = useToast();
  const [name, setName] = useState(user.full_name);
  const [password, setPassword] = useState("");
  const [errors, setErrors] = useState({});
  const [serverError, setServerError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    const errs = {};
    if (name.trim().length < 2) errs.name = "Enter your full name";
    if (password && (password.length < 8 || !/[A-Za-z]/.test(password) || !/\d/.test(password)))
      errs.password = "Minimum 8 characters with a letter and a number";
    setErrors(errs);
    if (Object.keys(errs).length) return;
    setBusy(true);
    setServerError("");
    try {
      await authService.updateMe({ full_name: name, ...(password ? { password } : {}) });
      await refresh();
      setPassword("");
      toast.success("Account updated");
    } catch (err) {
      setServerError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <PageHeader title="Account settings" subtitle={user.email} />
      <form onSubmit={submit} className="card max-w-lg space-y-4" noValidate>
        <ErrorBox message={serverError} />
        <Field label="Full name" error={errors.name}><input className={`input ${errors.name ? "input-error" : ""}`} value={name} onChange={(e) => setName(e.target.value)} /></Field>
        <Field label="New password" error={errors.password} hint="Leave blank to keep your current password">
          <input type="password" autoComplete="new-password" className={`input ${errors.password ? "input-error" : ""}`} value={password} onChange={(e) => setPassword(e.target.value)} />
        </Field>
        <button className="btn-primary" disabled={busy}>{busy && <Loader2 className="h-4 w-4 animate-spin" />} Save changes</button>
      </form>
    </>
  );
}
