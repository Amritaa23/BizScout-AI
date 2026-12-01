import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowLeft, ArrowRight } from "lucide-react";
import BusinessForm from "../components/BusinessForm";
import { ErrorBox, Field } from "../components/ui";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import { errorMessage, fieldErrors } from "../services/api";

export default function Register() {
  const { register } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [account, setAccount] = useState({ full_name: "", email: "", password: "", confirm: "" });
  const [errors, setErrors] = useState({});
  const [serverErrors, setServerErrors] = useState({});
  const [serverMsg, setServerMsg] = useState("");
  const [busy, setBusy] = useState(false);

  const set = (k) => (e) => setAccount((a) => ({ ...a, [k]: e.target.value }));

  const next = (e) => {
    e.preventDefault();
    const errs = {};
    if (account.full_name.trim().length < 2) errs.full_name = "Enter your full name";
    if (!/^\S+@\S+\.\S+$/.test(account.email)) errs.email = "Enter a valid email address";
    if (account.password.length < 8) errs.password = "At least 8 characters";
    else if (!/[A-Za-z]/.test(account.password) || !/\d/.test(account.password)) errs.password = "Include at least one letter and one number";
    if (account.confirm !== account.password) errs.confirm = "Passwords do not match";
    setErrors(errs);
    if (!Object.keys(errs).length) setStep(2);
  };

  const submit = async (business) => {
    setBusy(true);
    setServerMsg("");
    setServerErrors({});
    try {
      await register({ full_name: account.full_name, email: account.email, password: account.password, business });
      toast.success("Account created. Let's find your first matches!");
      navigate("/matches", { replace: true });
    } catch (err) {
      setServerErrors(fieldErrors(err));
      setServerMsg(errorMessage(err));
      if (err.response?.status === 409) setStep(1);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl px-4 py-12">
      <h1 className="text-center text-3xl font-bold">Register your business</h1>
      <div className="mx-auto mt-6 flex max-w-sm items-center gap-3 text-sm">
        {["Your account", "Business profile"].map((label, i) => (
          <div key={label} className="flex flex-1 items-center gap-2">
            <span className={`flex h-7 w-7 items-center justify-center rounded-full text-xs font-bold ${step > i ? "bg-teal-500 text-white" : "bg-slate-200 text-slate-500"}`}>{i + 1}</span>
            <span className={step > i ? "font-semibold text-navy-900" : "text-slate-400"}>{label}</span>
          </div>
        ))}
      </div>

      <div className="card mt-8">
        <ErrorBox message={serverMsg} />
        {step === 1 ? (
          <form onSubmit={next} className="space-y-4" noValidate>
            <Field label="Full name" required error={errors.full_name}><input className={`input ${errors.full_name ? "input-error" : ""}`} value={account.full_name} onChange={set("full_name")} /></Field>
            <Field label="Email" required error={errors.email}><input type="email" autoComplete="email" className={`input ${errors.email ? "input-error" : ""}`} value={account.email} onChange={set("email")} /></Field>
            <Field label="Password" required error={errors.password} hint="Minimum 8 characters with a letter and a number">
              <input type="password" autoComplete="new-password" className={`input ${errors.password ? "input-error" : ""}`} value={account.password} onChange={set("password")} />
            </Field>
            <Field label="Confirm password" required error={errors.confirm}><input type="password" autoComplete="new-password" className={`input ${errors.confirm ? "input-error" : ""}`} value={account.confirm} onChange={set("confirm")} /></Field>
            <button className="btn-primary w-full">Continue <ArrowRight className="h-4 w-4" /></button>
          </form>
        ) : (
          <BusinessForm initial={{ contact_email: account.email }} onSubmit={submit} busy={busy} serverErrors={serverErrors} submitLabel="Create account">
            <button type="button" className="btn-outline" onClick={() => setStep(1)}><ArrowLeft className="h-4 w-4" /> Back</button>
          </BusinessForm>
        )}
      </div>
      <p className="mt-4 text-center text-sm text-slate-600">Already registered? <Link to="/login" className="font-semibold text-teal-600 hover:underline">Log in</Link></p>
    </div>
  );
}
