type Props = {
  file: File | null;
  onFileChange: (file: File | null) => void;
};

export function UploadPanel({ file, onFileChange }: Props) {
  return (
    <div className="card">
      <h2 style={{ marginTop: 0 }}>1) Upload</h2>
      <label>Video/Audio file</label>
      <input
        type="file"
        accept="video/*,audio/*"
        onChange={(e) => onFileChange(e.target.files?.[0] ?? null)}
      />
      {file ? (
        <p className="muted" style={{ marginBottom: 0 }}>
          Selected: {file.name} ({Math.round(file.size / 1024 / 1024)} MB)
        </p>
      ) : (
        <p className="muted" style={{ marginBottom: 0 }}>
          Choose a local file to generate subtitles.
        </p>
      )}
    </div>
  );
}

