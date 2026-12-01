import { Bar, BarChart, CartesianGrid, Cell, Legend, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { ErrorBox, PageHeader, Spinner } from "../../components/ui";
import useFetch from "../../hooks/useFetch";
import { adminService } from "../../services";

const COLORS = ["#14b3a4", "#173358", "#f59e0b", "#4f77b3", "#6fe2d3", "#94a3b8", "#0d9185", "#7f9fd0"];
const STATUS_COLORS = { pending: "#f59e0b", accepted: "#14b3a4", declined: "#ef4444", completed: "#173358" };

function ChartCard({ title, empty, children }) {
  return (
    <div className="card">
      <h2 className="mb-4 font-bold text-navy-900">{title}</h2>
      {empty ? <p className="py-16 text-center text-sm text-slate-400">No data yet</p> : <ResponsiveContainer width="100%" height={260}>{children}</ResponsiveContainer>}
    </div>
  );
}

export default function AdminAnalytics() {
  const { data, loading, error, reload } = useFetch(() => adminService.analytics(), []);
  if (loading) return <Spinner label="Crunching analytics" />;
  if (error) return <ErrorBox message={error} onRetry={reload} />;

  return (
    <>
      <PageHeader title="Analytics" subtitle="Directory composition, growth and inquiry performance" />
      <div className="mb-6 grid gap-4 sm:grid-cols-2">
        <div className="card"><p className="text-sm text-slate-500">Average match score of inquiries sent</p><p className="text-3xl font-bold text-teal-600">{data.average_inquiry_match}%</p></div>
        <div className="card"><p className="text-sm text-slate-500">Inquiry acceptance rate</p><p className="text-3xl font-bold text-navy-800">{data.inquiry_acceptance_rate}%</p></div>
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <ChartCard title="Businesses by industry" empty={!data.businesses_by_industry.length}>
          <BarChart data={data.businesses_by_industry} layout="vertical" margin={{ left: 40 }}>
            <CartesianGrid strokeDasharray="3 3" horizontal={false} />
            <XAxis type="number" allowDecimals={false} tick={{ fontSize: 12 }} /><YAxis type="category" dataKey="name" width={110} tick={{ fontSize: 11 }} />
            <Tooltip /><Bar dataKey="value" name="Businesses" fill="#14b3a4" radius={[0, 6, 6, 0]} />
          </BarChart>
        </ChartCard>
        <ChartCard title="Top cities" empty={!data.businesses_by_city.length}>
          <BarChart data={data.businesses_by_city}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="name" tick={{ fontSize: 11 }} interval={0} angle={-25} textAnchor="end" height={60} /><YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
            <Tooltip /><Bar dataKey="value" name="Businesses" fill="#173358" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ChartCard>
        <ChartCard title="Business size mix" empty={!data.businesses_by_size.length}>
          <PieChart>
            <Pie data={data.businesses_by_size} dataKey="value" nameKey="name" innerRadius={50} outerRadius={85} paddingAngle={2}>
              {data.businesses_by_size.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
            </Pie>
            <Tooltip /><Legend />
          </PieChart>
        </ChartCard>
        <ChartCard title="Inquiries by status" empty={!data.inquiries_by_status.length}>
          <PieChart>
            <Pie data={data.inquiries_by_status} dataKey="value" nameKey="name" outerRadius={85} label>
              {data.inquiries_by_status.map((d) => <Cell key={d.name} fill={STATUS_COLORS[d.name] || "#94a3b8"} />)}
            </Pie>
            <Tooltip /><Legend />
          </PieChart>
        </ChartCard>
        <ChartCard title="Business sign-ups per month" empty={!data.signups_by_month.length}>
          <LineChart data={data.signups_by_month}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} /><XAxis dataKey="month" tick={{ fontSize: 12 }} /><YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
            <Tooltip /><Line type="monotone" dataKey="value" name="Sign-ups" stroke="#14b3a4" strokeWidth={3} dot />
          </LineChart>
        </ChartCard>
        <ChartCard title="Match quality of inquiries sent" empty={data.inquiry_match_scores.every((x) => x.count === 0)}>
          <BarChart data={data.inquiry_match_scores}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} /><XAxis dataKey="range" tick={{ fontSize: 12 }} /><YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
            <Tooltip /><Bar dataKey="count" name="Inquiries" fill="#4f77b3" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ChartCard>
      </div>
    </>
  );
}
