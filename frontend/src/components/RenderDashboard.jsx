import React, { useState } from 'react';
import { Film, Volume2, Sparkles, CheckCircle2, AlertCircle, Loader2, ArrowRight, Play, Terminal } from 'lucide-react';
import { triggerRender, pollJob } from '../api/client';
import VoiceSelector from './VoiceSelector';

export default function RenderDashboard({
  project,
  voices,
  selectedDuration,
  workingBeats,
  onRenderComplete,
  setProject
}) {
  const [selectedVoice, setSelectedVoice] = useState(project?.tts_voice || 'en-US-ChristopherNeural');
  const [burnSubtitles, setBurnSubtitles] = useState(project?.burn_subtitles !== undefined ? Boolean(project.burn_subtitles) : true);
  const [duckAudio, setDuckAudio] = useState(project?.duck_movie_audio !== undefined ? Boolean(project.duck_movie_audio) : true);

  const [isRendering, setIsRendering] = useState(false);
  const [progressData, setProgressData] = useState({ progress: 0, stage: '', message: '' });
  const [logs, setLogs] = useState([]);
  const [errorMsg, setErrorMsg] = useState('');

  const appendLog = (msg) => {
    const time = new Date().toLocaleTimeString();
    setLogs((prev) => [...prev, `[${time}] ${msg}`]);
  };

  const handleStartRender = async () => {
    setIsRendering(true);
    setErrorMsg('');
    setLogs([]);
    appendLog(`Initializing render pipeline for ${workingBeats.length} beats (${selectedDuration}m target)...`);

    try {
      const payload = {
        duration_minutes: selectedDuration,
        tts_voice: selectedVoice,
        burn_subtitles: burnSubtitles,
        duck_movie_audio: duckAudio,
      };

      appendLog(`Sending render job to local FFmpeg & Edge-TTS engine...`);
      const renderRes = await triggerRender(project.id, payload);

      appendLog(`Job dispatched (ID: ${renderRes.job_id}). Monitoring progress...`);

      const finalJob = await pollJob(renderRes.job_id, (job) => {
        setProgressData({
          progress: job.progress || 10,
          stage: job.stage || 'PROCESSING',
          message: job.message || 'Processing video assembly...',
        });
        if (job.message) {
          appendLog(job.message);
        }
      });

      appendLog('1080p MP4 final recap export successfully created!');
      setIsRendering(false);

      // Refresh project to obtain final_video_path
      const projRes = await fetch(`/api/projects/${project.id}`);
      const updatedProj = await projRes.json();
      setProject(updatedProj);

      onRenderComplete(updatedProj);
    } catch (err) {
      console.error(err);
      setErrorMsg(err.message || 'Rendering pipeline failed.');
      appendLog(`ERROR: ${err.message}`);
      setIsRendering(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto py-4">
      {/* Settings Card */}
      <div className="bg-studio-900 border border-studio-border rounded-2xl p-6 mb-6 shadow-xl">
        <h3 className="font-extrabold text-white text-base mb-1 flex items-center gap-2">
          <Film className="w-5 h-5 text-amber-400" />
          <span>Assembly & Rendering Configuration</span>
        </h3>
        <p className="text-xs text-slate-400 mb-6">
          Configure neural voiceover model, audio ducking level, and stylized burned subtitles.
        </p>

        <div className="space-y-6 mb-6">
          {/* Voice Selection with Live Preview */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                <Volume2 className="w-4 h-4 text-amber-400" />
                <span>Neural Voiceover Engine & Live Preview</span>
              </label>
              <span className="text-[11px] text-amber-400 font-mono">
                Click "Preview" to listen before rendering final video
              </span>
            </div>
            <VoiceSelector
              voices={voices}
              selectedVoice={selectedVoice}
              onSelectVoice={setSelectedVoice}
              disabled={isRendering}
            />
          </div>

          {/* Options */}
          <div className="pt-3 border-t border-studio-border/60 grid grid-cols-1 sm:grid-cols-2 gap-4">
            <label className="flex items-center gap-3 cursor-pointer p-3 rounded-xl bg-studio-950/60 border border-studio-border/60 hover:border-amber-400/40 transition-all">
              <input
                type="checkbox"
                checked={burnSubtitles}
                onChange={(e) => setBurnSubtitles(e.target.checked)}
                disabled={isRendering}
                className="w-4 h-4 rounded text-amber-500 focus:ring-amber-400 bg-studio-950 border-studio-border"
              />
              <div>
                <span className="text-xs font-semibold text-slate-200 block">
                  Burn Stylized YouTube Subtitles
                </span>
                <span className="text-[11px] text-slate-400">
                  Yellow bold typography with black outline
                </span>
              </div>
            </label>

            <label className="flex items-center gap-3 cursor-pointer p-3 rounded-xl bg-studio-950/60 border border-studio-border/60 hover:border-amber-400/40 transition-all">
              <input
                type="checkbox"
                checked={duckAudio}
                onChange={(e) => setDuckAudio(e.target.checked)}
                disabled={isRendering}
                className="w-4 h-4 rounded text-amber-500 focus:ring-amber-400 bg-studio-950 border-studio-border"
              />
              <div>
                <span className="text-xs font-semibold text-slate-200 block">
                  Duck Original Movie Audio
                </span>
                <span className="text-[11px] text-slate-400">
                  Attenuate background to -28dB ambient bed
                </span>
              </div>
            </label>
          </div>
        </div>

        {/* Start Render Button */}
        <div className="flex justify-end pt-2">
          <button
            onClick={handleStartRender}
            disabled={isRendering}
            className={`px-8 py-3.5 rounded-xl font-extrabold text-sm flex items-center gap-2.5 transition-all shadow-xl ${
              isRendering
                ? 'bg-studio-800 text-slate-500 cursor-wait'
                : 'bg-amber-500 hover:bg-amber-400 text-slate-950 shadow-amber-500/25 hover:shadow-amber-500/40 hover:scale-[1.01] cursor-pointer'
            }`}
          >
            {isRendering ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                <span>Assembling Video Segments...</span>
              </>
            ) : (
              <>
                <Sparkles className="w-5 h-5" />
                <span>Start Voiceover & FFmpeg Assembly</span>
                <ArrowRight className="w-5 h-5" />
              </>
            )}
          </button>
        </div>
      </div>

      {errorMsg && (
        <div className="mb-6 p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-start gap-3 text-rose-300 text-sm">
          <AlertCircle className="w-5 h-5 flex-shrink-0 text-rose-400 mt-0.5" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Progress & Log Console */}
      {(isRendering || logs.length > 0) && (
        <div className="bg-studio-900 border border-studio-border rounded-2xl p-6 shadow-2xl">
          {/* Progress bar */}
          <div className="mb-5">
            <div className="flex items-center justify-between text-xs font-semibold mb-2">
              <div className="flex items-center gap-2 text-amber-400">
                {isRendering && <Loader2 className="w-4 h-4 animate-spin" />}
                <span className="font-mono uppercase">{progressData.stage || 'RENDERING'}</span>
              </div>
              <span className="font-mono text-white text-sm">{Math.round(progressData.progress)}%</span>
            </div>

            <div className="w-full h-3 bg-studio-950 rounded-full overflow-hidden border border-studio-border p-0.5 mb-2">
              <div
                className="h-full bg-gradient-to-r from-amber-500 to-amber-300 rounded-full transition-all duration-300"
                style={{ width: `${progressData.progress}%` }}
              ></div>
            </div>

            <p className="text-xs text-slate-400 font-mono truncate">{progressData.message}</p>
          </div>

          {/* Real-time Console Log Terminal */}
          <div className="bg-studio-950 border border-studio-border rounded-xl p-4 font-mono text-xs text-slate-300 max-h-56 overflow-y-auto space-y-1">
            <div className="flex items-center gap-2 text-slate-500 text-[11px] pb-1 border-b border-studio-border/60 mb-2">
              <Terminal className="w-3.5 h-3.5" />
              <span>CineCut AI Pipeline Execution Stream</span>
            </div>
            {logs.map((log, i) => (
              <div key={i} className="leading-relaxed text-slate-300">
                {log}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
