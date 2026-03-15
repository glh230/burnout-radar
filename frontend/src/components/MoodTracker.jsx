import React, { useState } from 'react';
import { postMood } from '../hooks/useApi';

const MOODS = [
  { score: 1, emoji: '😩', label: 'Exhausted' },
  { score: 2, emoji: '😔', label: 'Struggling' },
  { score: 3, emoji: '😐', label: 'Neutral' },
  { score: 4, emoji: '🙂', label: 'Good' },
  { score: 5, emoji: '😄', label: 'Great' },
];

export default function MoodTracker({ authorEmail, onMoodLogged }) {
  const [selected, setSelected] = useState(null);
  const [notes, setNotes] = useState('');
  const [status, setStatus] = useState(null); // 'saving' | 'ok' | 'error'

  const handleSubmit = async () => {
    if (!selected) return;
    setStatus('saving');
    try {
      await postMood({ author_email: authorEmail, score: selected, notes });
      setStatus('ok');
      setSelected(null);
      setNotes('');
      onMoodLogged?.();
      setTimeout(() => setStatus(null), 3000);
    } catch {
      setStatus('error');
    }
  };

  return (
    <div className="bg-gray-900 rounded-2xl p-6 shadow-lg border border-gray-800">
      <h2 className="text-lg font-semibold text-gray-300 mb-4">How are you feeling today?</h2>
      <div className="flex justify-between mb-4">
        {MOODS.map(({ score, emoji, label }) => (
          <button
            key={score}
            onClick={() => setSelected(score)}
            title={label}
            className={`flex flex-col items-center gap-1 p-2 rounded-xl transition-all border ${
              selected === score
                ? 'border-purple-500 bg-purple-900/40 scale-110'
                : 'border-gray-700 hover:border-gray-500'
            }`}
          >
            <span className="text-3xl">{emoji}</span>
            <span className="text-xs text-gray-400">{label}</span>
          </button>
        ))}
      </div>
      <textarea
        className="w-full bg-gray-800 rounded-lg p-3 text-sm text-gray-300 border border-gray-700 focus:outline-none focus:border-purple-500 resize-none"
        rows={2}
        placeholder="Optional notes…"
        value={notes}
        onChange={(e) => setNotes(e.target.value)}
      />
      <button
        onClick={handleSubmit}
        disabled={!selected || status === 'saving'}
        className="mt-3 w-full py-2 rounded-lg bg-purple-600 hover:bg-purple-500 disabled:opacity-40 text-white font-semibold transition-colors"
      >
        {status === 'saving' ? 'Saving…' : 'Log Mood'}
      </button>
      {status === 'ok' && <p className="text-green-400 text-sm mt-2 text-center">✅ Mood logged!</p>}
      {status === 'error' && <p className="text-red-400 text-sm mt-2 text-center">Failed to save. Try again.</p>}
    </div>
  );
}
