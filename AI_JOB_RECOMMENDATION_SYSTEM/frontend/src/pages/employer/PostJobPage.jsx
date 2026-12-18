import { useState } from "react";
import { useNavigate } from "react-router-dom";
import DashboardLayout from "../../layouts/DashboardLayout";
import api from "../../services/api";

export default function PostJobPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    title: "",
    description: "",
    location: "",
    work_type: "remote",
    employment_type: "full_time",
    experience_level: "mid",
    min_experience_years: 2,
    skills_csv: "Python, Django",
  });
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    const required_skills = form.skills_csv
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean)
      .map((name) => ({ name, is_mandatory: true }));

    try {
      await api.post("/jobs/", {
        title: form.title,
        description: form.description,
        location: form.location,
        work_type: form.work_type,
        employment_type: form.employment_type,
        experience_level: form.experience_level,
        min_experience_years: Number(form.min_experience_years || 0),
        required_skills,
      });
      navigate("/employer");
    } catch (err) {
      setError(
        err.response?.data?.company ||
          err.response?.data?.detail ||
          "Could not create job posting."
      );
    }
  };

  return (
    <DashboardLayout title="Post a New Job">
      <form
        onSubmit={handleSubmit}
        className="mx-auto max-w-2xl space-y-4 rounded-xl border border-slate-200 bg-white p-6"
      >
        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
            {error}
          </div>
        )}

        <div>
          <label className="block text-sm font-medium text-slate-700">Job Title</label>
          <input
            type="text"
            required
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            placeholder="Senior Python & AI Engineer"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700">Description</label>
          <textarea
            rows={4}
            required
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-sm font-medium text-slate-700">Location</label>
            <input
              type="text"
              required
              value={form.location}
              onChange={(e) => setForm({ ...form, location: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              placeholder="Remote"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700">
              Min Experience (Years)
            </label>
            <input
              type="number"
              min={0}
              value={form.min_experience_years}
              onChange={(e) =>
                setForm({ ...form, min_experience_years: e.target.value })
              }
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
        </div>

        <div className="grid grid-cols-3 gap-3">
          <select
            value={form.work_type}
            onChange={(e) => setForm({ ...form, work_type: e.target.value })}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          >
            <option value="remote">Remote</option>
            <option value="hybrid">Hybrid</option>
            <option value="onsite">On-site</option>
          </select>
          <select
            value={form.employment_type}
            onChange={(e) => setForm({ ...form, employment_type: e.target.value })}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          >
            <option value="full_time">Full-time</option>
            <option value="part_time">Part-time</option>
            <option value="contract">Contract</option>
            <option value="internship">Internship</option>
          </select>
          <select
            value={form.experience_level}
            onChange={(e) => setForm({ ...form, experience_level: e.target.value })}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          >
            <option value="entry">Entry</option>
            <option value="mid">Mid</option>
            <option value="senior">Senior</option>
            <option value="lead">Lead</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700">
            Required Skills (comma-separated)
          </label>
          <input
            type="text"
            value={form.skills_csv}
            onChange={(e) => setForm({ ...form, skills_csv: e.target.value })}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
        </div>

        <button
          type="submit"
          className="rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700"
        >
          Publish Job
        </button>
      </form>
    </DashboardLayout>
  );
}
