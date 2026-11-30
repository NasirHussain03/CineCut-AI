import React, { useRef } from 'react';
import { Download, Film, CheckCircle2, RotateCcw, FileText, Share2, Layers } from 'lucide-react';

export default function VideoPreviewModal({ project, workingBeats, onStartNewProject }) {
  const videoRef = useRef(null);

  if (!project) return null;

  const downloadUrl = `/api/projects/${project.id}/download`;

  // Jump player to specific beat start time in seconds
  const handleSeekToBeat = (beat) => {
    if (videoRef.current && beat.start_sec !== undefined) {
      // In assembled recap video, each beat corresponds to consecutive audio chunks
      // We can jump approximately based on cumulative audio durations
      videoRef.current.currentTime = beat.start_sec || 0;
      videoRef.current.play();
    }
  };

  const handleExportTxt = () => {
    const text = workingBeats
      .map((b) => `[${b.start_tc} - ${b.end_tc}] ${b.chapter}\n${b.narration}\n`)
      .join('\n');
    const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${project.title}_Recap_Script.txt`;
    a.click();
  };

  const handleExportJson = () => {
    const jsonStr = JSON.stringify(workingBeats, null, 2);
    const blob = new Blob([jsonStr], { type: 'application/json;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${project.title}_Recap_Beats.json`;
    a.click();
  };

  return (
    <div className="max-w-5xl mx-auto py-4">
      {/* Success banner */}
      <div className="bg-emerald-500/10 border border-emerald-500/30 rounded-2xl p-4 mb-6 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3 text-emerald-400">
          <CheckCircle2 className="w-6 h-6 flex-shrink-0" />
          <div>
            <h4 className="font-extrabold text-sm text-white">Recap Video Render Complete!</h4>
            <p className="text-xs text-emerald-300/80">
              Your 1080p synchronized movie recap is ready for streaming preview and instant download.
            </p>
          </div>
        </div>

        <a
          href={downloadUrl}
          download
          className="px-6 py-2.5 rounded-xl bg-amber-500 hover:bg-amber-400 text-slate-950 font-extrabold text-xs flex items-center gap-2 shadow-lg shadow-amber-500/20 hover:scale-[1.02] transition-all cursor-pointer whitespace-nowrap"
        >
          <Download className="w-4 h-4" />
          <span>Download Final MP4</span>
        </a>
      </div>

      {/* Main Studio Video Player */}
      <div className="bg-studio-900 border border-studio-border rounded-2xl overflow-hidden shadow-2xl mb-6">
        <div className="aspect-video bg-black flex items-center justify-center relative">
          <video
            ref={videoRef}
            src={downloadUrl}
            controls
            autoPlay
            className="w-full h-full object-contain"
          />
        </div>

        {/* Video Metadata Footer */}
        <div className="p-5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-t border-studio-border/60">
          <div>
            <h3 className="font-extrabold text-base text-white">{project.title} — AI Video Recap</h3>
            <div className="flex items-center gap-2.5 text-xs text-slate-400 mt-1 font-mono">
              <span className="text-amber-400 font-semibold">{project.target_duration_minutes} Min Target</span>
              <span>•</span>
              <span>1080p H.264 / AAC</span>
              <span>•</span>
              <span>{project.tts_voice?.replace('Neural', '')}</span>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={handleExportTxt}
              className="px-3.5 py-2 rounded-xl bg-studio-850 hover:bg-studio-800 border border-studio-border text-xs font-semibold text-slate-200 flex items-center gap-1.5 transition-all"
            >
              <FileText className="w-3.5 h-3.5 text-amber-400" />
              <span>Export Script (TXT)</span>
            </button>

            <button
              onClick={handleExportJson}
              className="px-3.5 py-2 rounded-xl bg-studio-850 hover:bg-studio-800 border border-studio-border text-xs font-semibold text-slate-200 flex items-center gap-1.5 transition-all"
            >
              <Layers className="w-3.5 h-3.5 text-cyan-400" />
              <span>Export JSON</span>
            </button>
          </div>
        </div>
      </div>

      {/* Chapter & Beat Jump Cards */}
      <div className="bg-studio-900 border border-studio-border rounded-2xl p-6 mb-6 shadow-xl">
        <h4 className="font-bold text-xs uppercase tracking-wider text-slate-300 mb-4 flex items-center gap-2">
          <Film className="w-4 h-4 text-amber-400" />
          <span>Jump to Chapter & Beat</span>
        </h4>

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
          {workingBeats.map((b) => (
            <button
              key={b.beat_idx}
              onClick={() => handleSeekToBeat(b)}
              className="text-left p-3 rounded-xl bg-studio-950 hover:bg-studio-800 border border-studio-border/60 hover:border-amber-400/60 transition-all group cursor-pointer"
            >
              <div className="flex items-center justify-between text-[10px] font-bold mb-1">
                <span className="text-amber-400 font-mono">#{b.beat_idx}</span>
                <span className="text-slate-500 font-mono">{b.start_tc?.slice(3, 8)}</span>
              </div>
              <div className="text-xs font-semibold text-slate-200 truncate group-hover:text-amber-300">
                {b.chapter}
              </div>
              <p className="text-[11px] text-slate-400 line-clamp-2 mt-1">
                {b.narration}
              </p>
            </button>
          ))}
        </div>
      </div>

      {/* Action to start new project */}
      <div className="flex justify-center pt-2">
        <button
          onClick={onStartNewProject}
          className="px-6 py-3 rounded-xl bg-studio-800 hover:bg-studio-700 border border-studio-border text-xs font-bold text-slate-200 flex items-center gap-2 transition-all cursor-pointer"
        >
          <RotateCcw className="w-4 h-4 text-amber-400" />
          <span>Create Another Movie Recap</span>
        </button>
      </div>
    </div>
  );
}
