import { useRef, useState } from "react";

const acceptedFileTypes = ".pdf,.docx";

function formatFileSize(bytes) {
  if (!bytes) {
    return "0 KB";
  }

  const units = ["B", "KB", "MB", "GB"];
  let value = bytes;
  let index = 0;

  while (value >= 1024 && index < units.length - 1) {
    value /= 1024;
    index += 1;
  }

  return `${value.toFixed(index === 0 ? 0 : 1)} ${units[index]}`;
}

function Upload({ selectedFile, loading, error, onFileSelect, onSubmit }) {
  const inputRef = useRef(null);
  const [dragActive, setDragActive] = useState(false);

  const handleDragOver = (event) => {
    event.preventDefault();
    setDragActive(true);
  };

  const handleDragLeave = (event) => {
    event.preventDefault();
    setDragActive(false);
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setDragActive(false);

    const file = event.dataTransfer.files?.[0];
    if (file) {
      onFileSelect(file);
    }
  };

  const handleInputChange = (event) => {
    const file = event.target.files?.[0];
    if (file) {
      onFileSelect(file);
    }
  };

  return (
    <section className="glass-card flex flex-col justify-between border border-slate-200/80 p-6">
      <div className="space-y-4">
        <div>
          <h2 className="text-2xl font-bold text-ink">Upload resume</h2>
          <p className="mt-2 text-sm leading-6 text-slate-600">
            Drag a file into the drop zone or browse from your machine. This
            starter supports multi-page PDF and DOCX resumes.
          </p>
        </div>

        <button
          type="button"
          className={`relative flex min-h-[250px] w-full cursor-pointer flex-col items-center justify-center rounded-3xl border border-dashed px-6 py-8 text-center transition ${
            dragActive
              ? "border-accent bg-accent/5"
              : "border-slate-300 bg-slate-50/80 hover:border-accent/60 hover:bg-white"
          }`}
          onClick={() => inputRef.current?.click()}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
        >
          <input
            ref={inputRef}
            type="file"
            accept={acceptedFileTypes}
            className="hidden"
            onChange={handleInputChange}
          />

          <div className="mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-slate-950 text-white">
            <span className="text-2xl font-black">+</span>
          </div>
          <p className="text-lg font-semibold text-ink">
            Drop your resume here
          </p>
          <p className="mt-2 text-sm text-slate-500">
            PDF and DOCX only. Best results come from text-based resumes.
          </p>
          {selectedFile ? (
            <div className="mt-5 rounded-2xl bg-white px-4 py-3 text-left ring-1 ring-slate-200">
              <p className="truncate text-sm font-semibold text-ink">
                {selectedFile.name}
              </p>
              <p className="mt-1 text-xs uppercase tracking-[0.18em] text-slate-500">
                {formatFileSize(selectedFile.size)}
              </p>
            </div>
          ) : null}
        </button>

        {error ? (
          <div className="rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
            {error}
          </div>
        ) : null}
      </div>

      <div className="mt-6 flex flex-col gap-3 sm:flex-row">
        <button
          type="button"
          onClick={onSubmit}
          disabled={loading || !selectedFile}
          className="inline-flex items-center justify-center rounded-2xl bg-slate-950 px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-300"
        >
          {loading ? (
            <span className="inline-flex items-center gap-2">
              <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white" />
              Parsing resume...
            </span>
          ) : (
            "Upload and Parse"
          )}
        </button>
        <button
          type="button"
          onClick={() => inputRef.current?.click()}
          className="inline-flex items-center justify-center rounded-2xl border border-slate-300 bg-white px-5 py-3 text-sm font-semibold text-ink transition hover:border-accent hover:text-accent"
        >
          Choose File
        </button>
      </div>
    </section>
  );
}

export default Upload;

