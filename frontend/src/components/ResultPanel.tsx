import type { Job } from "../api";
import { getDownloadUrl } from "../api";

type Props = {
  job: Job | null;
  onReset: () => void;
};

export function ResultPanel({ job, onReset }: Props) {
  if (!job) return null;

  if (job.status === "failed") {
    return (
      <div className="card">
        <h2 style={{ marginTop: 0 }}>4) Result</h2>
        <p className="error">
          Failed: <span className="muted">{job.error_message || "Unknown error"}</span>
        </p>
        <button onClick={onReset}>Start new job</button>
      </div>
    );
  }

  if (job.status === "succeeded") {
    return (
      <div className="card">
        <h2 style={{ marginTop: 0 }}>4) Result</h2>
        <a href={getDownloadUrl(job.id)}>
          <button>Download SRT</button>
        </a>
        <p className="muted" style={{ marginBottom: 0 }}>
          Job ID: {job.id}
        </p>
        <div style={{ marginTop: 12 }}>
          <button onClick={onReset}>Start new job</button>
        </div>
      </div>
    );
  }

  return null;
}

