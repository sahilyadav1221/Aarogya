import React, { useState } from "react";
import Header from "./components/Header";
import Dashboard from "./components/Dashboard";
import TextInputForm from "./components/TextInputForm";
import ImageUploadForm from "./components/ImageUploadForm";

export default function App() {
  const [tab, setTab] = useState("dashboard"); // dashboard | text | image

  return (
    <div className="min-h-screen">
      <Header onChangeTab={setTab} active={tab} />
      <main className="container mx-auto px-4 py-8">
        {tab === "dashboard" && <Dashboard onStart={(t) => setTab(t)} />}
        {tab === "text" && <TextInputForm />}
        {tab === "image" && <ImageUploadForm />}
      </main>
    </div>
  );
}