import React, { useState } from "react";
import Spinner from "./Spinner";
import ResultBadge from "./ResultBadge";
import { predictText } from "../api";

export default function TextTab() {
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  async function onPredict() {
    setError("");
    setResult(null);
    if (!text.trim()) {
      setError("Please enter some text.");
      return;
    }
    setLoading(true);
    try {
      const res = await predictText(text);
      setResult(res);
    } catch (e) {
      setError(e.message || "Prediction failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-4">
      <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 space-y-3">
        <div className="text-sm font-medium text-slate-200">Enter Text</div>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          rows={6}
          placeholder="Paste or type text here..."
          className="w-full rounded-xl bg-slate-950 border border-slate-800 p-3 text-sm outline-none focus:border-indigo-500"
        />
        <button
          onClick={onPredict}
          disabled={loading}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-indigo-500 hover:bg-indigo-400 disabled:opacity-60"
        >
          {loading && <Spinner />}
          Predict
        </button>
      </div>

      {error && <div className="text-rose-300 text-sm">{error}</div>}
      <ResultBadge prediction={result?.prediction} confidence={result?.confidence} />
    </div>
  );
}

