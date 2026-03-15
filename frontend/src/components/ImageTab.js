import React, { useMemo, useState } from "react";
import Spinner from "./Spinner";
import ResultBadge from "./ResultBadge";
import { predictFile } from "../api";

export default function ImageTab() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const previewUrl = useMemo(() => {
    if (!file) return "";
    return URL.createObjectURL(file);
  }, [file]);

  async function onPredict() {
    setError("");
    setResult(null);
    if (!file) {
      setError("Please select an image file.");
      return;
    }
    setLoading(true);
    try {
      const res = await predictFile("image", file);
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
        <div className="text-sm font-medium text-slate-200">Upload Image</div>
        <input
          type="file"
          accept="image/*"
          onChange={(e) => setFile(e.target.files?.[0] || null)}
          className="block w-full text-sm text-slate-200 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:bg-slate-800 file:text-slate-100 hover:file:bg-slate-700"
        />
        {previewUrl && (
          <div className="rounded-xl overflow-hidden border border-slate-800">
            <img src={previewUrl} alt="preview" className="w-full max-h-80 object-contain bg-black" />
          </div>
        )}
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

