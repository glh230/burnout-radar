import React from 'react';
import { Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Tooltip,
  Legend,
} from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend);

export default function CommitHeatmap({ hourDistribution = {} }) {
  const hours = Array.from({ length: 24 }, (_, i) => i);
  const counts = hours.map((h) => hourDistribution[String(h)] || 0);

  // Colour bars: late-night (22-6) in red/orange, daytime in purple
  const barColors = hours.map((h) => {
    const isLateNight = h >= 22 || h < 6;
    return isLateNight ? 'rgba(239, 68, 68, 0.75)' : 'rgba(168, 85, 247, 0.7)';
  });

  const data = {
    labels: hours.map((h) => `${String(h).padStart(2, '0')}:00`),
    datasets: [
      {
        label: 'Commits by Hour',
        data: counts,
        backgroundColor: barColors,
        borderRadius: 4,
      },
    ],
  };

  const options = {
    responsive: true,
    plugins: {
      legend: { display: false },
      tooltip: {
        callbacks: {
          label: (ctx) => `${ctx.parsed.y} commit${ctx.parsed.y !== 1 ? 's' : ''}`,
        },
      },
    },
    scales: {
      x: {
        ticks: { color: '#9ca3af', font: { size: 10 } },
        grid: { color: 'rgba(255,255,255,0.05)' },
      },
      y: {
        ticks: { color: '#9ca3af', stepSize: 1 },
        grid: { color: 'rgba(255,255,255,0.05)' },
        beginAtZero: true,
      },
    },
  };

  return (
    <div className="bg-gray-900 rounded-2xl p-6 shadow-lg border border-gray-800">
      <h2 className="text-lg font-semibold text-gray-300 mb-1">Commit Hour Distribution</h2>
      <p className="text-xs text-gray-500 mb-4">
        <span className="inline-block w-3 h-3 rounded-sm bg-red-500 mr-1" />
        Late night (22:00 – 06:00)
        <span className="inline-block w-3 h-3 rounded-sm bg-purple-500 ml-3 mr-1" />
        Daytime
      </p>
      <Bar data={data} options={options} />
    </div>
  );
}
