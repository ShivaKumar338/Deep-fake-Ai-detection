import React, { useState } from "react";

export default function ArtifactList({ artifacts }) {
  const [expanded, setExpanded] = useState({});

  if (!artifacts || artifacts.length === 0) {
    return (
      <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6">
        <h3 className="text-lg font-semibold text-slate-200 mb-4">Detected Artifacts</h3>
        <div className="text-slate-400 text-sm">No artifacts detected. Content appears authentic.</div>
      </div>
    );
  }

  const toggleExpand = (index) => {
    setExpanded((prev) => ({ ...prev, [index]: !prev[index] }));
  };

  return (
    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6">
      <h3 className="text-lg font-semibold text-slate-200 mb-4">
        Detected Artifacts ({artifacts.length})
      </h3>
      <div className="space-y-2">
        {artifacts.map((artifact, index) => (
          <div
            key={index}
            className="bg-slate-800/50 border border-slate-700 rounded-lg p-3 cursor-pointer hover:bg-slate-800 transition"
            onClick={() => toggleExpand(index)}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-rose-500" />
                <span className="text-sm font-medium text-slate-200">{artifact}</span>
              </div>
              <svg
                className={`w-4 h-4 text-slate-400 transition-transform ${
                  expanded[index] ? "rotate-180" : ""
                }`}
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            </div>
            {expanded[index] && (
              <div className="mt-2 text-xs text-slate-400 pt-2 border-t border-slate-700">
                Click to view detailed explanation in the report.
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
