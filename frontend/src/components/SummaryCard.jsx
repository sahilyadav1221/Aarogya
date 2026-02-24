import React from "react";
import { jsPDF } from "jspdf";

export default function SummaryCard({ summary }) {
  function exportPDF() {
    const doc = new jsPDF();
    doc.setFontSize(12);
    doc.text("Aarogya - Summary", 10, 10);
    const lines = doc.splitTextToSize(summary, 180);
    doc.text(lines, 10, 20);
    doc.save("summary.pdf");
  }

  return (
    <div className="bg-white rounded shadow p-4 mt-4">
      <div className="flex items-start justify-between">
        <div>
          <h4 className="font-semibold">Plain-language Summary</h4>
          <p className="mt-2 text-slate-700 whitespace-pre-wrap">{summary}</p>
        </div>
        <div className="flex flex-col items-end gap-2">
          <button onClick={exportPDF} className="px-3 py-1.5 rounded bg-primary text-white text-sm">Export PDF</button>
          <div className="text-xs text-slate-400">Not medical advice — consult a clinician.</div>
        </div>
      </div>
    </div>
  );
}