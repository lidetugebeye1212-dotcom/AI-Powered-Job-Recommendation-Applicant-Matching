import { useEffect, useState } from "react";
import { Trash2, Upload } from "lucide-react";
import DashboardLayout from "../../layouts/DashboardLayout";
import api from "../../services/api";

export default function ApplicantProfilePage() {
  const [profile, setProfile] = useState(null);
  const [newSkill, setNewSkill] = useState("");
  const [resumes, setResumes] = useState([]);
  const [statusMsg, setStatusMsg] = useState("");

  const loadAll = async () => {
    const [profRes, resRes] = await Promise.all([
      api.get("/applicants/me/"),
      api.get("/resumes/"),
    ]);
    setProfile(profRes.data);
    setResumes(resRes.data.results || []);
  };

  useEffect(() => {
    loadAll();
  }, []);

  const saveProfile = async (e) => {
    e.preventDefault();
    setStatusMsg("");
    const res = await api.patch("/applicants/me/", {
      headline: profile.headline,
      summary: profile.summary,
      location: profile.location,
      years_of_experience: Number(profile.years_of_experience || 0),
      desired_job_title: profile.desired_job_title,
      desired_work_type: profile.desired_work_type,
    });
    setProfile(res.data);
    setStatusMsg("Profile updated.");
  };

  const addSkill = async (e) => {
    e.preventDefault();
    if (!newSkill.trim()) return;
    await api.post("/applicants/me/skills/", { name: newSkill.trim() });
    setNewSkill("");
    loadAll();
  };

  const deleteSkill = async (id) => {
    await api.delete(`/applicants/me/skills/${id}/`);
    loadAll();
  };

  const uploadResume = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    setStatusMsg("Uploading and parsing resume...");
    try {
      const res = await api.post("/resumes/", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      await api.post(`/resumes/${res.data.id}/apply-skills/`);
      setStatusMsg("Resume parsed and extracted skills synced to your profile.");
      loadAll();
    } catch (err) {
      setStatusMsg(err.response?.data?.file?.[0] || "Resume upload failed.");
    }
  };

  if (!profile) {
    return <DashboardLayout title="Profile & Resume">Loading...</DashboardLayout>;
  }

  return (
    <DashboardLayout title="Profile & Resume">
      {statusMsg && (
        <div className="mb-4 rounded-lg border border-indigo-200 bg-indigo-50 px-4 py-2 text-sm text-indigo-800">
          {statusMsg}
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        <form
          onSubmit={saveProfile}
          className="space-y-4 rounded-xl border border-slate-200 bg-white p-5"
        >
          <div className="flex items-center justify-between">
            <h2 className="text-base font-semibold text-slate-900">
              Professional Profile
            </h2>
            <span className="text-xs font-semibold text-indigo-600">
              {profile.completion_percentage}% Complete
            </span>
          </div>

          <input
            type="text"
            placeholder="Headline (e.g. Backend Python Developer)"
            value={profile.headline}
            onChange={(e) => setProfile({ ...profile, headline: e.target.value })}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
          <textarea
            rows={3}
            placeholder="Summary"
            value={profile.summary}
            onChange={(e) => setProfile({ ...profile, summary: e.target.value })}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
          <div className="grid grid-cols-2 gap-3">
            <input
              type="text"
              placeholder="Location"
              value={profile.location}
              onChange={(e) => setProfile({ ...profile, location: e.target.value })}
              className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
            <input
              type="number"
              min={0}
              placeholder="Years Experience"
              value={profile.years_of_experience}
              onChange={(e) =>
                setProfile({ ...profile, years_of_experience: e.target.value })
              }
              className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <input
              type="text"
              placeholder="Desired Job Title"
              value={profile.desired_job_title}
              onChange={(e) =>
                setProfile({ ...profile, desired_job_title: e.target.value })
              }
              className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
            <select
              value={profile.desired_work_type}
              onChange={(e) =>
                setProfile({ ...profile, desired_work_type: e.target.value })
              }
              className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
            >
              <option value="any">Any Work Type</option>
              <option value="remote">Remote</option>
              <option value="hybrid">Hybrid</option>
              <option value="onsite">On-site</option>
            </select>
          </div>
          <button
            type="submit"
            className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700"
          >
            Save Profile
          </button>
        </form>

        <div className="space-y-6">
          <div className="rounded-xl border border-slate-200 bg-white p-5">
            <h2 className="text-base font-semibold text-slate-900">Skills</h2>
            <form onSubmit={addSkill} className="mt-3 flex gap-2">
              <input
                type="text"
                placeholder="Add skill (e.g. Python)"
                value={newSkill}
                onChange={(e) => setNewSkill(e.target.value)}
                className="flex-1 rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
              />
              <button
                type="submit"
                className="rounded-lg bg-slate-900 px-3 py-1.5 text-sm font-medium text-white"
              >
                Add
              </button>
            </form>
            <div className="mt-3 flex flex-wrap gap-2">
              {profile.skills.map((skill) => (
                <span
                  key={skill.id}
                  className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 px-3 py-1 text-xs font-medium text-indigo-700"
                >
                  {skill.name}
                  <button
                    onClick={() => deleteSkill(skill.id)}
                    className="text-indigo-500 hover:text-indigo-900"
                  >
                    <Trash2 className="h-3 w-3" />
                  </button>
                </span>
              ))}
            </div>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-5">
            <h2 className="text-base font-semibold text-slate-900">
              Resume Upload (PDF / DOCX)
            </h2>
            <label className="mt-3 flex cursor-pointer items-center justify-center gap-2 rounded-lg border-2 border-dashed border-slate-300 p-4 text-sm text-slate-600 hover:border-indigo-400">
              <Upload className="h-4 w-4" />
              <span>Choose PDF or DOCX resume</span>
              <input
                type="file"
                accept=".pdf,.docx"
                onChange={uploadResume}
                className="hidden"
              />
            </label>
            <div className="mt-3 space-y-2">
              {resumes.map((r) => (
                <div
                  key={r.id}
                  className="flex items-center justify-between rounded-lg border border-slate-100 bg-slate-50 px-3 py-2 text-xs"
                >
                  <span className="font-medium text-slate-800">
                    {r.original_filename} {r.is_primary ? "(Primary)" : ""}
                  </span>
                  <span className="capitalize text-slate-500">{r.parsing_status}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
