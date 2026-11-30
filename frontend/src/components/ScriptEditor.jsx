import React, { useState } from 'react';
import { Sparkles, Edit3, Save, Plus, Trash2, ArrowRight, Video, Volume2, Check, RefreshCw } from 'lucide-react';
import DurationSelector from './DurationSelector';
import TimelineBar from './TimelineBar';
import { updateWorkingBeats, trimScript } from '../api/client';

export default function ScriptEditor({
  project,
  masterBeats,
  workingBeats,
  setWorkingBeats,
  selectedDuration,
  setSelectedDuration,
  onProceedToRender,
}) {
  const [activeTab, setActiveTab] = useState('working'); // 'working' | 'master'
  const [selectedBeatIdx, setSelectedBeatIdx] = useState(1);
  const [isTrimming, setIsTrimming] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  // Compute total word count
  const actualWords = workingBeats.reduce((acc, b) => acc + (b.narration ? b.narration.trim().split(/\s+/).length : 0), 0);

  // Handle Duration Change & Auto-Trimming
  const handleSelectDuration = async (minutes) => {
    setSelectedDuration(minutes);
    setIsTrimming(true);
    try {
      const res = await trimScript(project.id, minutes);
      if (res.beats) {
        setWorkingBeats(res.beats);
      }
    } catch (err) {
      console.error('Error trimming script:', err);
    } finally {
      setIsTrimming(false);
    }
  };

  // Handle Beat Narration Update
  const handleNarrationChange = (idx, newText) => {
    const updated = [...workingBeats];
    updated[idx].narration = newText;
    setWorkingBeats(updated);
  };

  // Handle Timestamp Update
  const handleTimestampChange = (idx, field, val) => {
    const updated = [...workingBeats];
    updated[idx][field] = val;
    setWorkingBeats(updated);
  };

  // Add New Beat
  const handleAddBeat = (afterIdx) => {
    const prev = workingBeats[afterIdx] || { end_tc: '00:05:00', end_sec: 300 };
    const newBeat = {
      project_id: project.id,
      duration_minutes: selectedDuration,
      beat_idx: workingBeats.length + 1,
      chapter: 'Act III: Key Narrative Turn',
      narration: 'As tension escalates, another shocking layer of the mystery comes to the surface...',
      start_tc: prev.end_tc || '00:05:00',
      end_tc: '00:05:30',
      start_sec: prev.end_sec || 300,
      end_sec: (prev.end_sec || 300) + 30,
      audio_path: '',
      audio_duration: 0,
      video_clip_path: '',
    };
    const updated = [...workingBeats.slice(0, afterIdx + 1), newBeat, ...workingBeats.slice(afterIdx + 1)];
    // Re-index
    updated.forEach((b, i) => (b.beat_idx = i + 1));
    setWorkingBeats(updated);
  };

  // Delete Beat
  const handleDeleteBeat = (idx) => {
    if (workingBeats.length <= 1) return;
    const updated = workingBeats.filter((_, i) => i !== idx);
    updated.forEach((b, i) => (b.beat_idx = i + 1));
    setWorkingBeats(updated);
  };

  // Save Tweaks
  const handleSaveTweaks = async () => {
    setIsSaving(true);
    try {
      await updateWorkingBeats(project.id, workingBeats);
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 2500);
    } catch (err) {
      console.error('Error saving working beats:', err);
    } finally {
      setIsSaving(false);
    }
  };

  const displayBeats = activeTab === 'working' ? workingBeats : masterBeats;

  return (
    <div className="max-w-6xl mx-auto py-2">
      {/* Dynamic Duration Selector */}
      <DurationSelector
        selectedMinutes={selectedDuration}
        onSelectDuration={handleSelectDuration}
        isTrimming={isTrimming}
        actualWords={actualWords}
      />

      {/* Visual NLE Timeline Bar */}
      <TimelineBar
        beats={displayBeats}
        selectedBeatIdx={selectedBeatIdx}
        onSelectBeat={setSelectedBeatIdx}
        totalDurationSec={project?.duration_seconds || 600}
      />

      {/* Script View Switcher & Action Bar */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 mb-6">
        <div className="flex bg-studio-900 border border-studio-border p-1 rounded-xl">
          <button
            onClick={() => setActiveTab('working')}
            className={`px-4 py-2 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 ${
              activeTab === 'working'
                ? 'bg-amber-500 text-slate-950 shadow-md shadow-amber-500/20'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            <Edit3 className="w-3.5 h-3.5" />
            <span>Active Working Script ({selectedDuration}m)</span>
            <span className="text-[10px] px-1.5 py-0.2 rounded bg-black/20 font-mono">
              {workingBeats.length} beats
            </span>
          </button>

          <button
            onClick={() => setActiveTab('master')}
            className={`px-4 py-2 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 ${
              activeTab === 'master'
                ? 'bg-amber-500 text-slate-950 shadow-md shadow-amber-500/20'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>Master Recap Analysis (~30m)</span>
            <span className="text-[10px] px-1.5 py-0.2 rounded bg-black/20 font-mono">
              {masterBeats.length} beats
            </span>
          </button>
        </div>

        {/* Buttons */}
        <div className="flex items-center gap-3">
          {activeTab === 'working' && (
            <button
              onClick={handleSaveTweaks}
              disabled={isSaving}
              className="px-4 py-2.5 rounded-xl bg-studio-850 hover:bg-studio-800 border border-studio-border text-xs font-bold text-slate-200 flex items-center gap-2 transition-all cursor-pointer"
            >
              {saveSuccess ? (
                <>
                  <Check className="w-4 h-4 text-emerald-400" />
                  <span className="text-emerald-400">Tweaks Saved</span>
                </>
              ) : (
                <>
                  <Save className="w-4 h-4 text-amber-400" />
                  <span>{isSaving ? 'Saving...' : 'Save Script Tweaks'}</span>
                </>
              )}
            </button>
          )}

          <button
            onClick={onProceedToRender}
            className="px-6 py-2.5 rounded-xl bg-amber-500 hover:bg-amber-400 text-slate-950 text-xs font-extrabold flex items-center gap-2 shadow-lg shadow-amber-500/20 hover:scale-[1.01] transition-all cursor-pointer"
          >
            <span>Proceed to Assembly & Render</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Narrative Beat Cards */}
      <div className="space-y-4">
        {displayBeats.map((beat, idx) => {
          const isSelected = selectedBeatIdx === beat.beat_idx;
          const wordCount = beat.narration ? beat.narration.trim().split(/\s+/).length : 0;
          const isEditable = activeTab === 'working';

          return (
            <div
              key={beat.beat_idx || idx}
              onClick={() => setSelectedBeatIdx(beat.beat_idx)}
              className={`bg-studio-900 border rounded-2xl p-5 transition-all relative ${
                isSelected
                  ? 'border-amber-400/80 shadow-xl shadow-amber-500/10'
                  : 'border-studio-border hover:border-slate-600'
              }`}
            >
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-3">
                <div className="flex items-center gap-2.5">
                  <span className="w-7 h-7 rounded-lg bg-amber-500/10 border border-amber-500/20 text-amber-400 font-mono font-bold text-xs flex items-center justify-center">
                    #{beat.beat_idx}
                  </span>
                  <span className="text-sm font-bold text-white">{beat.chapter}</span>
                  {beat.importance_score && (
                    <span className="text-[10px] px-2 py-0.5 rounded-full bg-studio-800 text-amber-300 font-mono border border-studio-border">
                      Score: {beat.importance_score}/10
                    </span>
                  )}
                </div>

                {/* Timestamps */}
                <div className="flex items-center gap-2 text-xs font-mono text-slate-400">
                  <span className="text-slate-500">Clip Bounds:</span>
                  {isEditable ? (
                    <div className="flex items-center gap-1.5">
                      <input
                        type="text"
                        value={beat.start_tc || ''}
                        onChange={(e) => handleTimestampChange(idx, 'start_tc', e.target.value)}
                        className="w-20 bg-studio-950 border border-studio-border rounded px-1.5 py-0.5 text-center text-amber-300 focus:outline-none focus:border-amber-400"
                      />
                      <span>→</span>
                      <input
                        type="text"
                        value={beat.end_tc || ''}
                        onChange={(e) => handleTimestampChange(idx, 'end_tc', e.target.value)}
                        className="w-20 bg-studio-950 border border-studio-border rounded px-1.5 py-0.5 text-center text-amber-300 focus:outline-none focus:border-amber-400"
                      />
                    </div>
                  ) : (
                    <span className="text-amber-300 bg-studio-950 px-2 py-0.5 rounded border border-studio-border">
                      {beat.start_tc} → {beat.end_tc}
                    </span>
                  )}

                  {isEditable && (
                    <div className="flex items-center gap-1 ml-2">
                      <button
                        onClick={() => handleAddBeat(idx)}
                        title="Add Beat After"
                        className="p-1 rounded bg-studio-800 hover:bg-studio-700 text-slate-300"
                      >
                        <Plus className="w-3.5 h-3.5" />
                      </button>
                      <button
                        onClick={() => handleDeleteBeat(idx)}
                        title="Delete Beat"
                        className="p-1 rounded bg-studio-800 hover:bg-rose-900/60 text-rose-400"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  )}
                </div>
              </div>

              {/* Narration Textarea */}
              {isEditable ? (
                <textarea
                  rows={3}
                  value={beat.narration || ''}
                  onChange={(e) => handleNarrationChange(idx, e.target.value)}
                  className="w-full bg-studio-950 border border-studio-border rounded-xl p-3.5 text-slate-100 text-sm focus:outline-none focus:border-amber-400 focus:ring-1 focus:ring-amber-400 leading-relaxed font-sans"
                />
              ) : (
                <p className="bg-studio-950/60 border border-studio-border/50 rounded-xl p-3.5 text-slate-300 text-sm leading-relaxed font-sans">
                  {beat.narration}
                </p>
              )}

              {/* Footer info */}
              <div className="flex items-center justify-between text-[11px] text-slate-500 mt-2">
                <span>{beat.visual_hint || 'Visual synchronization active'}</span>
                <span className="font-mono text-slate-400">{wordCount} words (~{(wordCount / 2.41).toFixed(1)}s voiceover)</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
