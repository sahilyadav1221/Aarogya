import axios from "axios";

// Vite exposes env vars as import.meta.env.VITE_*
const BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

const client = axios.create({
  baseURL: BASE,
  timeout: 30_000,
  headers: {
    Accept: "application/json"
  }
});

export async function postText(text) {
  // calls POST /extract/text
  return client.post("/extract/text", { text });
}

export async function postImage(file) {
  // calls POST /extract/image, sends FormData
  const fd = new FormData();
  fd.append("file", file, file.name);
  return client.post("/extract/image", fd, {
    headers: { "Content-Type": "multipart/form-data" }
  });
}