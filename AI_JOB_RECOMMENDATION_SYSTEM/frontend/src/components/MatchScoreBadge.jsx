export default function MatchScoreBadge({ score, label = "Match" }) {
  const numeric = Number(score ?? 0);
  const colorClass =
    numeric >= 75
      ? "bg-emerald-50 text-emerald-700 border-emerald-200"
      : numeric >= 50
        ? "bg-amber-50 text-amber-700 border-amber-200"
        : "bg-slate-100 text-slate-700 border-slate-200";

  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-semibold ${colorClass}`}
    >
      <span>{Math.round(numeric)}%</span>
      <span className="font-normal opacity-80">{label}</span>
    </span>
  );
}
