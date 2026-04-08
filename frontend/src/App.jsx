import { useState } from "react";
import { parseResume } from "./api";
import Upload from "./Upload";
import Result from "./Result";

function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [parsedResult, setParsedResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleFileSelect = (file) => {
    setSelectedFile(file);
    setParsedResult(null);
    setError("");
  };

  const handleSubmit = async () => {
    if (!selectedFile) {
      setError("Choose a PDF or DOCX resume before uploading.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const data = await parseResume(selectedFile);
      setParsedResult(data);
    } catch (requestError) {
      const message =
        requestError.response?.data?.detail ||
        "The resume could not be parsed. Please try a different file.";
      setError(message);
      setParsedResult(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen px-4 py-10 text-ink sm:px-6 lg:px-8">
      <div className="mx-auto flex w-full max-w-7xl flex-col gap-8">
        <section className="glass-card overflow-hidden">
          <div className="grid gap-8 px-6 py-8 md:grid-cols-[1.15fr_0.85fr] md:px-10 md:py-10">
            <div className="space-y-6">
              <span className="inline-flex rounded-full bg-accent/10 px-3 py-1 text-xs font-semibold uppercase tracking-[0.2em] text-accent">
                Phase 1 Resume Parsing
              </span>
              <div className="space-y-4">
                <h1 className="max-w-2xl text-4xl font-extrabold tracking-tight text-ink md:text-5xl">
                  Lightweight resume parsing for PDF and DOCX uploads.
                </h1>
                <p className="max-w-2xl text-base leading-7 text-slate-600 md:text-lg">
                  Upload a resume, extract clean text, and return structured JSON
                  for candidate data without using any paid API.
                </p>
              </div>
              <div className="grid gap-3 sm:grid-cols-3">
                <div className="rounded-2xl bg-slate-950 px-4 py-4 text-white">
                  <p className="text-xs uppercase tracking-[0.18em] text-slate-400">
                    Input
                  </p>
                  <p className="mt-2 text-lg font-semibold">PDF / DOCX</p>
                </div>
                <div className="rounded-2xl bg-white px-4 py-4 ring-1 ring-slate-200">
                  <p className="text-xs uppercase tracking-[0.18em] text-slate-500">
                    Output
                  </p>
                  <p className="mt-2 text-lg font-semibold text-ink">
                    Structured JSON
                  </p>
                </div>
                <div className="rounded-2xl bg-warm/10 px-4 py-4 ring-1 ring-warm/20">
                  <p className="text-xs uppercase tracking-[0.18em] text-warm">
                    Ready for later
                  </p>
                  <p className="mt-2 text-lg font-semibold text-ink">Ollama</p>
                </div>
              </div>
            </div>

            <Upload
              selectedFile={selectedFile}
              loading={loading}
              error={error}
              onFileSelect={handleFileSelect}
              onSubmit={handleSubmit}
            />
          </div>
        </section>

        <Result result={parsedResult} />
      </div>
    </main>
  );
}

export default App;

