import { useEffect, useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import {
  Bell,
  Briefcase,
  FileText,
  LayoutDashboard,
  LogOut,
  PlusCircle,
  Sparkles,
  UserCheck,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";

const NAV_BY_ROLE = {
  applicant: [
    { to: "/applicant", label: "Dashboard", icon: LayoutDashboard, end: true },
    { to: "/applicant/jobs", label: "Browse Jobs", icon: Briefcase },
    { to: "/applicant/applications", label: "Applications", icon: FileText },
    { to: "/applicant/profile", label: "Profile & Resume", icon: UserCheck },
  ],
  employer: [
    { to: "/employer", label: "Dashboard", icon: LayoutDashboard, end: true },
    { to: "/employer/post-job", label: "Post a Job", icon: PlusCircle },
  ],
  admin: [
    { to: "/admin", label: "Platform Analytics", icon: LayoutDashboard, end: true },
  ],
};

export default function DashboardLayout({ title, children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    api
      .get("/notifications/?unread=true")
      .then((res) => setUnreadCount(res.data?.count ?? 0))
      .catch(() => {});
  }, []);

  const markAllRead = async () => {
    try {
      await api.post("/notifications/mark-all-read/");
      setUnreadCount(0);
    } catch {
      // ignore
    }
  };

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const navItems = NAV_BY_ROLE[user?.role] || [];

  return (
    <div className="min-h-screen bg-slate-50 md:flex">
      <aside className="w-full border-b border-slate-200 bg-white md:w-64 md:border-b-0 md:border-r">
        <div className="flex items-center gap-2 border-b border-slate-100 px-5 py-4">
          <Sparkles className="h-6 w-6 text-indigo-600" />
          <Link to="/" className="text-lg font-bold text-slate-900">
            TalentMatch AI
          </Link>
        </div>

        <nav className="space-y-1 p-3">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) =>
                  `flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium transition ${
                    isActive
                      ? "bg-indigo-50 text-indigo-700"
                      : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                  }`
                }
              >
                <Icon className="h-4 w-4" />
                {item.label}
              </NavLink>
            );
          })}
        </nav>

        <div className="border-t border-slate-100 p-4 text-xs text-slate-500">
          <p className="font-medium text-slate-700">{user?.email}</p>
          <p className="capitalize">Role: {user?.role}</p>
          <button
            onClick={handleLogout}
            className="mt-3 flex w-full items-center justify-center gap-2 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100"
          >
            <LogOut className="h-3.5 w-3.5" />
            Sign Out
          </button>
        </div>
      </aside>

      <div className="flex-1">
        <header className="flex items-center justify-between border-b border-slate-200 bg-white px-6 py-4">
          <h1 className="text-xl font-semibold text-slate-900">{title}</h1>
          <button
            onClick={markAllRead}
            title="Mark notifications read"
            className="relative rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-50"
          >
            <Bell className="h-4 w-4" />
            {unreadCount > 0 && (
              <span className="absolute -right-1 -top-1 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-indigo-600 px-1 text-[10px] font-bold text-white">
                {unreadCount}
              </span>
            )}
          </button>
        </header>

        <main className="mx-auto max-w-6xl p-6">{children}</main>
      </div>
    </div>
  );
}
