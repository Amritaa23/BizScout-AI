import { Link } from "react-router-dom";
import { Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart, PolarAngleAxis, PolarGrid, Radar, RadarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Bookmark, MessageSquare, Send, Sparkles, Target, UserCheck } from "lucide-react";
import { ErrorBox, PageHeader, Spinner, StatCard } from "../components/ui";
import { FACTOR_LABELS, OpportunityCard } from "../components/MatchWidgets";
import useFetch from "../hooks/useFetch";
import { opportunityService } from "../services";
import { useToast } from "../context/ToastContext";
import { errorMessage } from "../services/api";

export const CHART_COLORS = ["#14b3a4", "#173358", "#f59e0b", "#4f77b3", "#6fe2d3", "#94a3b8", "#0d9185", "#7f9fd0"];
const RANGE_COLORS = { "80-100": "#14b3a4", "60-79": "#4f77b3", "40-59": "#f59e0b", "0-39": "#94a3b8" };

export default function Dashboard() {
  const { data, loading, error, reload, setData } = useFetch(() => opportunityService.dashboard(), []);
  const toast = useToast();

  const toggleSave = async (item) => {
    try {
      if (item.is_saved) await opportunityService.unsave(item.business.id);
      else await opportunityService.save(item.business.id);
      setData((d) => ({ ...d, top_matches: d.top_matches.map((m) => (m.business.id === item.business.id ? { ...m, is_saved: !m.is_saved } : m)) }));
      toast.success(item.is_saved ? "Removed from saved" : "Saved opportunity");
    } catch (e) {
      toast.error(errorMessage(e));
    }
  };

  if (loading) return <Spinner label="Analysing your opportunities" />;
  if (error) return <ErrorBox message={error} onRetry={reload} />;
  const { stats, business } = data;
  const radar = data.average_top_factors.map((f) => ({ factor: FACTOR_LABELS[f.factor], score: f.score }));

  return (
    <>
      <PageHeader title={`Welcome, ${business.name}`} subtitle="Your AI-powered opportunity overview">
        <Link to="/matches" className="btn-primary"><Sparkles className="h-4 w-4" /> View all matches</Link>
      </PageHeader>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <StatCard icon={Target} label="Businesses analysed" value={stats.total_matches} hint={`${stats.high_quality_matches} scoring 60% or higher`} />
        <StatCard icon={Sparkles} label="Average match score" value={`${stats.average_score}%`} tone="navy" />
        <StatCard icon={UserCheck} label="Profile completeness" value={`${stats.profile_completeness}%`} tone="amber" hint="More detail gives better matches" />
        <StatCard icon={Bookmark} label="Saved opportunities" value={stats.saved} tone="navy" />
        <StatCard icon={Send} label="Inquiries sent" value={stats.inquiries_sent} />
        <StatCard icon={MessageSquare} label="Inquiries received" value={stats.inquiries_received} tone="rose" hint={`${stats.pending_received} awaiting your reply`} />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-3">
        <div className="card">
          <h2 className="mb-4 font-bold text-navy-900">Match score distribution</h2>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={data.score_distribution}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="range" tick={{ fontSize: 12 }} /><YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="count" name="Businesses" radius={[6, 6, 0, 0]}>
                {data.score_distribution.map((d) => <Cell key={d.range} fill={RANGE_COLORS[d.range]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="card">
          <h2 className="mb-4 font-bold text-navy-900">Top matches by industry</h2>
          <ResponsiveContainer width="100%" height={240}>
            <PieChart>
              <Pie data={data.matches_by_industry} dataKey="count" nameKey="industry" innerRadius={45} outerRadius={80} paddingAngle={2}>
                {data.matches_by_industry.map((_, i) => <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />)}
              </Pie>
              <Tooltip /><Legend wrapperStyle={{ fontSize: 11 }} />
            </PieChart>
          </ResponsiveContainer>
        </div>
        <div className="card">
          <h2 className="mb-4 font-bold text-navy-900">Strengths of your top 5 matches</h2>
          <ResponsiveContainer width="100%" height={240}>
            <RadarChart data={radar} outerRadius={65} margin={{ left: 30, right: 30 }}>
              <PolarGrid /><PolarAngleAxis dataKey="factor" tick={{ fontSize: 10 }} />
              <Radar dataKey="score" stroke="#14b3a4" fill="#14b3a4" fillOpacity={0.35} />
              <Tooltip />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <h2 className="mb-3 mt-8 text-lg font-bold text-navy-900">Your top opportunities</h2>
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {data.top_matches.map((m) => <OpportunityCard key={m.business.id} item={m} onToggleSave={toggleSave} />)}
      </div>
    </>
  );
}
