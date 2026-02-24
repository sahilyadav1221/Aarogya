import React from "react";

export default function Dashboard({ onStart }) {
  return (
    <section className="grid gap-6 md:grid-cols-2">
      <div className="rounded-lg shadow-sm bg-white p-6">
        <h2 className="text-2xl font-semibold mb-2">Welcome to Aarogya</h2>
        <p className="text-slate-600">
          Upload medical reports (text or images) and get cleaned, structured information with a plain-language summary. This frontend connects to a backend that performs OCR and text extraction.
        </p>
        <div className="mt-4 flex gap-3">
          <button className="px-4 py-2 rounded bg-primary text-white" onClick={() => onStart("text")}>Start with Text</button>
          <button className="px-4 py-2 rounded border" onClick={() => onStart("image")}>Upload Image</button>
        </div>
      </div>

      <div className="rounded-lg shadow-sm bg-white p-6">
        <h3 className="text-lg font-medium mb-2">Quick tips</h3>
        <ul className="list-disc pl-5 text-slate-600 space-y-1">
          <li>For scans, high-resolution images improve OCR accuracy.</li>
          <li>Use the editable extracted text to correct OCR mistakes before processing.</li>
          <li>This is not medical advice — always consult a clinician for decisions.</li>
        </ul>
      </div>
    </section>
  );
}