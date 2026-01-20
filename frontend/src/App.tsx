import { useEffect, useMemo, useState } from "react";
import {
  createJob,
  getJob,
  listLanguages,
  listTranslatePairs,
  type Job,
  type LanguageOption,
  type TranslatePair,
  type WsJobMessage,
} from "./api";
import { UploadPanel } from "./components/UploadPanel";
import { OptionsPanel, type Options } from "./components/OptionsPanel";
import { ProgressPanel } from "./components/ProgressPanel";
import { ResultPanel } from "./components/ResultPanel";

const DEFAULT_OPTIONS: Options = {
  language_mode: "auto",
  language_code: "",
  translate: false,
  target_language_code: "",
  model_size: "small",
  device: "cpu",
  compute_type: "int8",
};

export default function App() {
  const [file, setFile] = useState<File | null>(null);
  const [options, setOptions] = useState<Options>(DEFAULT_OPTIONS);
  const [languages, setLanguages] = useState<LanguageOption[]>([]);
  const [translatePairs, setTranslatePairs] = useState<TranslatePair[]>([]);
  const [translatePairsMessage, setTranslatePairsMessage] = useState<string | undefined>();

  const [jobId, setJobId] = useState<string | null>(null);
  const [job, setJob] = useState<Job | null>(null);
  const [wsMessage, setWsMessage] = useState<WsJobMessage | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [starting, setStarting] = useState(false);

  useEffect(() => {
    listLanguages().then(setLanguages).catch((e) => setError(String(e)));
    listTranslatePairs()
      .then((data) => {
        setTranslatePairs(data.pairs || []);
        setTranslatePairsMessage(data.message);
      })
      .catch(() => {
        setTranslatePairs([]);
        setTranslatePairsMessage("Unable to load translation pairs");
      });
  }, []);

  useEffect(() => {
    if (!jobId) return;

    const proto = location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${proto}://${location.host}/ws/jobs/${jobId}`);

    ws.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data) as WsJobMessage;
        setWsMessage(msg);
      } catch {
        // ignore
      }
    };

    ws.onerror = () => {
      // polling fallback continues regardless
    };

    return () => ws.close();
  }, [jobId]);

  useEffect(() => {
    if (!jobId) return;

    let stopped = false;
    const tick = async () => {
      try {
        const j = await getJob(jobId);
        if (stopped) return;
        setJob(j);
        if (j.status === "succeeded" || j.status === "failed") {
          stopped = true;
        }
      } catch (e) {
        if (!stopped) setError(String(e));
      }
    };

    void tick();
    const id = window.setInterval(() => void tick(), 1500);
    return () => {
      stopped = true;
      window.clearInterval(id);
    };
  }, [jobId]);

  const canStart = useMemo(() => {
    if (!file) return false;
    if (starting) return false;
    if (job && job.status === "running") return false;
    if (options.language_mode === "manual" && !options.language_code) return false;
    if (options.translate && !options.target_language_code) return false;
    return true;
  }, [file, starting, job, options]);

  async function onStart() {
    if (!file) return;
    setError(null);
    setStarting(true);
    setWsMessage(null);
    setJob(null);

    try {
      const res = await createJob({
        file,
        language_mode: options.language_mode,
        language_code: options.language_code,
        translate: options.translate,
        target_language_code: options.target_language_code,
        model_size: options.model_size,
        device: options.device,
        compute_type: options.compute_type,
      });
      setJobId(res.job_id);
    } catch (e) {
      setError(String(e));
    } finally {
      setStarting(false);
    }
  }

  function onReset() {
    setJobId(null);
    setJob(null);
    setWsMessage(null);
    setError(null);
  }

  return (
    <div className="container">
      <h1 style={{ marginTop: 0 }}>SubtitlesTools</h1>
      <p className="muted" style={{ marginTop: 6 }}>
        Everything runs locally: ffmpeg → faster-whisper → (optional) Argos Translate → SRT.
      </p>

      {error ? (
        <div className="card">
          <p className="error" style={{ margin: 0 }}>
            {error}
          </p>
        </div>
      ) : null}

      <UploadPanel file={file} onFileChange={setFile} />
      <OptionsPanel
        languages={languages}
        translatePairs={translatePairs}
        translatePairsMessage={translatePairsMessage}
        value={options}
        onChange={setOptions}
      />

      <div className="card">
        <button disabled={!canStart} onClick={onStart}>
          {starting ? "Starting…" : "Start job"}
        </button>
        {jobId ? (
          <p className="muted" style={{ marginBottom: 0 }}>
            Job ID: {jobId}
          </p>
        ) : null}
      </div>

      {jobId ? <ProgressPanel job={job} wsMessage={wsMessage} /> : null}
      <ResultPanel job={job} onReset={onReset} />
    </div>
  );
}

