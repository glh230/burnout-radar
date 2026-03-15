import React from 'react';

const LEVELS = {
  low:      { color: 'text-green-400',  bar: 'bg-green-500',  label: '✅ Low Risk' },
  medium:   { color: 'text-yellow-400', bar: 'bg-yellow-500', label: '⚠️ Medium Risk' },
  high:     { color: 'text-orange-400', bar: 'bg-orange-500', label: '🔶 High Risk' },
  critical: { color: 'text-red-400',    bar: 'bg-red-600',    label: '🚨 Critical' },
};

export default function RiskMeter({ riskScore = 0, riskLevel = 'low', recommendation = '' }) {
  const meta = LEVELS[riskLevel] || LEVELS.low;
  const percent = Math.round(riskScore * 100);

  return (
    <div className="bg-gray-900 rounded-2xl p-6 shadow-lg border border-gray-800">
      <h2 className="text-lg font-semibold text-gray-300 mb-4">Burnout Risk Score</h2>
      <div className="flex items-end gap-3 mb-3">
        <span className={`text-5xl font-bold ${meta.color}`}>{percent}</span>
        <span className="text-gray-400 text-xl mb-1">/ 100</span>
      </div>
      {/* Progress bar */}
      <div className="w-full bg-gray-800 rounded-full h-3 mb-3">
        <div
          className={`h-3 rounded-full transition-all duration-700 ${meta.bar}`}
          style={{ width: `${percent}%` }}
        />
      </div>
      <p className={`font-semibold ${meta.color}`}>{meta.label}</p>
      {recommendation && (
        <p className="mt-3 text-sm text-gray-400 leading-relaxed">{recommendation}</p>
      )}
    </div>
  );
}
