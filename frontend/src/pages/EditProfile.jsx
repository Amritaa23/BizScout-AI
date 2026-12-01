import { useState } from "react";
import { useNavigate } from "react-router-dom";
import BusinessForm from "../components/BusinessForm";
import { ErrorBox, PageHeader, Spinner } from "../components/ui";
import { useToast } from "../context/ToastContext";
import useFetch from "../hooks/useFetch";
import { businessService } from "../services";
import { errorMessage, fieldErrors } from "../services/api";

export default function EditProfile() {
  const { data, loading, error, reload } = useFetch(() => businessService.mine(), []);
  const [busy, setBusy] = useState(false);
  const [serverErrors, setServerErrors] = useState({});
  const [serverMsg, setServerMsg] = useState("");
  const toast = useToast();
  const navigate = useNavigate();

  const save = async (payload) => {
    setBusy(true);
    setServerErrors({});
    setServerMsg("");
    try {
      await businessService.updateMine(payload);
      toast.success("Profile updated. Your matches will reflect the changes.");
      navigate("/profile");
    } catch (e) {
      setServerErrors(fieldErrors(e));
      setServerMsg(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <Spinner label="Loading profile" />;
  if (error) return <ErrorBox message={error} onRetry={reload} />;
  return (
    <>
      <PageHeader title="Edit business profile" subtitle="The more precisely you describe needs and offerings, the better your matches." />
      <div className="card">
        <div className="mb-4"><ErrorBox message={serverMsg} /></div>
        <BusinessForm initial={data} onSubmit={save} busy={busy} serverErrors={serverErrors} submitLabel="Save changes">
          <button type="button" className="btn-outline" onClick={() => navigate("/profile")}>Cancel</button>
        </BusinessForm>
      </div>
    </>
  );
}
