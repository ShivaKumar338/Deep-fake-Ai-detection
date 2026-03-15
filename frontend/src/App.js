import React, { useState, useEffect } from "react";
import UploadPanel from "./components/UploadPanel";
import AgentTimeline from "./components/AgentTimeline";
import ConfidenceGauge from "./components/ConfidenceGauge";
import ArtifactList from "./components/ArtifactList";
import ReportView from "./components/ReportView";
import HistoryPanel from "./components/HistoryPanel";
import { analyzeMedia, fetchReport } from "./api";

export default function App() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [report, setReport] = useState(null);
  const [currentStep, setCurrentStep] = useState(0);
  const [showHistory, setShowHistory] = useState(false);

  const handleFileUpload = async (file) => {
    try {
      setError("");
      setReport(null);
      setLoading(true);
      setCurrentStep(0);

      // Detect media type from file
      const mediaType = detectMediaType(file.name);

      // Simulate step progression
      const steps = getStepsForMediaType(mediaType);
      simulateSteps(steps);

      // Perform analysis
      const result = await analyzeMedia({
        mediaType,
        file,
      });

      if (result.report) {
        setReport(result.report);
        setCurrentStep(steps.length);
      } else {
        // If report is not in response, fetch it
        const fetchedReport = await fetchReport(result.analysis_id);
        setReport(fetchedReport);
        setCurrentStep(steps.length);
      }
    } catch (e) {
      setError(e.message || "Analysis failed");
    } finally {
      setLoading(false);
    }
  };

  const handleTextSubmit = async (text) => {
    try {
      setError("");
      setReport(null);
      setLoading(true);
      setCurrentStep(0);

      const steps = getStepsForMediaType("text");
      simulateSteps(steps);

      const result = await analyzeMedia({
        mediaType: "text",
        text,
      });

      if (result.report) {
        setReport(result.report);
        setCurrentStep(steps.length);
      } else {
        const fetchedReport = await fetchReport(result.analysis_id);
        setReport(fetchedReport);
        setCurrentStep(steps.length);
      }
    } catch (e) {
      setError(e.message || "Analysis failed");
    } finally {
      setLoading(false);
    }
  };

  const handleSelectHistory = async (analysisId) => {
    try {
      setLoading(true);
      const fetchedReport = await fetchReport(analysisId);
      setReport(fetchedReport);
      setShowHistory(false);
    } catch (e) {
      setError(e.message || "Failed to load report");
    } finally {
      setLoading(false);
    }
  };

  const simulateSteps = (steps) => {
    steps.forEach((_, index) => {
      setTimeout(() => {
        setCurrentStep(index + 1);
      }, (index + 1) * 500);
    });
  };

  const detectMediaType = (filename) => {
    const ext = filename.toLowerCase().split(".").pop();
    const imageExts = ["jpg", "jpeg", "png", "gif", "bmp", "webp"];
    const videoExts = ["mp4", "avi", "mov", "mkv", "webm"];
    const audioExts = ["mp3", "wav", "ogg", "flac", "aac"];

    if (imageExts.includes(ext)) return "image";
    if (videoExts.includes(ext)) return "video";
    if (audioExts.includes(ext)) return "audio";
    return "image";
  };

  const getStepsForMediaType = (mediaType) => {
    const stepsMap = {
      image: ["media_type_detection", "image_preprocessing", "CNN_inference", "artifact_detection"],
      video: [
        "media_type_detection",
        "frame_extraction",
        "face_detection",
        "CNN_inference",
        "temporal_verification",
        "artifact_detection",
      ],
      audio: [
        "media_type_detection",
        "spectrogram_generation",
        "frequency_analysis",
        "CNN_inference",
        "artifact_detection",
      ],
      text: [
        "media_type_detection",
        "tokenization",
        "LLM_pattern_detection",
        "perplexity_analysis",
        "stylistic_analysis",
        "artifact_detection",
      ],
    };
    return stepsMap[mediaType] || ["media_type_detection", "analysis"];
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
        {/* Header */}
        <header className="space-y-2">
          <div className="flex items-center justify-between">
            <div className="inline-flex items-center gap-3">
              <div className="h-12 w-12 rounded-xl bg-indigo-500/20 border border-indigo-500/30 grid place-items-center">
                <span className="text-indigo-300 font-bold text-xl">DG</span>
              </div>
              <div>
                <h1 className="text-3xl font-bold">DeepGuard AI</h1>
                <p className="text-sm text-slate-300">
                  Autonomous Multimodal Deepfake Detection Agent
                </p>
              </div>
            </div>
            <button
              onClick={() => setShowHistory(!showHistory)}
              className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-sm font-medium transition"
            >
              {showHistory ? "Hide History" : "Show History"}
            </button>
          </div>
        </header>

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Upload & Timeline */}
          <div className="lg:col-span-2 space-y-6">
            <UploadPanel onUpload={handleFileUpload} onTextSubmit={handleTextSubmit} loading={loading} />

            {loading && (
              <AgentTimeline
                steps={report ? report.analysis_steps : getStepsForMediaType("image")}
                currentStep={currentStep}
              />
            )}

            {error && (
              <div className="bg-rose-950/50 border border-rose-800 rounded-xl p-4">
                <div className="text-rose-300 font-medium">Error</div>
                <div className="text-rose-200 text-sm mt-1">{error}</div>
              </div>
            )}

            {report && (
              <>
                <ReportView report={report} />
                <AgentTimeline steps={report.analysis_steps} currentStep={report.analysis_steps.length} />
              </>
            )}
          </div>

          {/* Right Column - Results & History */}
          <div className="space-y-6">
            {report && (
              <>
                <ConfidenceGauge confidence={report.confidence} prediction={report.prediction} />
                <ArtifactList artifacts={report.detected_artifacts} />
              </>
            )}

            {showHistory && <HistoryPanel onSelectReport={handleSelectHistory} />}
          </div>
        </div>

        {/* Footer */}
        <footer className="text-xs text-slate-400 text-center pt-8 border-t border-slate-800">
          Backend API: <span className="font-mono">http://localhost:8000</span> | 
          Override with <span className="font-mono">REACT_APP_API_URL</span>
        </footer>
      </div>
    </div>
  );
}
