import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import DashboardLayout from "../../layouts/DashboardLayout";
import MatchScoreBadge from "../../components/MatchScoreBadge";
import api from "../../services/api";

export default function JobCandidatesPage() {
  const { jobId } = useParams();
  const [candidates, setCandidates] = useState([]);
  const [applications, setApplications] = useState([]);

  const load = async () => {
    const [candRes, appRes] = await Promise.all([
      api.get(`/matching/jobs/${jobId}/candidates/`),
      api.get(`/applications/?job_id=${jobId}`),
    ]);
    setCandidates(candRes.data.results || []);
    setApplications(appRes.data.results || []);
  };

  useEffect(() => {
    load();
  }, [jobId]);

  const updateAppStatus = async (appId, newStatus) => {
    await api.post(`/applications/${appId}/status/`, { status: newStatus });
    load();
  };

  return (
    <DashboardLayout title="AI Ranked Candidates & Applications">
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <h2 className="text-base font-semibold text-slate-900">
            Top AI-Matched Candidates
          </h2>
          <div className="mt-4 space-y-3">
            {candidates.length === 0 ? (
              <p className="text-sm text-slate-500">No open-to-work candidates found.</p>
            ) : (
              candidates.map((c) => (
                <div
                  key={c.id}
                  className="rounded-xl border border-slate-200 p-4 text-sm"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-slate-900">
                      {c.applicant_name || c.applicant_email}
                    </span>
                    <MatchScoreBadge score={c.overall_score} />
                  </div>
                  <p className="mt-1 text-xs text-slate-500">{c.applicant_email}</p>
                  <p className="mt-2 text-xs text-slate-600">
                    Skills: {c.skill_score}% · Exp: {c.experience_score}% · Semantic:{" "}
                    {c.semantic_score}%
                  </p>
                  <p className="mt-1 text-xs text-emerald-700">
                    Matched: {c.matched_skills.join(", ") || "None"}
                  </p>
                  {c.missing_skills.length > 0 && (
                    <p className="mt-0.5 text-xs text-rose-600">
                      Missing: {c.missing_skills.join(", ")}
                    </p>
                  )}
                </div>
              ))
            )}
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <h2 className="text-base font-semibold text-slate-900">
            Submitted Applications
          </h2>
          <div className="mt-4 space-y-3">
            {applications.length === 0 ? (
              <p className="text-sm text-slate-500">No applications submitted yet.</p>
            ) : (
              applications.map((app) => (
                <div
                  key={app.id}
                  className="rounded-xl border border-slate-200 p-4 text-sm"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-slate-900">
                      {app.applicant_email}
                    </span>
                    {app.match_score_snapshot !== null && (
                      <MatchScoreBadge score={app.match_score_snapshot} />
                    )}
                  </div>
                  <p className="mt-1 text-xs capitalize text-slate-500">
                    Status: {app.status.replace("_", " ")}
                  </p>
                  <div className="mt-3 flex flex-wrap gap-2">
                    <button
                      onClick={() => updateAppStatus(app.id, "shortlisted")}
                      className="rounded-lg bg-emerald-600 px-3 py-1 text-xs font-semibold text-white hover:bg-emerald-700"
                    >
                      Shortlist
                    </button>
                    <button
                      onClick={() => updateAppStatus(app.id, "rejected")}
                      className="rounded-lg border border-slate-200 px-3 py-1 text-xs font-medium text-slate-600 hover:bg-slate-50"
                    >
                      Reject
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
