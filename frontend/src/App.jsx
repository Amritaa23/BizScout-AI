import { Route, Routes, Navigate } from "react-router-dom";
import ProtectedRoute, { GuestRoute } from "./components/ProtectedRoute";
import AppLayout from "./layouts/AppLayout";
import PublicLayout from "./layouts/PublicLayout";
import Landing from "./pages/Landing";
import Login from "./pages/Login";
import Register from "./pages/Register";
import QuickStart from "./pages/QuickStart";
import Dashboard from "./pages/Dashboard";
import Profile from "./pages/Profile";
import EditProfile from "./pages/EditProfile";
import Discover from "./pages/Discover";
import Matches from "./pages/Matches";
import OpportunityDetails from "./pages/OpportunityDetails";
import SmartSearch from "./pages/SmartSearch";
import ValueChain from "./pages/ValueChain";
import Saved from "./pages/Saved";
import Inquiries from "./pages/Inquiries";
import Account from "./pages/Account";
import AdminDashboard from "./pages/admin/AdminDashboard";
import AdminBusinesses from "./pages/admin/AdminBusinesses";
import AdminUpload from "./pages/admin/AdminUpload";
import AdminAnalytics from "./pages/admin/AdminAnalytics";
import AdminNetwork from "./pages/admin/AdminNetwork";

export default function App() {
  return (
    <Routes>
      <Route element={<PublicLayout />}>
        <Route path="/" element={<Landing />} />
        <Route element={<GuestRoute />}>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/start" element={<QuickStart />} />
        </Route>
      </Route>

      <Route element={<ProtectedRoute role="business" />}>
        <Route element={<AppLayout />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/profile/edit" element={<EditProfile />} />
          <Route path="/discover" element={<Discover />} />
          <Route path="/matches" element={<Matches />} />
          <Route path="/search" element={<SmartSearch />} />
          <Route path="/chains" element={<ValueChain />} />
          <Route path="/opportunities/:id" element={<OpportunityDetails />} />
          <Route path="/saved" element={<Saved />} />
          <Route path="/inquiries" element={<Inquiries />} />
          <Route path="/account" element={<Account />} />
        </Route>
      </Route>

      <Route element={<ProtectedRoute role="admin" />}>
        <Route element={<AppLayout />}>
          <Route path="/admin" element={<AdminDashboard />} />
          <Route path="/admin/businesses" element={<AdminBusinesses />} />
          <Route path="/admin/upload" element={<AdminUpload />} />
          <Route path="/admin/analytics" element={<AdminAnalytics />} />
          <Route path="/admin/network" element={<AdminNetwork />} />
        </Route>
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}