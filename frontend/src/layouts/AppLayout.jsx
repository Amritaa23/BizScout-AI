import { useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  BarChart3, Bookmark, Building2, Compass, FileUp, LayoutDashboard, LogOut, Menu, MessageSquare,
  Network, ScanSearch, Settings, Sparkles, UserCircle, Users, X,
} from "lucide-react";
import { Logo } from "../components/ui";
import { useAuth } from "../context/AuthContext";

const BUSINESS_NAV = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/matches", label: "AI Matches", icon: Sparkles },
  { to: "/search", label: "Smart Search", icon: ScanSearch },
  { to: "/chains", label: "Value Chain", icon: Network },
  { to: "/discover", label: "Discover", icon: Compass },
  { to: "/saved", label: "Saved", icon: Bookmark },
  { to: "/inquiries", label: "Inquiries", icon: MessageSquare },
  { to: "/profile", label: "My Business", icon: Building2 },
];
const ADMIN_NAV = [
  { to: "/admin", label: "Overview", icon: LayoutDashboard, end: true },
  { to: "/admin/businesses", label: "Businesses", icon: Users },
  { to: "/admin/upload", label: "CSV Upload", icon: FileUp },
  { to: "/admin/analytics", label: "Analytics", icon: BarChart3 },
  { to: "/admin/network", label: "Supply Network", icon: Network },
];

export default function AppLayout() {
  const { user, logout, isAdmin } = useAuth();
  const [open, setOpen] = useState(false);
  const navigate = useNavigate();
  const nav = isAdmin ? ADMIN_NAV : BUSINESS_NAV;

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  const sidebar = (
    <div className="flex h-full flex-col bg-navy-900 text-navy-100">
      <div className="flex h-16 items-center justify-between px-5"><Logo light /><button className="lg:hidden" onClick={() => setOpen(false)} aria-label="Close menu"><X className="h-5 w-5" /></button></div>
      {isAdmin && <p className="px-5 pb-2 text-xs font-semibold uppercase tracking-wider text-teal-400">Administration</p>}
      <nav className="flex-1 space-y-1 px-3 py-2">
        {nav.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to} to={to} end={end} onClick={() => setOpen(false)}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition ${isActive ? "bg-teal-500 text-white" : "text-navy-200 hover:bg-navy-800 hover:text-white"}`
            }
          >
            <Icon className="h-5 w-5" /> {label}
          </NavLink>
        ))}
      </nav>
      <div className="border-t border-navy-800 p-4">
        <div className="mb-3 flex items-center gap-3">
          <UserCircle className="h-9 w-9 text-teal-400" />
          <div className="min-w-0">
            <p className="truncate text-sm font-semibold text-white">{user.full_name}</p>
            <p className="truncate text-xs text-navy-300">{user.email}</p>
          </div>
        </div>
        <div className="flex gap-2">
          {!isAdmin && (
            <NavLink to="/account" className="btn flex-1 whitespace-nowrap px-2 border border-navy-700 text-navy-100 hover:bg-navy-800" onClick={() => setOpen(false)}>
              <Settings className="h-4 w-4" /> Account
            </NavLink>
          )}
          <button onClick={handleLogout} className="btn flex-1 whitespace-nowrap px-2 border border-navy-700 text-navy-100 hover:bg-navy-800">
            <LogOut className="h-4 w-4" /> Log out
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen lg:flex">
      <aside className="hidden w-64 shrink-0 lg:block"><div className="fixed inset-y-0 w-64">{sidebar}</div></aside>
      {open && (
        <div className="fixed inset-0 z-40 lg:hidden">
          <div className="absolute inset-0 bg-navy-950/60" onClick={() => setOpen(false)} />
          <div className="absolute inset-y-0 left-0 w-64">{sidebar}</div>
        </div>
      )}
      <div className="min-w-0 flex-1">
        <header className="sticky top-0 z-30 flex h-14 items-center gap-3 border-b border-slate-200 bg-white px-4 lg:hidden">
          <button onClick={() => setOpen(true)} aria-label="Open menu"><Menu className="h-6 w-6 text-navy-800" /></button>
          <Logo />
        </header>
        <main className="mx-auto max-w-7xl p-4 sm:p-6 lg:p-8"><Outlet /></main>
      </div>
    </div>
  );
}
