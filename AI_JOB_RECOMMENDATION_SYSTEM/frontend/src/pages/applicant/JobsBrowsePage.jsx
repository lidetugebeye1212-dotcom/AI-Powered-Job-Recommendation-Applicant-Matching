import { useEffect, useState } from "react";
import { Search } from "lucide-react";
import DashboardLayout from "../../layouts/DashboardLayout";
import MatchScoreBadge from "../../components/MatchScoreBadge";
import api from "../../services/api";

export default function JobsBrowsePage() {
  const [jobs, setJobs] = useState([]);
  const [q, setQ] = useState("");
  const [workType, setWorkType] = useState("");
  const [scores, setScores] = useState({});
  const [feedbackMsg, setFeedbackMsg] = useState("");

  const fetchJobs = async () => {
    const params = {};
    if (q.trim()) params.q = q.trim();
    if (workType) params.work_type = workType;
    const res = await api.get("/jobs/", { params });
    setJobs(res.data.results || []);
  };

  useEffect(() => {
    fetchJobs();
  }, []);

  const checkMatch = async (jobId) => {
    const res = await api.get(`/matching/jobs/${jobId}/score/`);
    setScores((prev) => ({ ...prev, [jobId]: res.data }));
  };

  const handleApply = async (job) => {
    setFeedbackMsg("");
    try {
      await api.post("/applications/", { job: job.id });
      setFeedbackMsg(`Application submitted for ${job.title}.`);
    } catch (err) {
      setFeedbackMsg(err.response?.data?.detail || "Already applied or unavailable.");
    }
  };

  return (
    <DashboardLayout title="Browse Active Jobs">
      <div className="mb-5 flex flex-wrap gap-3 rounded-xl border border-slate-200 bg-white p-4">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            type="text"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Search by title, skill, company, or location..."
            className="w-full rounded-lg border border-slate-300 py-2 pl-9 pr-3 text-sm"
          />
        </div>
        <select
          value={workType}
          onChange={(e) => setWorkType(e.target.value)}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
        >
          <option value="">All Work Types</option>
          <option value="remote">Remote</option>
          <option value="hybrid">Hybrid</option>
          <option value="onsite">On-site</option>
        </select>
        <button
          onClick={fetchJobs}
          className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700"
        >
          Search
        </button>
      </div>

      {feedbackMsg && (
        <div className="mb-4 rounded-lg border border-indigo-200 bg-indigo-50 px-4 py-2 text-sm text-indigo-800">
          {feedbackMsg}
        </div>
      )}

      <div className="space-y-4">
        {jobs.map((job) => {
          const match = scores[job.id];
          return (
            <div
              key={job.id}
              className="rounded-xl border border-slate-200 bg-white p-5"
            >
              <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-start">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="text-base font-semibold text-slate-900">
                      {job.title}
                    </h3>
                    {match && <MatchScoreBadge score={match.overall_score} />}
                  </div>
                  <p className="mt-1 text-sm text-slate-600">
                    {job.company_name} · {job.location} · {job.work_type} ·{" "}
                    {job.employment_type}
                  </p>
                  <p className="mt-2 text-sm text-slate-700">{job.description}</p>
                  {job.required_skills?.length > 0 && (
                    <div className="mt-3 flex flex-wrap gap-1.5">
                      {job.required_skills.map((sk) => (
                        <span
                          key={sk.id}
                          className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700"
                        >
                          {sk.name}
                        </span>
                      ))}
                    </div>
                  )}
                  {match && (
                    <p className="mt-2 text-xs text-slate-500">
                      Matched: {match.matched_skills.join(", ") || "None"} | Missing:{" "}
                      {match.missing_skills.join(", ") || "None"}
                    </p>
                  )}
                </div>

                <div className="flex shrink-0 gap-2">
                  <button
                    onClick={() => checkMatch(job.id)}
                    className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
                  >
                    Check AI Match
                  </button>
                  <button
                    onClick={() => handleApply(job)}
                    className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                  >
                    Apply Now
                  </button>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </DashboardLayout>
  );
}
