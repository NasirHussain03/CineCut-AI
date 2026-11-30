import React, { useState } from 'react';
import { Video, FileText, Upload, Sparkles, Volume2, ArrowRight, Check, AlertCircle, Loader2 } from 'lucide-react';
import { uploadMedia, triggerAnalysis, pollJob } from '../api/client';
import VoiceSelector from './VoiceSelector';

export default function IngestionWizard({
  project,
  voices,
  onAnalysisComplete,
  setProject
}) {
  const [mode, setMode] = useState(project?.mode || 'video');
  const [movieTitle, setMovieTitle] = useState(project?.title || '');
  const [plotText, setPlotText] = useState(project?.text_plot || '');
  const [selectedVoice, setSelectedVoice] = useState(project?.tts_voice || 'en-US-ChristopherNeural');
  const [targetDuration, setTargetDuration] = useState(project?.target_duration_minutes || 10);
  const [burnSubtitles, setBurnSubtitles] = useState(true);
  const [duckAudio, setDuckAudio] = useState(true);

  const [videoFile, setVideoFile] = useState(null);
  const [srtFile, setSrtFile] = useState(null);

  const [isProcessing, setIsProcessing] = useState(false);
  const [progressData, setProgressData] = useState({ progress: 0, stage: '', message: '' });
  const [errorMsg, setErrorMsg] = useState('');

  const handleStartIngestion = async (e) => {
    e.preventDefault();
    if (!movieTitle.trim()) {
      setErrorMsg('Please enter a movie or recap title.');
      return;
    }
    if (mode === 'video' && !videoFile && !project?.source_video_path) {
      setErrorMsg('Please select a video file or switch to Text / Title mode.');
      return;
    }

    setErrorMsg('');
    setIsProcessing(true);
    setProgressData({ progress: 5, stage: 'STARTING', message: 'Creating project and staging media...' });

    try {
      // 1. If project doesn't exist yet, create it
      let activeProject = project;
      if (!activeProject) {
        const createRes = await fetch('/api/projects', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            title: movieTitle,
            mode: mode,
            text_plot: plotText,
            target_duration_minutes: targetDuration,
            tts_voice: selectedVoice,
            burn_subtitles: burnSubtitles,
            duck_movie_audio: duckAudio,
          }),
        });
        if (!createRes.ok) throw new Error('Failed to create project record');
        activeProject = await createRes.json();
        setProject(activeProject);
      }

      // 2. Upload media if video or srt selected
      if (videoFile || srtFile) {
        setProgressData({ progress: 15, stage: 'UPLOADING', message: 'Uploading source footage to local workspace...' });
        const uploadRes = await uploadMedia(activeProject.id, videoFile, srtFile);
        if (uploadRes.duration_seconds) {
          activeProject.duration_seconds = uploadRes.duration_seconds;
        }
      }

      // 3. Trigger background analysis pipeline
      setProgressData({ progress: 25, stage: 'INDEXING', message: 'Triggering scene detection and multi-modal STT index...' });
      const jobRes = await triggerAnalysis(activeProject.id);

      // 4. Poll background job until complete
      await pollJob(jobRes.job_id, (job) => {
        setProgressData({
          progress: job.progress || 30,
          stage: job.stage || 'PROCESSING',
          message: job.message || 'Processing video analysis...',
        });
      });

      setProgressData({ progress: 100, stage: 'COMPLETED', message: 'Ingestion and indexing complete!' });
      setIsProcessing(false);
      onAnalysisComplete(activeProject);
    } catch (err) {
      console.error(err);
      setErrorMsg(err.message || 'An error occurred during ingestion.');
      setIsProcessing(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto py-4">
      {/* Mode Switcher Tabs */}
      <div className="flex bg-studio-900 border border-studio-border p-1.5 rounded-2xl mb-8">
        <button
          type="button"
          onClick={() => setMode('video')}
          disabled={isProcessing}
          className={`flex-1 py-3 px-4 rounded-xl font-bold text-sm flex items-center justify-center gap-2 transition-all ${
            mode === 'video'
              ? 'bg-amber-500 text-slate-950 shadow-lg shadow-amber-500/20'
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <Video className="w-4 h-4" />
          <span>Mode A: Full Movie Video Upload</span>
          <span className="text-[10px] uppercase font-mono px-2 py-0.5 rounded bg-black/20">MP4 / MKV / MOV</span>
        </button>

        <button
          type="button"
          onClick={() => setMode('text')}
          disabled={isProcessing}
          className={`flex-1 py-3 px-4 rounded-xl font-bold text-sm flex items-center justify-center gap-2 transition-all ${
            mode === 'text'
              ? 'bg-amber-500 text-slate-950 shadow-lg shadow-amber-500/20'
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <FileText className="w-4 h-4" />
          <span>Mode B: Movie Title / Plot Script</span>
          <span className="text-[10px] uppercase font-mono px-2 py-0.5 rounded bg-black/20">Motion Cards</span>
        </button>
      </div>

      {errorMsg && (
        <div className="mb-6 p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-start gap-3 text-rose-300 text-sm">
          <AlertCircle className="w-5 h-5 flex-shrink-0 text-rose-400 mt-0.5" />
          <span>{errorMsg}</span>
        </div>
      )}

      <form onSubmit={handleStartIngestion} className="space-y-6">
        {/* Movie Title */}
        <div className="bg-studio-900 border border-studio-border rounded-2xl p-6">
          <label className="block text-xs font-bold uppercase tracking-wider text-slate-300 mb-2">
            Movie or Series Title
          </label>
          <input
            type="text"
            value={movieTitle}
            onChange={(e) => setMovieTitle(e.target.value)}
            placeholder="e.g., Inception (2010), Oppenheimer, The Dark Knight..."
            disabled={isProcessing}
            className="w-full bg-studio-950 border border-studio-border rounded-xl px-4 py-3 text-white placeholder-slate-500 focus:outline-none focus:border-amber-400 focus:ring-1 focus:ring-amber-400 text-sm font-medium transition-all"
          />
        </div>

        {/* Mode A: Video Footage & Subtitles Dropzones */}
        {mode === 'video' ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {/* Source Video File */}
            <div className="bg-studio-900 border border-studio-border rounded-2xl p-6 flex flex-col justify-between">
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-300 mb-1">
                  1. Source Footage (.mp4, .mkv, .mov)
                </label>
                <p className="text-xs text-slate-400 mb-4">
                  PySceneDetect will index scene cuts and extract audio for transcription.
                </p>
              </div>

              <div className="border-2 border-dashed border-studio-border hover:border-amber-400/60 rounded-xl p-6 text-center transition-all bg-studio-950/60 group">
                <input
                  type="file"
                  id="video-upload"
                  accept="video/*,.mkv,.mp4,.mov,.avi"
                  onChange={(e) => setVideoFile(e.target.files[0])}
                  disabled={isProcessing}
                  className="hidden"
                />
                <label htmlFor="video-upload" className="cursor-pointer block">
                  <Upload className="w-8 h-8 text-amber-400 mx-auto mb-2 group-hover:scale-110 transition-transform" />
                  <span className="text-xs font-semibold text-slate-200 block mb-1">
                    {videoFile ? videoFile.name : 'Choose movie video file'}
                  </span>
                  <span className="text-[11px] text-slate-400">
                    {videoFile ? `${(videoFile.size / (1024 * 1024)).toFixed(1)} MB` : 'Drag and drop or browse local storage'}
                  </span>
                </label>
              </div>
            </div>

            {/* Optional SRT Subtitle File */}
            <div className="bg-studio-900 border border-studio-border rounded-2xl p-6 flex flex-col justify-between">
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-300 mb-1">
                  2. Dialogue Subtitles (.srt) <span className="text-slate-400 font-normal">(Optional)</span>
                </label>
                <p className="text-xs text-slate-400 mb-4">
                  If omitted, faster-whisper will automatically generate timestamped speech transcripts.
                </p>
              </div>

              <div className="border-2 border-dashed border-studio-border hover:border-cyan-400/60 rounded-xl p-6 text-center transition-all bg-studio-950/60 group">
                <input
                  type="file"
                  id="srt-upload"
                  accept=".srt"
                  onChange={(e) => setSrtFile(e.target.files[0])}
                  disabled={isProcessing}
                  className="hidden"
                />
                <label htmlFor="srt-upload" className="cursor-pointer block">
                  <FileText className="w-8 h-8 text-cyan-400 mx-auto mb-2 group-hover:scale-110 transition-transform" />
                  <span className="text-xs font-semibold text-slate-200 block mb-1">
                    {srtFile ? srtFile.name : 'Upload .srt subtitle transcript'}
                  </span>
                  <span className="text-[11px] text-slate-400">
                    {srtFile ? `${(srtFile.size / 1024).toFixed(1)} KB` : 'Faster whisper will run if not provided'}
                  </span>
                </label>
              </div>
            </div>
          </div>
        ) : (
          /* Mode B: Synopsis / Script Editor */
          <div className="bg-studio-900 border border-studio-border rounded-2xl p-6">
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-300 mb-1">
              Plot Synopsis or Screenplay Summary
            </label>
            <p className="text-xs text-slate-400 mb-3">
              CineCut AI will generate high-production animated motion title cards, chapter cards, and neural voiceover.
            </p>
            <textarea
              rows={6}
              value={plotText}
              onChange={(e) => setPlotText(e.target.value)}
              placeholder="Paste movie plot, character backstory, synopsis, or custom recap script here..."
              disabled={isProcessing}
              className="w-full bg-studio-950 border border-studio-border rounded-xl p-4 text-white placeholder-slate-500 focus:outline-none focus:border-amber-400 focus:ring-1 focus:ring-amber-400 text-sm font-normal leading-relaxed"
            />
          </div>
        )}

        {/* Voiceover & Audio Configuration */}
        <div className="bg-studio-900 border border-studio-border rounded-2xl p-6 space-y-6">
          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                <Volume2 className="w-4 h-4 text-amber-400" />
                <span>Neural Voiceover Engine & Live Preview</span>
              </label>
              <span className="text-[11px] text-amber-400 font-mono">
                Click "Preview" to audition any voice before rendering
              </span>
            </div>
            <VoiceSelector
              voices={voices}
              selectedVoice={selectedVoice}
              onSelectVoice={setSelectedVoice}
              disabled={isProcessing}
            />
          </div>

          {/* Audio Ducking & Subtitles Toggles */}
          <div className="pt-3 border-t border-studio-border/60 grid grid-cols-1 sm:grid-cols-2 gap-4">
            <label className="flex items-center gap-3 cursor-pointer p-3 rounded-xl bg-studio-950/60 border border-studio-border/60 hover:border-amber-400/40 transition-all">
              <input
                type="checkbox"
                checked={burnSubtitles}
                onChange={(e) => setBurnSubtitles(e.target.checked)}
                disabled={isProcessing}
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
                disabled={isProcessing}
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

        {/* Real-time Progress Bar */}
        {isProcessing && (
          <div className="bg-studio-900 border border-studio-border rounded-2xl p-6 shadow-2xl animate-pulse">
            <div className="flex items-center justify-between text-xs font-semibold mb-2">
              <div className="flex items-center gap-2 text-amber-400">
                <Loader2 className="w-4 h-4 animate-spin" />
                <span className="font-mono uppercase">{progressData.stage || 'PROCESSING'}</span>
              </div>
              <span className="font-mono text-white text-sm">{Math.round(progressData.progress)}%</span>
            </div>

            <div className="w-full h-3 bg-studio-950 rounded-full overflow-hidden border border-studio-border p-0.5 mb-3">
              <div
                className="h-full bg-gradient-to-r from-amber-500 to-amber-300 rounded-full transition-all duration-300"
                style={{ width: `${progressData.progress}%` }}
              ></div>
            </div>

            <p className="text-xs text-slate-400 font-mono truncate">{progressData.message}</p>
          </div>
        )}

        {/* Submit Action Button */}
        <div className="flex justify-end pt-2">
          <button
            type="submit"
            disabled={isProcessing}
            className={`px-8 py-4 rounded-xl font-extrabold text-sm flex items-center gap-2.5 transition-all shadow-xl ${
              isProcessing
                ? 'bg-studio-800 text-slate-500 cursor-wait'
                : 'bg-amber-500 hover:bg-amber-400 text-slate-950 shadow-amber-500/25 hover:shadow-amber-500/40 hover:scale-[1.01] cursor-pointer'
            }`}
          >
            {isProcessing ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                <span>Indexing & Analyzing Footage...</span>
              </>
            ) : (
              <>
                <Sparkles className="w-5 h-5" />
                <span>Ingest & Index Footage</span>
                <ArrowRight className="w-5 h-5" />
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
