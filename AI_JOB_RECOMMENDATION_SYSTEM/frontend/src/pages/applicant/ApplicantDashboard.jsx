import { useEffect, useState } from "react";
import { Bookmark, CheckCircle2, XCircle } from "lucide-react";
import DashboardLayout from "../../layouts/DashboardLayout";
import MatchScoreBadge from "../../components/MatchScoreBadge";
import api from "../../services/api";

export default function ApplicantDashboard() {
  const [analytics, setAnalytics] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");

  const loadData = async () => {
    setLoading(true);
    try {
      const [anaRes, recRes] = await Promise.all([
        api.get("/analytics/applicant/"),
        api.get("/recommendations/my-jobs/"),
      ]);
      setAnalytics(anaRes.data);
      setRecommendations(recRes.data.results || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const sendFeedback = async (recId, action) => {
    await api.post(`/recommendations/${recId}/feedback/`, { action });
    if (action === "dismissed") {
      setRecommendations((prev) => prev.filter((r) => r.id !== recId));
    } else {
      setRecommendations((prev) =>
        prev.map((r) => (r.id === recId ? { ...r, status: action } : r))
      );
    }
  };

  const applyToJob = async (rec) => {
    setMessage("");
    try {
      await api.post("/applications/", { job: rec.job_id });
      await sendFeedback(rec.id, "applied");
      setMessage(`Applied to ${rec.job_title}!`);
    } catch (err) {
      setMessage(err.response?.data?.detail || "Could not submit application.");
    }
  };

  return (
    <DashboardLayout title="Applicant Dashboard">
      {analytics && (
        <div className="mb-6 grid gap-4 sm:grid-cols-4">
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-medium text-slate-500">Profile Completion</p>
            <p className="mt-1 text-2xl font-bold text-indigo-600">
              {analytics.profile_completion_percentage}%
            </p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-medium text-slate-500">Skills Listed</p>
            <p className="mt-1 text-2xl font-bold text-slate-900">
              {analytics.skills_count}
            </p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-medium text-slate-500">Applications</p>
            <p className="mt-1 text-2xl font-bold text-slate-900">
              {analytics.applications_total}
            </p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-medium text-slate-500">Saved Jobs</p>
            <p className="mt-1 text-2xl font-bold text-slate-900">
              {analytics.saved_recommendations}
            </p>
          </div>
        </div>
      )}

      {message && (
        <div className="mb-4 rounded-lg border border-indigo-200 bg-indigo-50 px-4 py-2.5 text-sm text-indigo-800">
          {message}
        </div>
      )}

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <h2 className="text-base font-semibold text-slate-900">
          Personalized AI Job Recommendations
        </h2>
        <p className="mt-0.5 text-sm text-slate-500">
          Ranked by skill overlap, experience, and semantic similarity.
        </p>

        {loading ? (
          <p className="mt-6 text-sm text-slate-500">Loading recommendations...</p>
        ) : recommendations.length === 0 ? (
          <p className="mt-6 text-sm text-slate-500">
            No active recommendations yet. Complete your profile or check back later.
          </p>
        ) : (
          <div className="mt-4 space-y-3">
            {recommendations.map((rec) => (
              <div
                key={rec.id}
                className="flex flex-col justify-between gap-4 rounded-xl border border-slate-200 p-4 sm:flex-row sm:items-center"
              >
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="font-semibold text-slate-900">{rec.job_title}</h3>
                    <MatchScoreBadge score={rec.score} />
                    {rec.status === "saved" && (
                      <span className="rounded bg-indigo-50 px-2 py-0.5 text-xs font-medium text-indigo-700">
                        Saved
                      </span>
                    )}
                    {rec.status === "applied" && (
                      <span className="rounded bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-700">
                        Applied
                      </span>
                    )}
                  </div>
                  <p className="mt-1 text-sm text-slate-600">
                    {rec.company_name} · {rec.location} · {rec.work_type}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">{rec.reason}</p>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    onClick={() => sendFeedback(rec.id, "saved")}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
                  >
                    <Bookmark className="h-3.5 w-3.5" />
                    Save
                  </button>
                  <button
                    onClick={() => sendFeedback(rec.id, "dismissed")}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-50"
                  >
                    <XCircle className="h-3.5 w-3.5" />
                    Dismiss
                  </button>
                  {rec.status !== "applied" && (
                    <button
                      onClick={() => applyToJob(rec)}
                      className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                    >
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      Apply
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
