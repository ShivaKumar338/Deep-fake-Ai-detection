import React from "react";

export default function ResultBadge({ prediction, confidence }) {
  if (!prediction) return null;
  const isReal = prediction === "REAL";
  const color = isReal ? "text-emerald-300 bg-emerald-950/50 border-emerald-800" : "text-rose-300 bg-rose-950/40 border-rose-800";

  return (
    <div className={`border rounded-xl p-4 ${color}`}>
      <div className="text-lg font-semibold">{prediction}</div>
      {typeof confidence === "number" && (
        <div className="text-sm opacity-90">Confidence: {confidence.toFixed(4)}</div>
      )}
    </div>
  );
}

