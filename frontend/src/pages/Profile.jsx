import { Link } from "react-router-dom";
import { Calendar, Globe, Mail, MapPin, Pencil, Phone, Users } from "lucide-react";
import { ErrorBox, PageHeader, Spinner } from "../components/ui";
import useFetch from "../hooks/useFetch";
import { businessService } from "../services";

export function Detail({ label, value }) {
  return (
    <div>
      <dt className="text-xs font-semibold uppercase tracking-wide text-slate-400">{label}</dt>
      <dd className="mt-1 whitespace-pre-line text-sm text-slate-700">{value || <span className="text-slate-400">Not provided</span>}</dd>
    </div>
  );
}

export function BusinessSummary({ b }) {
  return (
    <div className="grid gap-6 lg:grid-cols-3">
      <div className="card lg:col-span-2">
        <div className="mb-4 flex flex-wrap items-center gap-2">
          <span className="badge bg-teal-50 text-teal-700">{b.industry}</span>
          <span className="badge bg-navy-50 text-navy-700 capitalize">{b.business_size}</span>
        </div>
        <p className="text-sm text-slate-600">{b.description || "No description yet."}</p>
        <dl className="mt-6 grid gap-5 sm:grid-cols-2">
          <Detail label="Products offered" value={b.products_offered} />
          <Detail label="Services offered" value={b.services_offered} />
          <Detail label="Looking for" value={b.needs} />
          <Detail label="Partnership requirements" value={b.requirements} />
        </dl>
      </div>
      <div className="card space-y-3 text-sm text-slate-700">
        <h2 className="font-bold text-navy-900">Details</h2>
        <p className="flex items-center gap-2"><MapPin className="h-4 w-4 text-teal-500" />{[b.city, b.state, b.country].filter(Boolean).join(", ")}</p>
        <p className="flex items-center gap-2"><Calendar className="h-4 w-4 text-teal-500" />{b.years_operating} years operating</p>
        <p className="flex items-center gap-2"><Users className="h-4 w-4 text-teal-500" />Revenue ₹{Number(b.annual_revenue_lakhs).toLocaleString("en-IN")} lakhs / year</p>
        {b.contact_email && <p className="flex items-center gap-2 break-all"><Mail className="h-4 w-4 text-teal-500" />{b.contact_email}</p>}
        {b.contact_phone && <p className="flex items-center gap-2"><Phone className="h-4 w-4 text-teal-500" />{b.contact_phone}</p>}
        {b.website && <a href={b.website} target="_blank" rel="noreferrer" className="flex items-center gap-2 break-all text-teal-600 hover:underline"><Globe className="h-4 w-4" />{b.website}</a>}
      </div>
    </div>
  );
}

export default function Profile() {
  const { data, loading, error, reload } = useFetch(() => businessService.mine(), []);
  if (loading) return <Spinner label="Loading profile" />;
  if (error) return <ErrorBox message={error} onRetry={reload} />;
  return (
    <>
      <PageHeader title={data.name} subtitle="Your public business profile">
        <Link to="/profile/edit" className="btn-primary"><Pencil className="h-4 w-4" /> Edit profile</Link>
      </PageHeader>
      <BusinessSummary b={data} />
    </>
  );
}
