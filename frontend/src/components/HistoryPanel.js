import React, { useEffect, useState } from "react";
import { fetchHistory } from "../api";

export default function HistoryPanel({ onSelectReport }) {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    try {
      setLoading(true);
      const data = await fetchHistory(10);
      setHistory(data.items || []);
      setError("");
    } catch (e) {
      setError(e.message || "Failed to load history");
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (timestamp) => {
    if (!timestamp) return "Unknown";
    try {
      const date = new Date(timestamp);
      return date.toLocaleString();
    } catch {
      return timestamp;
    }
  };

  return (
    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-slate-200">Analysis History</h3>
        <button
          onClick={loadHistory}
          className="text-xs text-indigo-400 hover:text-indigo-300"
        >
          Refresh
        </button>
      </div>

      {loading && (
        <div className="text-center py-8">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-indigo-500 border-t-transparent mx-auto" />
          <div className="text-sm text-slate-400 mt-2">Loading history...</div>
        </div>
      )}

      {error && (
        <div className="text-rose-300 text-sm py-4">{error}</div>
      )}

      {!loading && !error && history.length === 0 && (
        <div className="text-slate-400 text-sm py-4 text-center">
          No analysis history yet.
        </div>
      )}

      {!loading && !error && history.length > 0 && (
        <div className="space-y-2 max-h-96 overflow-y-auto">
          {history.map((item) => (
            <div
              key={item.analysis_id}
              onClick={() => onSelectReport && onSelectReport(item.analysis_id)}
              className="bg-slate-800/50 border border-slate-700 rounded-lg p-3 cursor-pointer hover:bg-slate-800 transition"
            >
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs font-medium text-slate-300 capitalize">
                  {item.media_type}
                </span>
                <span
                  className={`text-xs font-medium ${
                    item.prediction === "REAL" ? "text-emerald-400" : "text-rose-400"
                  }`}
                >
                  {item.prediction}
                </span>
              </div>
              <div className="text-xs text-slate-400 mb-1">
                Confidence: {(item.confidence * 100).toFixed(1)}%
              </div>
              <div className="text-xs text-slate-500">
                {formatDate(item.timestamp)}
              </div>
              {item.artifacts_detected && item.artifacts_detected.length > 0 && (
                <div className="mt-2 flex flex-wrap gap-1">
                  {item.artifacts_detected.slice(0, 2).map((artifact, idx) => (
                    <span
                      key={idx}
                      className="px-2 py-0.5 bg-rose-500/20 text-rose-300 text-xs rounded border border-rose-500/30"
                    >
                      {artifact}
                    </span>
                  ))}
                  {item.artifacts_detected.length > 2 && (
                    <span className="px-2 py-0.5 text-slate-500 text-xs">
                      +{item.artifacts_detected.length - 2} more
                    </span>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
