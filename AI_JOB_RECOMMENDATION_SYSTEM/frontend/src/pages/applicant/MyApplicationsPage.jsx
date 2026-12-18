import { useEffect, useState } from "react";
import DashboardLayout from "../../layouts/DashboardLayout";
import MatchScoreBadge from "../../components/MatchScoreBadge";
import api from "../../services/api";

export default function MyApplicationsPage() {
  const [applications, setApplications] = useState([]);

  const load = async () => {
    const res = await api.get("/applications/");
    setApplications(res.data.results || []);
  };

  useEffect(() => {
    load();
  }, []);

  const withdraw = async (id) => {
    await api.post(`/applications/${id}/withdraw/`);
    load();
  };

  return (
    <DashboardLayout title="My Applications">
      <div className="space-y-4">
        {applications.length === 0 ? (
          <div className="rounded-xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
            You haven&apos;t applied to any jobs yet.
          </div>
        ) : (
          applications.map((app) => (
            <div
              key={app.id}
              className="rounded-xl border border-slate-200 bg-white p-5"
            >
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <div className="flex items-center gap-2">
                    <h3 className="font-semibold text-slate-900">{app.job_title}</h3>
                    {app.match_score_snapshot !== null && (
                      <MatchScoreBadge score={app.match_score_snapshot} />
                    )}
                  </div>
                  <p className="mt-0.5 text-sm text-slate-600">{app.company_name}</p>
                </div>

                <div className="flex items-center gap-2">
                  <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold capitalize text-slate-700">
                    {app.status.replace("_", " ")}
                  </span>
                  {app.status !== "withdrawn" && (
                    <button
                      onClick={() => withdraw(app.id)}
                      className="rounded-lg border border-slate-200 px-3 py-1 text-xs font-medium text-slate-600 hover:bg-slate-50"
                    >
                      Withdraw
                    </button>
                  )}
                </div>
              </div>

              {app.interviews?.length > 0 && (
                <div className="mt-3 rounded-lg bg-indigo-50 p-3 text-xs text-indigo-900">
                  <p className="font-semibold">Scheduled Interviews:</p>
                  {app.interviews.map((iv) => (
                    <p key={iv.id} className="mt-1">
                      {new Date(iv.scheduled_at).toLocaleString()} · {iv.mode} ·{" "}
                      {iv.location_or_link}
                    </p>
                  ))}
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </DashboardLayout>
  );
}
