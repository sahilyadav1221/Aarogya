import React, { useState, useRef } from "react";
import { postImage, postText } from "../lib/api";
import LoadingSpinner from "./LoadingSpinner";
import ResultCard from "./ResultCard";
import SummaryCard from "./SummaryCard";

export default function ImageUploadForm() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [extractedText, setExtractedText] = useState("");
  const [metadata, setMetadata] = useState(null);
  const [results, setResults] = useState(null);
  const [summary, setSummary] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const inputRef = useRef();

  function handleFileChange(e) {
    const f = e.target.files?.[0];
    if (!f) return;
    setFile(f);
    setPreview(URL.createObjectURL(f));
  }

  async function handleUpload() {
    setError(null);
    setLoading(true);
    setExtractedText("");
    setMetadata(null);
    setResults(null);
    setSummary("");
    try {
      const resp = await postImage(file);
      const data = resp.data;
      // flexible handling:
      setExtractedText(data.text || data.clean_text || "");
      setMetadata(data.metadata || {});
      // If backend already returns structured results:
      if (data.tests || data.summary) {
        setResults(data.tests || []);
        setSummary(data.summary || "");
      }
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  }

  async function processExtractedText() {
    // call /simplify/text with the extracted text to get structured results
    if (!extractedText) return;
    setLoading(true);
    setError(null);
    try {
      const r = await postText(extractedText);
      const d = r.data;
      setResults(d.tests || []);
      setSummary(d.summary || "");
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="max-w-4xl mx-auto grid gap-6">
      <div className="bg-white rounded shadow p-4">
        <label className="block text-sm font-medium mb-2">Upload image (PNG/JPEG/TIFF)</label>
        <div className="border-dashed border-2 p-6 rounded text-center">
          <input ref={inputRef} type="file" accept="image/*" onChange={handleFileChange} className="hidden" />
          <div className="flex flex-col items-center gap-3">
            <button className="px-4 py-2 bg-primary text-white rounded" onClick={() => inputRef.current.click()}>Choose file</button>
            <div className="text-sm text-slate-600">or drag & drop (not implemented — click to choose)</div>
            {preview && <img src={preview} alt="preview" className="max-h-48 object-contain rounded shadow" />}
          </div>
        </div>
        <div className="mt-3 flex items-center gap-3">
          <button disabled={!file || loading} className="px-4 py-2 rounded bg-primary text-white" onClick={handleUpload}>
            {loading ? "Uploading..." : "Upload & Extract"}
          </button>
          <button disabled={!extractedText || loading} className="px-4 py-2 rounded border" onClick={processExtractedText}>
            Process Extracted Text
          </button>
          {loading && <LoadingSpinner size={1.5} />}
        </div>
        {error && <div className="mt-3 text-red-600">{error}</div>}
      </div>

      {metadata && (
        <div className="bg-white rounded shadow p-4">
          <h4 className="font-semibold">Preprocessing Metadata</h4>
          <div className="mt-2 text-sm text-slate-700">
            <div>Segments: {metadata.segments ?? "—"}</div>
            <div>Words: {metadata.word_count ?? "—"}</div>
            <div>Confidence: {metadata.mean_confidence ?? "—"} (min {metadata.min_confidence ?? "—"}, max {metadata.max_confidence ?? "—"})</div>
          </div>
        </div>
      )}

      {extractedText && (
        <div className="bg-white rounded shadow p-4">
          <h4 className="font-semibold mb-2">Extracted text (editable)</h4>
          <textarea value={extractedText} onChange={(e) => setExtractedText(e.target.value)} rows={8} className="w-full rounded border p-3 text-sm" />
        </div>
      )}

      {results && results.length > 0 && <ResultCard tests={results} summary={summary} />}

      {summary && <SummaryCard summary={summary} />}
    </div>
  );
}