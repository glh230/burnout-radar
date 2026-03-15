import React, { useState } from 'react';
import { Activity } from 'lucide-react';
import { useApi } from '../hooks/useApi';
import RiskMeter from './RiskMeter';
import CommitHeatmap from './CommitHeatmap';
import MoodTracker from './MoodTracker';
import WeeklyReport from './WeeklyReport';

export default function Dashboard() {
  const [email, setEmail] = useState('');
  const [activeEmail, setActiveEmail] = useState('');
  const [refreshKey, setRefreshKey] = useState(0);

  const { data: burnout, loading: bl, refetch: rBurnout } = useApi(
    activeEmail ? '/analysis/burnout' : null,
    activeEmail ? { author_email: activeEmail } : {}
  );
  const { data: report, loading: rl, refetch: rReport } = useApi(
    activeEmail ? '/analysis/weekly-report' : null,
    activeEmail ? { author_email: activeEmail } : {}
  );

  const handleSearch = (e) => {
    e.preventDefault();
    if (email.trim()) setActiveEmail(email.trim());
  };

  const handleMoodLogged = () => {
    setRefreshKey((k) => k + 1);
    rBurnout();
    rReport();
  };

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      {/* Header */}
      <header className="border-b border-gray-800 px-6 py-4 flex items-center gap-3">
        <Activity className="text-purple-400" size={28} />
        <div>
          <h1 className="text-xl font-bold text-white">BurnoutRadar</h1>
          <p className="text-xs text-gray-500">Developer Wellbeing Dashboard</p>
        </div>
      </header>

      <main className="max-w-5xl mx-auto p-6 space-y-6">
        {/* Search */}
        <form onSubmit={handleSearch} className="flex gap-3">
          <input
            type="email"
            placeholder="Enter developer email…"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="flex-1 bg-gray-900 border border-gray-700 rounded-xl px-4 py-3 text-sm text-gray-200 focus:outline-none focus:border-purple-500 placeholder-gray-600"
          />
          <button
            type="submit"
            className="px-6 py-3 bg-purple-600 hover:bg-purple-500 rounded-xl text-white font-semibold text-sm transition-colors"
          >
            Analyse
          </button>
        </form>

        {!activeEmail && (
          <div className="text-center py-16 text-gray-600">
            <Activity size={48} className="mx-auto mb-4 text-gray-800" />
            <p className="text-lg">Enter an email to start tracking burnout risk</p>
            <p className="text-sm mt-2">Connects to your git commit history and mood check-ins</p>
          </div>
        )}

        {activeEmail && (
          <>
            <p className="text-sm text-gray-500">Showing data for <span className="text-purple-400">{activeEmail}</span></p>

            {/* Row 1: Risk + Mood */}
            <div className="grid md:grid-cols-2 gap-6">
              {bl ? (
                <div className="bg-gray-900 rounded-2xl p-6 animate-pulse h-48 border border-gray-800" />
              ) : (
                <RiskMeter
                  riskScore={burnout?.risk_score ?? 0}
                  riskLevel={burnout?.risk_level ?? 'low'}
                  recommendation={burnout?.notes}
                />
              )}
              <MoodTracker authorEmail={activeEmail} onMoodLogged={handleMoodLogged} />
            </div>

            {/* Row 2: Heatmap */}
            {report && (
              <CommitHeatmap hourDistribution={report.commit_hour_distribution || {}} />
            )}

            {/* Row 3: Weekly report */}
            {rl ? (
              <div className="bg-gray-900 rounded-2xl p-6 animate-pulse h-40 border border-gray-800" />
            ) : (
              <WeeklyReport report={report} />
            )}
          </>
        )}
      </main>
    </div>
  );
}
