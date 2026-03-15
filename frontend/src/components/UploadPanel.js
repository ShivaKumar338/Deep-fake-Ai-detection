import React, { useMemo, useState } from "react";

export default function UploadPanel({ onUpload, onTextSubmit, loading }) {
  const [activeTab, setActiveTab] = useState("file");
  const [file, setFile] = useState(null);
  const [text, setText] = useState("");

  const previewUrl = useMemo(() => {
    if (!file) return null;
    return URL.createObjectURL(file);
  }, [file]);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
    }
  };

  const handleFileUpload = () => {
    if (!file) return;
    onUpload(file);
  };

  const handleTextSubmit = () => {
    if (!text.trim()) return;
    onTextSubmit(text);
  };

  const detectMediaType = (filename) => {
    const ext = filename.toLowerCase().split(".").pop();
    const imageExts = ["jpg", "jpeg", "png", "gif", "bmp", "webp"];
    const videoExts = ["mp4", "avi", "mov", "mkv", "webm"];
    const audioExts = ["mp3", "wav", "ogg", "flac", "aac"];

    if (imageExts.includes(ext)) return "image";
    if (videoExts.includes(ext)) return "video";
    if (audioExts.includes(ext)) return "audio";
    return "image"; // default
  };

  return (
    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6 space-y-4">
      <div className="flex gap-2 border-b border-slate-800 pb-2">
        <button
          onClick={() => setActiveTab("file")}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition ${
            activeTab === "file"
              ? "bg-indigo-500 text-white"
              : "bg-slate-800 text-slate-300 hover:bg-slate-700"
          }`}
        >
          Upload Media
        </button>
        <button
          onClick={() => setActiveTab("text")}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition ${
            activeTab === "text"
              ? "bg-indigo-500 text-white"
              : "bg-slate-800 text-slate-300 hover:bg-slate-700"
          }`}
        >
          Text Analysis
        </button>
      </div>

      {activeTab === "file" && (
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-200 mb-2">
              Select Media File
            </label>
            <input
              type="file"
              accept="image/*,video/*,audio/*"
              onChange={handleFileChange}
              className="block w-full text-sm text-slate-200 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:bg-slate-800 file:text-slate-100 hover:file:bg-slate-700"
            />
          </div>

          {previewUrl && file && (
            <div className="rounded-xl overflow-hidden border border-slate-800 bg-black">
              {file.type.startsWith("image/") && (
                <img src={previewUrl} alt="preview" className="w-full max-h-64 object-contain" />
              )}
              {file.type.startsWith("video/") && (
                <video src={previewUrl} controls className="w-full max-h-64" />
              )}
              {file.type.startsWith("audio/") && (
                <div className="p-4">
                  <audio src={previewUrl} controls className="w-full" />
                </div>
              )}
            </div>
          )}

          <button
            onClick={handleFileUpload}
            disabled={!file || loading}
            className="w-full inline-flex items-center justify-center gap-2 px-4 py-2 rounded-lg bg-indigo-500 hover:bg-indigo-400 disabled:opacity-60 disabled:cursor-not-allowed text-white font-medium"
          >
            {loading ? (
              <>
                <div className="h-5 w-5 animate-spin rounded-full border-2 border-white border-t-transparent" />
                Analyzing...
              </>
            ) : (
              "Analyze Media"
            )}
          </button>
        </div>
      )}

      {activeTab === "text" && (
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-200 mb-2">
              Enter Text
            </label>
            <textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              rows={8}
              placeholder="Paste or type text here for deepfake detection..."
              className="w-full rounded-xl bg-slate-950 border border-slate-800 p-3 text-sm text-slate-100 outline-none focus:border-indigo-500 resize-none"
            />
          </div>

          <button
            onClick={handleTextSubmit}
            disabled={!text.trim() || loading}
            className="w-full inline-flex items-center justify-center gap-2 px-4 py-2 rounded-lg bg-indigo-500 hover:bg-indigo-400 disabled:opacity-60 disabled:cursor-not-allowed text-white font-medium"
          >
            {loading ? (
              <>
                <div className="h-5 w-5 animate-spin rounded-full border-2 border-white border-t-transparent" />
                Analyzing...
              </>
            ) : (
              "Analyze Text"
            )}
          </button>
        </div>
      )}
    </div>
  );
}
