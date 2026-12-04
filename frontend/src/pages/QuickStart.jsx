import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import BusinessForm from "../components/BusinessForm";
import { ErrorBox } from "../components/ui";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import { errorMessage, fieldErrors } from "../services/api";

export default function QuickStart() {
  const { quickStart } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [serverErrors, setServerErrors] = useState({});

  const submit = async (business) => {
    setBusy(true);
    setMsg("");
    setServerErrors({});
    try {
      await quickStart(business);
      toast.success("Business created. Here are your AI matches!");
      navigate("/matches", { replace: true });
    } catch (err) {
      setServerErrors(fieldErrors(err));
      setMsg(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl px-4 py-12">
      <h1 className="text-center text-3xl font-bold">Create any business and start matching</h1>
      <p className="mx-auto mt-2 max-w-xl text-center text-sm text-slate-600">No email, no password. Describe a business or service (real or made up), and BizScout AI finds suppliers, customers and partners for it instantly.</p>
      <div className="card mt-8">
        <ErrorBox message={msg} />
        <BusinessForm initial={{}} onSubmit={submit} busy={busy} serverErrors={serverErrors} submitLabel="Create and find matches" />
      </div>
      <p className="mt-4 text-center text-sm text-slate-600">Want a saved account? <Link to="/register" className="font-semibold text-teal-600 hover:underline">Register</Link> or <Link to="/login" className="font-semibold text-teal-600 hover:underline">Log in</Link></p>
    </div>
  );
}