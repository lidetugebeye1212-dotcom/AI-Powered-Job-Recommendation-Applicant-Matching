import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import DashboardLayout from "../../layouts/DashboardLayout";
import api from "../../services/api";

export default function EmployerDashboard() {
  const [profile, setProfile] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [companyForm, setCompanyForm] = useState({
    name: "",
    industry: "",
    location: "",
  });

  const loadData = async () => {
    const [profRes, anaRes, jobsRes] = await Promise.all([
      api.get("/employers/me/"),
      api.get("/analytics/employer/"),
      api.get("/jobs/?mine=true"),
    ]);
    setProfile(profRes.data);
    setAnalytics(anaRes.data);
    setJobs(jobsRes.data.results || []);
  };

  useEffect(() => {
    loadData();
  }, []);

  const createCompany = async (e) => {
    e.preventDefault();
    await api.post("/employers/companies/", companyForm);
    loadData();
  };

  const closeJob = async (jobId) => {
    await api.post(`/jobs/${jobId}/close/`);
    loadData();
  };

  return (
    <DashboardLayout title="Employer Dashboard">
      {analytics && (
        <div className="mb-6 grid gap-4 sm:grid-cols-4">
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-medium text-slate-500">Total Jobs</p>
            <p className="mt-1 text-2xl font-bold text-slate-900">{analytics.jobs_total}</p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-medium text-slate-500">Open Jobs</p>
            <p className="mt-1 text-2xl font-bold text-emerald-600">{analytics.jobs_active}</p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-medium text-slate-500">Applications</p>
            <p className="mt-1 text-2xl font-bold text-indigo-600">
              {analytics.applications_total}
            </p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-medium text-slate-500">Interviews</p>
            <p className="mt-1 text-2xl font-bold text-slate-900">
              {analytics.interviews_total}
            </p>
          </div>
        </div>
      )}

      {profile && !profile.company && (
        <form
          onSubmit={createCompany}
          className="mb-6 space-y-3 rounded-xl border border-amber-200 bg-amber-50 p-5"
        >
          <h2 className="text-sm font-semibold text-amber-900">
            Create Your Company Profile First
          </h2>
          <div className="grid gap-3 sm:grid-cols-3">
            <input
              type="text"
              required
              placeholder="Company Name"
              value={companyForm.name}
              onChange={(e) => setCompanyForm({ ...companyForm, name: e.target.value })}
              className="rounded-lg border border-amber-300 bg-white px-3 py-2 text-sm"
            />
            <input
              type="text"
              placeholder="Industry"
              value={companyForm.industry}
              onChange={(e) =>
                setCompanyForm({ ...companyForm, industry: e.target.value })
              }
              className="rounded-lg border border-amber-300 bg-white px-3 py-2 text-sm"
            />
            <input
              type="text"
              placeholder="Location"
              value={companyForm.location}
              onChange={(e) =>
                setCompanyForm({ ...companyForm, location: e.target.value })
              }
              className="rounded-lg border border-amber-300 bg-white px-3 py-2 text-sm"
            />
          </div>
          <button
            type="submit"
            className="rounded-lg bg-amber-700 px-4 py-2 text-xs font-semibold text-white hover:bg-amber-800"
          >
            Save Company
          </button>
        </form>
      )}

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-slate-900">Your Job Postings</h2>
          <Link
            to="/employer/post-job"
            className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
          >
            + Post Job
          </Link>
        </div>

        <div className="mt-4 space-y-3">
          {jobs.length === 0 ? (
            <p className="text-sm text-slate-500">No jobs posted yet.</p>
          ) : (
            jobs.map((job) => (
              <div
                key={job.id}
                className="flex flex-col justify-between gap-3 rounded-xl border border-slate-200 p-4 sm:flex-row sm:items-center"
              >
                <div>
                  <h3 className="font-semibold text-slate-900">{job.title}</h3>
                  <p className="text-xs text-slate-500">
                    {job.location} · {job.work_type} · Status:{" "}
                    <span className="font-semibold uppercase">{job.status}</span>
                  </p>
                </div>

                <div className="flex items-center gap-2">
                  <Link
                    to={`/employer/jobs/${job.id}/candidates`}
                    className="rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100"
                  >
                    AI Ranked Candidates
                  </Link>
                  {job.status !== "closed" && (
                    <button
                      onClick={() => closeJob(job.id)}
                      className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-50"
                    >
                      Close
                    </button>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
