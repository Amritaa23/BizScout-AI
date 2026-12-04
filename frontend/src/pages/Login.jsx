import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { Loader2 } from "lucide-react";
import { Field, ErrorBox } from "../components/ui";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import { errorMessage } from "../services/api";

export default function Login() {
  const { login } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const location = useLocation();
  const [form, setForm] = useState({ email: "", password: "" });
  const [errors, setErrors] = useState({});
  const [serverError, setServerError] = useState("");
  const [busy, setBusy] = useState(false);

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const submit = async (e) => {
    e.preventDefault();
    const errs = {};
    if (!form.email.trim()) errs.email = "Enter your email or username";
    if (!form.password) errs.password = "Password is required";
    setErrors(errs);
    setServerError("");
    if (Object.keys(errs).length) return;
    setBusy(true);
    try {
      const user = await login(form.email, form.password);
      toast.success(`Welcome back, ${user.full_name.split(" ")[0]}!`);
      const dest = location.state?.from?.pathname;
      navigate(dest || (user.role === "admin" ? "/admin" : "/dashboard"), { replace: true });
    } catch (err) {
      setServerError(errorMessage(err, "Login failed"));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto flex max-w-md flex-col px-4 py-14">
      <h1 className="text-center text-3xl font-bold">Welcome back</h1>
      <p className="mt-1 text-center text-sm text-slate-500">Log in to your BizScout AI account</p>
      <form onSubmit={submit} className="card mt-8 space-y-4" noValidate>
        <ErrorBox message={serverError} />
        <Field label="Email or username" error={errors.email}>
          <input type="text" autoComplete="username" className={`input ${errors.email ? "input-error" : ""}`} value={form.email} onChange={set("email")} />
        </Field>
        <Field label="Password" error={errors.password}>
          <input type="password" autoComplete="current-password" className={`input ${errors.password ? "input-error" : ""}`} value={form.password} onChange={set("password")} />
        </Field>
        <button className="btn-primary w-full" disabled={busy}>{busy && <Loader2 className="h-4 w-4 animate-spin" />} Log in</button>
      </form>
      <p className="mt-4 text-center text-sm text-slate-600">
        Just testing? <Link to="/start" className="font-semibold text-teal-600 hover:underline">Create a business and skip login</Link> · <Link to="/register" className="font-semibold text-teal-600 hover:underline">Register your business</Link>
      </p>
    </div>
  );
}