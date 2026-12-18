import { useEffect, useState } from "react";
import DashboardLayout from "../../layouts/DashboardLayout";
import api from "../../services/api";

export default function AdminDashboard() {
  const [data, setData] = useState(null);

  useEffect(() => {
    api.get("/analytics/platform/").then((res) => setData(res.data));
  }, []);

  return (
    <DashboardLayout title="Administrator Platform Analytics">
      {!data ? (
        <p className="text-sm text-slate-500">Loading platform metrics...</p>
      ) : (
        <div className="grid gap-4 sm:grid-cols-3">
          <div className="rounded-xl border border-slate-200 bg-white p-5">
            <p className="text-xs font-medium text-slate-500">Total Users</p>
            <p className="mt-1 text-3xl font-bold text-slate-900">{data.users.total}</p>
            <p className="mt-1 text-xs text-slate-500">
              {data.users.applicants} applicants · {data.users.employers} employers
            </p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-5">
            <p className="text-xs font-medium text-slate-500">Active / Total Jobs</p>
            <p className="mt-1 text-3xl font-bold text-indigo-600">
              {data.jobs.active} / {data.jobs.total}
            </p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-5">
            <p className="text-xs font-medium text-slate-500">
              Applications & Avg Match
            </p>
            <p className="mt-1 text-3xl font-bold text-emerald-600">
              {data.applications.total}
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Avg Match Score: {data.average_match_score}% · Interviews:{" "}
              {data.applications.interviews}
            </p>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
