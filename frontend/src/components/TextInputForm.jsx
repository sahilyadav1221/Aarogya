import React, { useState } from "react";
import { postText } from "../lib/api";
import LoadingSpinner from "./LoadingSpinner";
import ResultCard from "./ResultCard";
import SummaryCard from "./SummaryCard";

export default function TextInputForm() {
  const [text, setText] = useState("");
  const [cleanText, setCleanText] = useState(null);
  const [lines, setLines] = useState([]);
  const [results, setResults] = useState(null);
  const [summary, setSummary] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function handleSubmit(e) {
    e.preventDefault();
    setError(null);
    setResults(null);
    setSummary("");
    setCleanText(null);
    setLines([]);
    if (!text.trim()) {
      setError("Please enter report text.");
      return;
    }
    setLoading(true);
    try {
      const resp = await postText(text);
      const data = resp.data;
      // Robust handling: if backend returns tests+summary use them; otherwise show cleaned text
      if (data.tests || data.summary) {
        setResults(data.tests || []);
        setSummary(data.summary || "");
        setCleanText(data.original_text || data.clean_text || text);
        setLines(data.lines || []);
      } else {
        // cleaned extraction
        setCleanText(data.clean_text || data.cleanText || text);
        setLines(data.lines || []);
        setSummary(data.summary || "");
      }
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="max-w-4xl mx-auto grid gap-6">
      <div className="bg-white rounded shadow p-4">
        <form onSubmit={handleSubmit}>
          <label className="block text-sm font-medium mb-2">Paste medical report text</label>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            rows={10}
            className="w-full rounded border p-3 text-sm"
            placeholder="Paste report text here..."
          />
          <div className="flex items-center gap-3 mt-3">
            <button type="submit" className="px-4 py-2 rounded bg-primary text-white" disabled={loading}>
              {loading ? "Processing..." : "Submit"}
            </button>
            <button type="button" className="px-4 py-2 rounded border" onClick={() => { setText(""); setResults(null); setSummary(""); }}>
              Clear
            </button>
            {loading && <LoadingSpinner size={1.5} />}
          </div>
          {error && <div className="mt-3 text-red-600">{error}</div>}
        </form>
      </div>

      {cleanText && (
        <div className="bg-white rounded shadow p-4">
          <h4 className="font-semibold mb-2">Cleaned / Structured Text</h4>
          <pre className="whitespace-pre-wrap text-sm text-slate-700">{cleanText}</pre>
          {lines.length > 0 && (
            <div className="mt-3">
              <strong className="text-sm text-slate-600">Lines ({lines.length}):</strong>
              <ul className="mt-2 text-sm space-y-1">
                {lines.map((l, i) => <li key={i} className="text-slate-700">• {l}</li>)}
              </ul>
            </div>
          )}
        </div>
      )}

      {results && results.length > 0 && (
        <ResultCard tests={results} summary={summary} />
      )}

      {summary && <SummaryCard summary={summary} />}
    </div>
  );
}