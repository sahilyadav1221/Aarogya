import React from "react";

export default function Header({ onChangeTab, active }) {
  const tabs = [
    { id: "dashboard", label: "Dashboard" },
    { id: "text", label: "Text Input" },
    { id: "image", label: "Image Upload" }
  ];

  return (
    <header className="bg-white shadow-sm">
      <div className="container mx-auto px-4 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="h-10 w-10 rounded-md bg-primary flex items-center justify-center text-white font-bold">A</div>
          <div>
            <div className="text-lg font-semibold">Aarogya</div>
            <div className="text-xs text-slate-500">Medical report simplifier</div>
          </div>
        </div>

        <nav className="hidden md:flex items-center gap-2">
          {tabs.map((t) => (
            <button
              key={t.id}
              onClick={() => onChangeTab(t.id)}
              className={`px-4 py-2 rounded-md hover:shadow-sm transition ${
                active === t.id ? "bg-primary text-white" : "text-slate-700"
              }`}
            >
              {t.label}
            </button>
          ))}
        </nav>

        <div className="md:hidden">
          {/* small-screen menu */}
          <select
            value={active}
            onChange={(e) => onChangeTab(e.target.value)}
            className="border rounded-md px-2 py-1"
          >
            {tabs.map((t) => (
              <option key={t.id} value={t.id}>
                {t.label}
              </option>
            ))}
          </select>
        </div>
      </div>
    </header>
  );
}