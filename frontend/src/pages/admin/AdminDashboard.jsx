import { Link } from "react-router-dom";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Building2, Clock, FileUp, MessageSquare, Bookmark, Users } from "lucide-react";
import { ErrorBox, PageHeader, Spinner, StatCard } from "../../components/ui";
import useFetch from "../../hooks/useFetch";
import { adminService } from "../../services";

export default function AdminDashboard() {
  const stats = useFetch(() => adminService.stats(), []);
  const analytics = useFetch(() => adminService.analytics(), []);

  if (stats.loading) return <Spinner label="Loading overview" />;
  if (stats.error) return <ErrorBox message={stats.error} onRetry={stats.reload} />;
  const s = stats.data;

  return (
    <>
      <PageHeader title="Admin overview" subtitle="Platform health at a glance">
        <Link to="/admin/businesses" className="btn-navy"><Building2 className="h-4 w-4" /> Manage businesses</Link>
        <Link to="/admin/upload" className="btn-primary"><FileUp className="h-4 w-4" /> Upload CSV</Link>
      </PageHeader>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <StatCard icon={Building2} label="Businesses" value={s.total_businesses} hint={`${s.active_businesses} active`} />
        <StatCard icon={Users} label="Registered owners" value={s.business_users} tone="navy" hint={`${s.total_users} total accounts`} />
        <StatCard icon={MessageSquare} label="Inquiries" value={s.total_inquiries} tone="amber" />
        <StatCard icon={Clock} label="Pending inquiries" value={s.pending_inquiries} tone="rose" />
        <StatCard icon={Bookmark} label="Saved opportunities" value={s.saved_opportunities} tone="navy" />
      </div>
      <div className="card mt-6">
        <h2 className="mb-4 font-bold text-navy-900">Businesses by industry</h2>
        {analytics.loading ? <Spinner /> : analytics.error ? <ErrorBox message={analytics.error} onRetry={analytics.reload} /> : (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={analytics.data.businesses_by_industry}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} interval={0} angle={-30} textAnchor="end" height={70} />
              <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="value" name="Businesses" fill="#14b3a4" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>
    </>
  );
}
