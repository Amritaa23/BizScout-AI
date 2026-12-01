import { useState } from "react";
import { Loader2 } from "lucide-react";
import { Field } from "./ui";

export const EMPTY_BUSINESS = {
  name: "", industry: "", description: "", products_offered: "", services_offered: "", needs: "",
  requirements: "", city: "", state: "", country: "India", business_size: "small", years_operating: 0,
  annual_revenue_lakhs: 0, website: "", contact_email: "", contact_phone: "",
};

export const INDUSTRIES = [
  "Agriculture", "Apparel", "Automotive", "Chemicals", "Construction", "E-commerce", "Education", "Electronics",
  "Finance", "Food & Beverage", "Furniture", "Healthcare", "Hospitality", "IT Services", "Logistics",
  "Manufacturing", "Marketing", "Packaging", "Pharmaceuticals", "Printing", "Real Estate", "Renewable Energy",
  "Retail", "Software", "Textiles",
];

export function validateBusiness(v) {
  const e = {};
  if (!v.name.trim() || v.name.trim().length < 2) e.name = "Business name is required (min 2 characters)";
  if (!v.industry.trim()) e.industry = "Select or enter an industry";
  if (!v.products_offered.trim() && !v.services_offered.trim()) e.products_offered = "List at least one product or service you offer";
  if (!v.needs.trim()) e.needs = "Describe what you are looking for so the AI can match suppliers and partners";
  if (!v.city.trim()) e.city = "City is required for location matching";
  if (Number(v.years_operating) < 0 || Number.isNaN(Number(v.years_operating))) e.years_operating = "Enter a valid number";
  if (Number(v.annual_revenue_lakhs) < 0 || Number.isNaN(Number(v.annual_revenue_lakhs))) e.annual_revenue_lakhs = "Enter a valid number";
  if (v.contact_email && !/^\S+@\S+\.\S+$/.test(v.contact_email)) e.contact_email = "Enter a valid email address";
  if (v.website && !/^https?:\/\/\S+\.\S+/.test(v.website)) e.website = "Include http:// or https://";
  return e;
}

export function toPayload(v) {
  return { ...v, years_operating: Number(v.years_operating) || 0, annual_revenue_lakhs: Number(v.annual_revenue_lakhs) || 0 };
}

/** Shared business form: used by registration, profile edit and admin add/edit. */
export default function BusinessForm({ initial, onSubmit, submitLabel = "Save", serverErrors = {}, busy, children, showActive = false }) {
  const [v, setV] = useState({ ...EMPTY_BUSINESS, ...initial });
  const [touched, setTouched] = useState(false);
  const errors = { ...(touched ? validateBusiness(v) : {}), ...serverErrors };
  const set = (k) => (e) => setV((s) => ({ ...s, [k]: e.target.type === "checkbox" ? e.target.checked : e.target.value }));
  const cls = (k) => `input ${errors[k] ? "input-error" : ""}`;

  const submit = (e) => {
    e.preventDefault();
    setTouched(true);
    if (Object.keys(validateBusiness(v)).length) return;
    onSubmit(toPayload(v));
  };

  return (
    <form onSubmit={submit} className="space-y-6" noValidate>
      <div className="grid gap-4 sm:grid-cols-2">
        <Field label="Business name" required error={errors.name}><input className={cls("name")} value={v.name} onChange={set("name")} /></Field>
        <Field label="Industry" required error={errors.industry}>
          <input className={cls("industry")} list="industry-list" value={v.industry} onChange={set("industry")} placeholder="e.g. Packaging" />
          <datalist id="industry-list">{INDUSTRIES.map((i) => <option key={i} value={i} />)}</datalist>
        </Field>
        <div className="sm:col-span-2">
          <Field label="About the business" error={errors.description}>
            <textarea rows={3} className={cls("description")} value={v.description} onChange={set("description")} />
          </Field>
        </div>
        <Field label="Products you offer" required error={errors.products_offered} hint="Comma separated, e.g. corrugated cartons, pouches">
          <textarea rows={3} className={cls("products_offered")} value={v.products_offered} onChange={set("products_offered")} />
        </Field>
        <Field label="Services you offer" error={errors.services_offered}>
          <textarea rows={3} className={cls("services_offered")} value={v.services_offered} onChange={set("services_offered")} />
        </Field>
        <Field label="What you need / are looking for" required error={errors.needs} hint="Products, services or customers you want to find">
          <textarea rows={3} className={cls("needs")} value={v.needs} onChange={set("needs")} />
        </Field>
        <Field label="Partnership requirements" error={errors.requirements} hint='e.g. "minimum 3 years operating, located in Karnataka, medium"'>
          <textarea rows={3} className={cls("requirements")} value={v.requirements} onChange={set("requirements")} />
        </Field>
        <Field label="City" required error={errors.city}><input className={cls("city")} value={v.city} onChange={set("city")} /></Field>
        <Field label="State" error={errors.state}><input className={cls("state")} value={v.state} onChange={set("state")} /></Field>
        <Field label="Country" error={errors.country}><input className={cls("country")} value={v.country} onChange={set("country")} /></Field>
        <Field label="Business size" error={errors.business_size}>
          <select className={cls("business_size")} value={v.business_size} onChange={set("business_size")}>
            {["micro", "small", "medium", "large"].map((s) => <option key={s} value={s}>{s[0].toUpperCase() + s.slice(1)}</option>)}
          </select>
        </Field>
        <Field label="Years operating" error={errors.years_operating}><input type="number" min="0" className={cls("years_operating")} value={v.years_operating} onChange={set("years_operating")} /></Field>
        <Field label="Annual revenue (₹ lakhs)" error={errors.annual_revenue_lakhs}><input type="number" min="0" step="any" className={cls("annual_revenue_lakhs")} value={v.annual_revenue_lakhs} onChange={set("annual_revenue_lakhs")} /></Field>
        <Field label="Website" error={errors.website}><input className={cls("website")} value={v.website} onChange={set("website")} placeholder="https://" /></Field>
        <Field label="Contact email" error={errors.contact_email}><input type="email" className={cls("contact_email")} value={v.contact_email} onChange={set("contact_email")} /></Field>
        <Field label="Contact phone" error={errors.contact_phone}><input className={cls("contact_phone")} value={v.contact_phone} onChange={set("contact_phone")} /></Field>
        {showActive && (
          <label className="flex items-center gap-2 self-end pb-2 text-sm font-medium text-navy-800">
            <input type="checkbox" checked={v.is_active ?? true} onChange={set("is_active")} className="h-4 w-4 accent-teal-500" />
            Listed / active
          </label>
        )}
      </div>
      {touched && Object.keys(errors).length > 0 && (
        <p className="text-sm text-red-600" role="alert">Please fix the highlighted fields.</p>
      )}
      <div className="flex flex-wrap justify-end gap-2">
        {children}
        <button type="submit" className="btn-primary" disabled={busy}>
          {busy && <Loader2 className="h-4 w-4 animate-spin" />} {submitLabel}
        </button>
      </div>
    </form>
  );
}
