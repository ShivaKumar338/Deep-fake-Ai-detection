import React from "react";

export default function ReportView({ report }) {
  if (!report) return null;

  return (
    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h3 className="text-xl font-semibold text-slate-200">Analysis Report</h3>
        <div className="text-xs text-slate-400">
          ID: {report.analysis_id?.substring(0, 8)}...
        </div>
      </div>

      {/* Prediction Summary */}
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-4">
          <div className="text-xs text-slate-400 mb-1">Media Type</div>
          <div className="text-lg font-semibold text-slate-200 capitalize">{report.media_type}</div>
        </div>
        <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-4">
          <div className="text-xs text-slate-400 mb-1">Prediction</div>
          <div
            className={`text-lg font-semibold ${
              report.prediction === "REAL" ? "text-emerald-400" : "text-rose-400"
            }`}
          >
            {report.prediction}
          </div>
        </div>
      </div>

      {/* Explanation */}
      {report.explanation && (
        <div>
          <h4 className="text-sm font-semibold text-slate-300 mb-2">Explanation</h4>
          <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-4">
            <p className="text-sm text-slate-300 whitespace-pre-line">{report.explanation}</p>
          </div>
        </div>
      )}

      {/* Analysis Steps */}
      {report.analysis_steps && report.analysis_steps.length > 0 && (
        <div>
          <h4 className="text-sm font-semibold text-slate-300 mb-2">Analysis Steps</h4>
          <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-4">
            <div className="flex flex-wrap gap-2">
              {report.analysis_steps.map((step, index) => (
                <span
                  key={index}
                  className="px-3 py-1 bg-indigo-500/20 text-indigo-300 text-xs rounded-full border border-indigo-500/30"
                >
                  {step.replace(/_/g, " ")}
                </span>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Detected Artifacts */}
      {report.detected_artifacts && report.detected_artifacts.length > 0 && (
        <div>
          <h4 className="text-sm font-semibold text-slate-300 mb-2">Detected Artifacts</h4>
          <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-4">
            <ul className="space-y-2">
              {report.detected_artifacts.map((artifact, index) => (
                <li key={index} className="flex items-center gap-2 text-sm text-slate-300">
                  <div className="w-1.5 h-1.5 rounded-full bg-rose-500" />
                  {artifact}
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}
