import React from "react";

export default function AgentTimeline({ steps, currentStep }) {
  if (!steps || steps.length === 0) return null;

  return (
    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6">
      <h3 className="text-lg font-semibold text-slate-200 mb-4">Agent Reasoning Timeline</h3>
      <div className="space-y-3">
        {steps.map((step, index) => {
          const isCompleted = index < currentStep;
          const isCurrent = index === currentStep;
          const stepName = step.replace(/_/g, " ").replace(/\b\w/g, (l) => l.toUpperCase());

          return (
            <div key={index} className="flex items-start gap-3">
              <div
                className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium transition ${
                  isCompleted
                    ? "bg-emerald-500 text-white"
                    : isCurrent
                    ? "bg-indigo-500 text-white animate-pulse"
                    : "bg-slate-700 text-slate-400"
                }`}
              >
                {isCompleted ? "✓" : index + 1}
              </div>
              <div className="flex-1 pt-1">
                <div
                  className={`text-sm font-medium ${
                    isCompleted ? "text-emerald-300" : isCurrent ? "text-indigo-300" : "text-slate-400"
                  }`}
                >
                  {stepName}
                </div>
                {isCurrent && (
                  <div className="text-xs text-slate-500 mt-1">In progress...</div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
