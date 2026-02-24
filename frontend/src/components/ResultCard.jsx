import React from "react";

function detectAbnormal(test, summary = "") {
  // best effort: check if summary mentions test name and 'high'/'low'
  if (!summary) return "neutral";
  const name = (test.name || "").split(/[\s\/(),.-]+/)[0];
  const s = summary.toLowerCase();
  if (s.includes(name.toLowerCase()) && s.includes("high")) return "high";
  if (s.includes(name.toLowerCase()) && s.includes("low")) return "low";
  return "neutral";
}

export default function ResultCard({ tests = [], summary = "" }) {
  return (
    <div className="bg-white rounded shadow p-4">
      <div className="flex items-center justify-between">
        <h4 className="font-semibold">Extracted Tests</h4>
        <div className="text-sm text-slate-500">Total: {tests.length}</div>
      </div>

      <div className="mt-4 overflow-x-auto">
        <table className="min-w-full text-sm">
          <thead className="text-left text-slate-600">
            <tr>
              <th className="py-2 pr-4">Test</th>
              <th className="py-2 pr-4">Value</th>
              <th className="py-2 pr-4">Unit</th>
              <th className="py-2 pr-4">Reference</th>
              <th className="py-2 pr-4">Raw</th>
            </tr>
          </thead>
          <tbody>
            {tests.map((t, i) => {
              const status = detectAbnormal(t, summary);
              return (
                <tr key={i} className="border-t">
                  <td className="py-2 pr-4 font-medium">{t.name}</td>
                  <td className={`py-2 pr-4 ${status === "high" ? "text-red-600" : status === "low" ? "text-orange-600" : "text-slate-700"}`}>{t.value ?? "—"}</td>
                  <td className="py-2 pr-4 text-slate-600">{t.unit ?? "—"}</td>
                  <td className="py-2 pr-4 text-slate-600">{t.reference_range ?? "—"}</td>
                  <td className="py-2 pr-4 text-slate-500">{t.raw ?? "—"}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}