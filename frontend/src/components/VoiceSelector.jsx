import React, { useState, useRef, useEffect } from 'react';
import { Volume2, Play, Square, Loader2, Sparkles, Check, Globe } from 'lucide-react';

export default function VoiceSelector({ voices = [], selectedVoice, onSelectVoice, disabled = false }) {
  const [activeCategory, setActiveCategory] = useState('All');
  const [playingVoiceId, setPlayingVoiceId] = useState(null);
  const [loadingVoiceId, setLoadingVoiceId] = useState(null);
  const audioRef = useRef(null);

  const categories = [
    'All',
    'Deep English Narrators',
    'Hindi Movie Explainers',
    'Cinematic Female Narrators'
  ];

  // Stop audio on unmount
  useEffect(() => {
    return () => {
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current = null;
      }
    };
  }, []);

  const handleTogglePreview = (e, voiceId) => {
    e.stopPropagation();
    e.preventDefault();

    if (playingVoiceId === voiceId) {
      if (audioRef.current) {
        audioRef.current.pause();
      }
      setPlayingVoiceId(null);
      setLoadingVoiceId(null);
      return;
    }

    if (audioRef.current) {
      audioRef.current.pause();
    }

    setLoadingVoiceId(voiceId);
    setPlayingVoiceId(null);

    const audio = new Audio(`/api/voices/${voiceId}/preview`);
    audioRef.current = audio;

    audio.oncanplay = () => {
      setLoadingVoiceId(null);
      setPlayingVoiceId(voiceId);
    };

    audio.onplay = () => {
      setLoadingVoiceId(null);
      setPlayingVoiceId(voiceId);
    };

    audio.onended = () => {
      setPlayingVoiceId(null);
      setLoadingVoiceId(null);
    };

    audio.onerror = (err) => {
      console.error('Audio preview playback error:', err);
      setLoadingVoiceId(null);
      setPlayingVoiceId(null);
    };

    audio.play().catch((err) => {
      console.warn('Audio play request interrupted:', err);
      setLoadingVoiceId(null);
      setPlayingVoiceId(null);
    });
  };

  const filteredVoices = activeCategory === 'All'
    ? voices
    : voices.filter((v) => v.category === activeCategory);

  const currentVoiceObj = voices.find((v) => v.id === selectedVoice) || voices[0];

  return (
    <div className="space-y-3.5">
      {/* Category Pills */}
      <div className="flex flex-wrap gap-1.5 p-1 bg-studio-950 rounded-xl border border-studio-border/60">
        {categories.map((cat) => {
          const isCatActive = activeCategory === cat;
          return (
            <button
              type="button"
              key={cat}
              onClick={() => setActiveCategory(cat)}
              disabled={disabled}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                isCatActive
                  ? 'bg-amber-500 text-slate-950 shadow-sm shadow-amber-500/20'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-studio-850'
              }`}
            >
              {cat === 'All' ? '🌟 All Voices' : cat}
            </button>
          );
        })}
      </div>

      {/* Voice Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5 max-h-[320px] overflow-y-auto pr-1">
        {filteredVoices.map((v) => {
          const isSelected = selectedVoice === v.id;
          const isPlaying = playingVoiceId === v.id;
          const isLoading = loadingVoiceId === v.id;

          const isHindi = v.language && (v.language.includes('Hindi') || v.language.includes('हिंदी') || v.language.includes('Urdu') || v.language.includes('Indian'));

          return (
            <div
              key={v.id}
              onClick={() => !disabled && onSelectVoice(v.id)}
              className={`p-3 rounded-xl border text-left transition-all relative flex flex-col justify-between cursor-pointer group ${
                isSelected
                  ? 'bg-studio-850 border-amber-400 shadow-md shadow-amber-500/10 ring-1 ring-amber-400'
                  : 'bg-studio-950/70 border-studio-border/70 hover:border-slate-500 hover:bg-studio-900'
              } ${disabled ? 'opacity-60 cursor-not-allowed' : ''}`}
            >
              {/* Header: Name & Badges */}
              <div>
                <div className="flex items-center justify-between gap-2 mb-1.5">
                  <div className="flex items-center gap-1.5 truncate">
                    <span className={`text-xs font-bold truncate ${isSelected ? 'text-amber-300' : 'text-slate-100'}`}>
                      {v.name}
                    </span>
                  </div>

                  <div className="flex items-center gap-1 flex-shrink-0">
                    {isHindi && (
                      <span className="text-[9px] font-bold px-1.5 py-0.5 rounded bg-orange-500/10 text-orange-400 border border-orange-500/20">
                        हिंदी
                      </span>
                    )}
                    <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-studio-800 text-slate-400 border border-studio-border">
                      {v.gender}
                    </span>
                  </div>
                </div>

                <p className="text-[11px] text-slate-400 line-clamp-1 leading-snug mb-2 font-normal">
                  {v.description || 'Natural neural storytelling voice.'}
                </p>
              </div>

              {/* Footer: Preview Trigger & Language Pill */}
              <div className="flex items-center justify-between pt-1 border-t border-studio-border/40">
                <span className="text-[10px] text-slate-500 font-mono">
                  {v.language || 'English'}
                </span>

                <button
                  type="button"
                  onClick={(e) => handleTogglePreview(e, v.id)}
                  disabled={disabled}
                  className={`px-2.5 py-1 rounded-lg text-[11px] font-bold flex items-center gap-1.5 transition-all ${
                    isPlaying
                      ? 'bg-rose-500 text-white shadow-sm shadow-rose-500/20 animate-pulse'
                      : isLoading
                      ? 'bg-studio-800 text-amber-400'
                      : 'bg-studio-800 hover:bg-amber-500 hover:text-slate-950 text-slate-300'
                  }`}
                >
                  {isLoading ? (
                    <>
                      <Loader2 className="w-3 h-3 animate-spin" />
                      <span>Loading...</span>
                    </>
                  ) : isPlaying ? (
                    <>
                      <Square className="w-3 h-3 fill-current" />
                      <span>Stop</span>
                    </>
                  ) : (
                    <>
                      <Volume2 className="w-3 h-3" />
                      <span>Preview</span>
                    </>
                  )}
                </button>
              </div>
            </div>
          );
        })}
      </div>

      {/* Selected Voice Status Bar */}
      {currentVoiceObj && (
        <div className="flex items-center justify-between p-2.5 rounded-xl bg-studio-950 border border-studio-border text-xs">
          <div className="flex items-center gap-2 text-slate-300">
            <Check className="w-4 h-4 text-emerald-400 flex-shrink-0" />
            <span>Selected Voice:</span>
            <span className="font-bold text-amber-400">{currentVoiceObj.name}</span>
          </div>

          <span className="text-[11px] text-slate-500 font-mono hidden sm:inline">
            {currentVoiceObj.category}
          </span>
        </div>
      )}
    </div>
  );
}
