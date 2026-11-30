import React from 'react';
import { Clock, Zap, Target } from 'lucide-react';

export default function DurationSelector({ selectedMinutes, onSelectDuration, isTrimming, actualWords }) {
  const durations = [
    { min: 2, label: '2 min', words: 290, desc: 'Viral / Teaser' },
    { min: 5, label: '5 min', words: 725, desc: 'Quick Recap' },
    { min: 10, label: '10 min', words: 1450, desc: 'YouTube Standard' },
    { min: 15, label: '15 min', words: 2175, desc: 'Deep Dive' },
    { min: 20, label: '20 min', words: 2900, desc: 'Extended Analysis' },
    { min: 30, label: '30 min', words: 4350, desc: 'Master Chronicle' },
  ];

  const currentDurationObj = durations.find((d) => d.min === selectedMinutes) || durations[2];

  return (
    <div className="bg-studio-900 border border-studio-border rounded-2xl p-5 mb-6 shadow-xl">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
        <div>
          <div className="flex items-center gap-2">
            <Clock className="w-5 h-5 text-amber-400" />
            <h3 className="font-bold text-white text-base">Adaptive Duration Selector</h3>
            <span className="text-xs px-2 py-0.5 rounded-full bg-amber-500/10 text-amber-400 border border-amber-500/20 font-mono">
              Calibrated @ 145 WPM
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Dynamically condenses or expands narrative beats to match the selected speaking duration.
          </p>
        </div>

        {/* Word Count Metric */}
        <div className="flex items-center gap-3 bg-studio-950 px-3.5 py-2 rounded-xl border border-studio-border">
          <div className="flex items-center gap-1.5 text-xs text-slate-400">
            <Target className="w-4 h-4 text-cyan-400" />
            <span>Target:</span>
            <span className="font-mono font-bold text-white">{currentDurationObj.words} words</span>
          </div>
          {actualWords !== undefined && (
            <>
              <span className="text-slate-600">|</span>
              <div className="flex items-center gap-1.5 text-xs text-slate-400">
                <Zap className="w-4 h-4 text-amber-400" />
                <span>Script:</span>
                <span className={`font-mono font-bold ${Math.abs(actualWords - currentDurationObj.words) < 100 ? 'text-emerald-400' : 'text-amber-300'}`}>
                  {actualWords} words
                </span>
              </div>
            </>
          )}
        </div>
      </div>

      {/* Button Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5">
        {durations.map((d) => {
          const isSelected = selectedMinutes === d.min;
          return (
            <button
              key={d.min}
              onClick={() => onSelectDuration(d.min)}
              disabled={isTrimming}
              className={`relative px-4 py-3 rounded-xl border text-left transition-all group ${
                isSelected
                  ? 'bg-amber-500 text-slate-950 border-amber-400 shadow-lg shadow-amber-500/20 scale-[1.02]'
                  : 'bg-studio-850 hover:bg-studio-800 border-studio-border text-slate-200 hover:border-slate-500'
              } ${isTrimming ? 'opacity-50 cursor-wait' : 'cursor-pointer'}`}
            >
              <div className="flex items-baseline justify-between mb-1">
                <span className={`text-base font-extrabold ${isSelected ? 'text-slate-950' : 'text-white'}`}>
                  {d.label}
                </span>
                <span className={`text-[10px] font-mono ${isSelected ? 'text-slate-900 font-bold' : 'text-slate-400'}`}>
                  ~{d.words}w
                </span>
              </div>
              <div className={`text-[11px] truncate font-medium ${isSelected ? 'text-slate-900' : 'text-slate-400 group-hover:text-slate-300'}`}>
                {d.desc}
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}
