import { useEffect, useRef, useState } from "react";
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
  
  const [logs, setLogs] = useState<string[]>([]);
  const logsEndRef = useRef<HTMLDivElement>(null);
  
  // Accumulate logs from WebSocket messages
  useEffect(() => {
    if (wsMessage?.log) {
      setLogs(prev => {
        const newLogs = [...prev, wsMessage.log!];
        // Keep last 100 lines to avoid memory issues
        return newLogs.slice(-100);
      });
    }
  }, [wsMessage?.log]);
  
  // Reset logs when starting a new job
  useEffect(() => {
    if (job?.id) {
      setLogs([]);
    }
  }, [job?.id]);
  
  // Auto-scroll to bottom
  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [logs]);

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
      
      {/* Real-time logs display */}
      {logs.length > 0 && (
        <div 
          className="logs-container"
          style={{
            marginTop: 12,
            padding: 10,
            backgroundColor: "#1e1e1e",
            borderRadius: 6,
            maxHeight: 200,
            overflowY: "auto",
            fontFamily: "monospace",
            fontSize: 12,
            lineHeight: 1.4,
          }}
        >
          <div style={{ color: "#888", marginBottom: 6, fontWeight: "bold" }}>
            📋 Processing Logs:
          </div>
          {logs.map((log, index) => (
            <div 
              key={index} 
              style={{ 
                color: log.includes("[error]") ? "#ff6b6b" : 
                       log.includes("[whisper]") ? "#69db7c" : 
                       log.includes("[ffmpeg]") ? "#74c0fc" : 
                       log.includes("[argos]") ? "#ffd43b" : "#adb5bd",
                whiteSpace: "pre-wrap",
                wordBreak: "break-all",
              }}
            >
              {log}
            </div>
          ))}
          <div ref={logsEndRef} />
        </div>
      )}
    </div>
  );
}

