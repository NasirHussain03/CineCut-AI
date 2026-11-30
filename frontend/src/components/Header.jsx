import React from 'react';
import { Film, Sparkles, CheckCircle2, Cpu, Clapperboard } from 'lucide-react';

export default function Header({ currentStep, setStep, project, onNewProject }) {
  const steps = [
    { num: 1, label: '1. Ingest Media' },
    { num: 2, label: '2. Script & Duration' },
    { num: 3, label: '3. Voiceover & Assembly' },
    { num: 4, label: '4. Preview & Export' },
  ];

  return (
    <header className="border-b border-studio-border bg-studio-900/95 backdrop-blur sticky top-0 z-50 px-6 py-3.5 flex flex-col md:flex-row items-center justify-between gap-4">
      {/* Brand & Tagline */}
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-amber-500 via-amber-600 to-amber-700 flex items-center justify-center text-slate-950 shadow-lg shadow-amber-500/20">
          <Clapperboard className="w-5 h-5 stroke-[2.2]" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="font-extrabold text-lg tracking-tight text-white flex items-center gap-1.5">
              CineCut <span className="text-amber-400 font-mono text-sm px-1.5 py-0.5 rounded bg-amber-400/10 border border-amber-400/20">AI</span>
            </h1>
            <span className="text-xs uppercase tracking-wider font-semibold text-slate-400 px-2 py-0.5 bg-studio-800 rounded-full border border-studio-border">
              NLE Studio
            </span>
          </div>
          <p className="text-xs text-slate-400">Automated Movie Summary & Video Recap Pipeline</p>
        </div>
      </div>

      {/* Workflow Stepper */}
      <div className="flex items-center gap-1 bg-studio-950 p-1 rounded-xl border border-studio-border">
        {steps.map((s) => {
          const isActive = currentStep === s.num;
          const isPassed = currentStep > s.num;
          return (
            <button
              key={s.num}
              onClick={() => isPassed && setStep(s.num)}
              disabled={!isPassed && !isActive}
              className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all flex items-center gap-1.5 ${
                isActive
                  ? 'bg-amber-500 text-slate-950 shadow-md shadow-amber-500/20'
                  : isPassed
                  ? 'text-slate-300 hover:text-white hover:bg-studio-800 cursor-pointer'
                  : 'text-slate-500 cursor-not-allowed opacity-60'
              }`}
            >
              {isPassed ? <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> : null}
              {s.label}
            </button>
          );
        })}
      </div>

      {/* Engine Status Badges */}
      <div className="hidden lg:flex items-center gap-2.5">
        {project && (
          <div className="text-right mr-2">
            <div className="text-xs font-semibold text-slate-200 truncate max-w-[160px]">{project.title}</div>
            <div className="text-[10px] text-amber-400 font-mono uppercase">{project.mode} Mode • {project.target_duration_minutes || 10}m Target</div>
          </div>
        )}
        <div className="flex items-center gap-1.5 px-2.5 py-1 bg-studio-850 rounded-lg border border-studio-border text-[11px] text-slate-300">
          <Cpu className="w-3.5 h-3.5 text-emerald-400" />
          <span>FFmpeg Local</span>
        </div>
        <div className="flex items-center gap-1.5 px-2.5 py-1 bg-studio-850 rounded-lg border border-studio-border text-[11px] text-slate-300">
          <Sparkles className="w-3.5 h-3.5 text-amber-400" />
          <span>Edge-TTS Neural</span>
        </div>
      </div>
    </header>
  );
}
