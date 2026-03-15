import React from 'react';
import { format } from 'date-fns';

const StatCard = ({ label, value, sub }) => (
  <div className="bg-gray-800 rounded-xl p-4 flex flex-col gap-1">
    <span className="text-xs text-gray-400 uppercase tracking-wide">{label}</span>
    <span className="text-2xl font-bold text-white">{value ?? '—'}</span>
    {sub && <span className="text-xs text-gray-500">{sub}</span>}
  </div>
);

export default function WeeklyReport({ report }) {
  if (!report) return null;

  const weekStart = report.week_start ? format(new Date(report.week_start), 'MMM d') : '—';
  const weekEnd   = report.week_end   ? format(new Date(report.week_end),   'MMM d') : '—';

  return (
    <div className="bg-gray-900 rounded-2xl p-6 shadow-lg border border-gray-800">
      <h2 className="text-lg font-semibold text-gray-300 mb-1">Weekly Report</h2>
      <p className="text-xs text-gray-500 mb-4">{weekStart} – {weekEnd}</p>
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
        <StatCard label="Total Commits"   value={report.total_commits} />
        <StatCard label="Late-Night 🌙"  value={report.late_night_commits} sub="after 22:00" />
        <StatCard label="Weekend 📅"      value={report.weekend_commits}   sub="Sat & Sun" />
        <StatCard label="Busiest Day"     value={report.busiest_day} />
        <StatCard label="Avg Mood"        value={report.avg_mood ?? 'N/A'} sub="out of 5" />
        <StatCard
          label="Risk"
          value={`${Math.round((report.risk_score ?? 0) * 100)}%`}
          sub={report.risk_level}
        />
      </div>
      {report.recommendation && (
        <p className="mt-4 text-sm text-gray-400 border-t border-gray-800 pt-3">
          {report.recommendation}
        </p>
      )}
    </div>
  );
}
