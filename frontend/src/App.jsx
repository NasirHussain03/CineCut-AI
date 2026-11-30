import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import IngestionWizard from './components/IngestionWizard';
import ScriptEditor from './components/ScriptEditor';
import RenderDashboard from './components/RenderDashboard';
import VideoPreviewModal from './components/VideoPreviewModal';
import { fetchVoices, generateMasterScript, fetchMasterBeats, fetchWorkingBeats } from './api/client';

export default function App() {
  const [currentStep, setCurrentStep] = useState(1);
  const [project, setProject] = useState(null);
  const [voices, setVoices] = useState([]);
  const [masterBeats, setMasterBeats] = useState([]);
  const [workingBeats, setWorkingBeats] = useState([]);
  const [selectedDuration, setSelectedDuration] = useState(10);
  const [isLoadingScript, setIsLoadingScript] = useState(false);

  // Load available neural voices on start
  useEffect(() => {
    fetchVoices()
      .then((data) => setVoices(data))
      .catch((err) => console.error('Failed to load voices:', err));
  }, []);

  // When ingestion is completed in Step 1, generate the Master Recap Script and transition to Step 2
  const handleAnalysisComplete = async (createdProject) => {
    setProject(createdProject);
    setSelectedDuration(createdProject.target_duration_minutes || 10);
    setIsLoadingScript(true);
    setCurrentStep(2);

    try {
      // Trigger Stage 1 Master Script Generation & Stage 2 Initial Trimming
      const res = await generateMasterScript(createdProject.id);
      if (res.master_beats) {
        setMasterBeats(res.master_beats);
      }
      // Fetch initial working beats
      const wb = await fetchWorkingBeats(createdProject.id);
      setWorkingBeats(wb);
    } catch (err) {
      console.error('Failed to generate master script:', err);
    } finally {
      setIsLoadingScript(false);
    }
  };

  // Step 2 -> Step 3
  const handleProceedToRender = () => {
    setCurrentStep(3);
  };

  // Step 3 -> Step 4
  const handleRenderComplete = (updatedProject) => {
    setProject(updatedProject);
    setCurrentStep(4);
  };

  // Reset to Step 1
  const handleNewProject = () => {
    setProject(null);
    setMasterBeats([]);
    setWorkingBeats([]);
    setCurrentStep(1);
  };

  return (
    <div className="min-h-screen bg-[#0b0d14] text-slate-100 flex flex-col font-sans">
      <Header
        currentStep={currentStep}
        setStep={setCurrentStep}
        project={project}
        onNewProject={handleNewProject}
      />

      <main className="flex-1 px-4 sm:px-6 lg:px-8 py-6 max-w-7xl mx-auto w-full">
        {currentStep === 1 && (
          <IngestionWizard
            project={project}
            voices={voices}
            onAnalysisComplete={handleAnalysisComplete}
            setProject={setProject}
          />
        )}

        {currentStep === 2 && (
          <>
            {isLoadingScript ? (
              <div className="flex flex-col items-center justify-center py-24 space-y-4">
                <div className="w-12 h-12 rounded-full border-4 border-amber-500 border-t-transparent animate-spin"></div>
                <div className="text-center">
                  <h3 className="font-extrabold text-lg text-white">Generating 20-30m Master Recap Script...</h3>
                  <p className="text-xs text-slate-400 mt-1 font-mono">
                    Synthesizing scene index, dialogue timeline, and 5-act narrative arc with Gemini...
                  </p>
                </div>
              </div>
            ) : (
              <ScriptEditor
                project={project}
                masterBeats={masterBeats}
                workingBeats={workingBeats}
                setWorkingBeats={setWorkingBeats}
                selectedDuration={selectedDuration}
                setSelectedDuration={setSelectedDuration}
                onProceedToRender={handleProceedToRender}
              />
            )}
          </>
        )}

        {currentStep === 3 && (
          <RenderDashboard
            project={project}
            voices={voices}
            selectedDuration={selectedDuration}
            workingBeats={workingBeats}
            onRenderComplete={handleRenderComplete}
            setProject={setProject}
          />
        )}

        {currentStep === 4 && (
          <VideoPreviewModal
            project={project}
            workingBeats={workingBeats}
            onStartNewProject={handleNewProject}
          />
        )}
      </main>

      <footer className="border-t border-studio-border/60 py-4 px-6 text-center text-xs text-slate-500 bg-studio-950">
        <p>
          CineCut AI — Zero-recurring-cost automated NLE video recap workstation • Powered by FastAPI, FFmpeg, PySceneDetect & Edge-TTS.
        </p>
      </footer>
    </div>
  );
}
