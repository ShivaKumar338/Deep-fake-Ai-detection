import React from "react";

export default function Tabs({ tabs, activeId, onChange }) {
  return (
    <div className="flex flex-wrap gap-2">
      {tabs.map((t) => {
        const active = t.id === activeId;
        return (
          <button
            key={t.id}
            onClick={() => onChange(t.id)}
            className={[
              "px-4 py-2 rounded-lg text-sm font-medium transition",
              active
                ? "bg-indigo-500 text-white"
                : "bg-slate-900 text-slate-200 hover:bg-slate-800"
            ].join(" ")}
          >
            {t.label}
          </button>
        );
      })}
    </div>
  );
}

