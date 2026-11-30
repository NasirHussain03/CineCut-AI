import React from 'react';
import { Layers, Film, Play } from 'lucide-react';

export default function TimelineBar({ beats, selectedBeatIdx, onSelectBeat, totalDurationSec }) {
  if (!beats || beats.length === 0) return null;

  const getActColor = (chapter = '') => {
    const ch = chapter.toLowerCase();
    if (ch.includes('act i') || ch.includes('hook') || ch.includes('prologue')) {
      return 'bg-cyan-500/80 border-cyan-400 text-cyan-200';
    }
    if (ch.includes('act ii') || ch.includes('journey') || ch.includes('obstacle')) {
      return 'bg-blue-500/80 border-blue-400 text-blue-200';
    }
    if (ch.includes('act iii') || ch.includes('midpoint') || ch.includes('stakes')) {
      return 'bg-amber-500/80 border-amber-400 text-amber-200';
    }
    if (ch.includes('act iv') || ch.includes('climax') || ch.includes('crisis') || ch.includes('showdown')) {
      return 'bg-rose-500/80 border-rose-400 text-rose-200';
    }
    return 'bg-emerald-500/80 border-emerald-400 text-emerald-200';
  };

  return (
    <div className="bg-studio-900 border border-studio-border rounded-2xl p-4 mb-6 shadow-xl">
      <div className="flex items-center justify-between mb-3 text-xs text-slate-400">
        <div className="flex items-center gap-2">
          <Layers className="w-4 h-4 text-amber-400" />
          <span className="font-bold text-slate-200 uppercase tracking-wider">Multi-Track NLE Timeline</span>
          <span className="text-[11px] font-mono bg-studio-800 px-2 py-0.5 rounded text-slate-400 border border-studio-border">
            {beats.length} Narrative Beats
          </span>
        </div>
        <div className="flex items-center gap-4 text-[11px] font-mono">
          <span>Track V1: Source Video Cuts</span>
          <span className="text-slate-600">•</span>
          <span>Track A1: Neural Voiceover</span>
        </div>
      </div>

      {/* Visual Timeline Track */}
      <div className="relative w-full h-14 bg-studio-950 rounded-xl p-1.5 flex gap-1.5 overflow-x-auto border border-studio-border/60">
        {beats.map((beat, idx) => {
          const isSelected = selectedBeatIdx === beat.beat_idx;
          const actClass = getActColor(beat.chapter);

          return (
            <button
              key={beat.beat_idx || idx}
              onClick={() => onSelectBeat(beat.beat_idx)}
              className={`flex-1 min-w-[65px] h-full rounded-lg border text-left p-1.5 transition-all relative flex flex-col justify-between overflow-hidden group ${
                isSelected
                  ? 'ring-2 ring-amber-400 ring-offset-2 ring-offset-studio-950 scale-105 z-10'
                  : 'opacity-85 hover:opacity-100 hover:scale-[1.02]'
              } ${actClass}`}
            >
              <div className="flex items-center justify-between text-[10px] font-bold">
                <span className="truncate max-w-[45px]">#{beat.beat_idx}</span>
                <span className="font-mono text-[9px] opacity-75">{beat.start_tc?.slice(3, 8) || '00:00'}</span>
              </div>
              <div className="text-[9px] font-semibold truncate opacity-90">
                {beat.chapter?.replace(/Act [I|V|X]+:\s*/, '') || `Beat ${beat.beat_idx}`}
              </div>
            </button>
          );
        })}
      </div>

      {/* Act Legend */}
      <div className="flex flex-wrap items-center gap-3 mt-3 text-[10px] text-slate-400">
        <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-cyan-400"></span> Act I: Hook</span>
        <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-blue-400"></span> Act II: Setup</span>
        <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-amber-400"></span> Act III: Conflict</span>
        <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-rose-400"></span> Act IV: Climax</span>
        <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-emerald-400"></span> Act V: Resolution</span>
      </div>
    </div>
  );
}
