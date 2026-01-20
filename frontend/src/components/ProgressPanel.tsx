import type { Job, WsJobMessage } from "../api";

type Props = {
  job: Job | null;
  wsMessage: WsJobMessage | null;
};

export function ProgressPanel({ job, wsMessage }: Props) {
  const progress = job?.progress ?? wsMessage?.progress ?? 0;
  const status = job?.status ?? wsMessage?.status ?? "queued";
  const step = job?.step ?? wsMessage?.step ?? "upload";
  const message = wsMessage?.message ?? "";

  return (
    <div className="card">
      <h2 style={{ marginTop: 0 }}>3) Progress</h2>
      <div className="progress" aria-label="progress bar">
        <div style={{ width: `${progress}%` }} />
      </div>
      <p style={{ marginBottom: 0 }}>
        <strong>{progress}%</strong> · <span className="muted">status:</span> {status} ·{" "}
        <span className="muted">step:</span> {step}
      </p>
      {message ? (
        <p className="muted" style={{ marginTop: 6, marginBottom: 0 }}>
          {message}
        </p>
      ) : null}
    </div>
  );
}

