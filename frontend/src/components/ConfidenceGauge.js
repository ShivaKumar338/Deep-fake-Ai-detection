import React from "react";

export default function ConfidenceGauge({ confidence, prediction }) {
  const percentage = Math.round(confidence * 100);
  const isReal = prediction === "REAL";

  // Calculate SVG circle properties
  const radius = 60;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (confidence * circumference);

  return (
    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6">
      <h3 className="text-lg font-semibold text-slate-200 mb-4 text-center">Confidence Score</h3>
      <div className="flex flex-col items-center justify-center">
        <div className="relative w-40 h-40">
          <svg className="transform -rotate-90 w-40 h-40">
            {/* Background circle */}
            <circle
              cx="80"
              cy="80"
              r={radius}
              stroke="currentColor"
              strokeWidth="12"
              fill="none"
              className="text-slate-700"
            />
            {/* Progress circle */}
            <circle
              cx="80"
              cy="80"
              r={radius}
              stroke="currentColor"
              strokeWidth="12"
              fill="none"
              strokeDasharray={circumference}
              strokeDashoffset={offset}
              strokeLinecap="round"
              className={isReal ? "text-emerald-500" : "text-rose-500"}
              style={{ transition: "all 0.5s ease" }}
            />
          </svg>
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="text-center">
              <div className={`text-3xl font-bold ${isReal ? "text-emerald-400" : "text-rose-400"}`}>
                {percentage}%
              </div>
              <div className={`text-sm ${isReal ? "text-emerald-300" : "text-rose-300"} mt-1`}>
                {prediction}
              </div>
            </div>
          </div>
        </div>
        <div className="mt-4 text-sm text-slate-400">
          Raw Score: {confidence.toFixed(4)}
        </div>
      </div>
    </div>
  );
}
