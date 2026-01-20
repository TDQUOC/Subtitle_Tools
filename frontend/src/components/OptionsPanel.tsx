import type { LanguageOption, TranslatePair } from "../api";

export type Options = {
  language_mode: "auto" | "manual";
  language_code: string;
  translate: boolean;
  target_language_code: string;
  model_size: "tiny" | "base" | "small" | "medium" | "large-v3";
  device: "cpu" | "cuda";
  compute_type: "int8" | "int8_float16" | "float16" | "float32";
};

type Props = {
  languages: LanguageOption[];
  translatePairs: TranslatePair[];
  translatePairsMessage?: string;
  value: Options;
  onChange: (next: Options) => void;
};

function uniq<T>(items: T[]): T[] {
  return Array.from(new Set(items));
}

export function OptionsPanel({
  languages,
  translatePairs,
  translatePairsMessage,
  value,
  onChange,
}: Props) {
  const targetOptions = (() => {
    if (!translatePairs.length) return [];
    if (value.language_mode === "manual" && value.language_code) {
      const filtered = translatePairs.filter((p) => p.from_code === value.language_code);
      return uniq(filtered.map((p) => p.to_code)).sort();
    }
    return uniq(translatePairs.map((p) => p.to_code)).sort();
  })();

  const computeTypeOptions =
    value.device === "cpu"
      ? (["int8", "float32"] as const)
      : (["float16", "int8_float16", "int8", "float32"] as const);

  return (
    <div className="card">
      <h2 style={{ marginTop: 0 }}>2) Options</h2>

      <div className="row">
        <div>
          <label>Language</label>
          <select
            value={value.language_mode}
            onChange={(e) =>
              onChange({
                ...value,
                language_mode: e.target.value as Options["language_mode"],
              })
            }
          >
            <option value="auto">Auto-detect</option>
            <option value="manual">Manual select</option>
          </select>
        </div>

        <div>
          <label>Manual language</label>
          <select
            disabled={value.language_mode !== "manual"}
            value={value.language_code}
            onChange={(e) => onChange({ ...value, language_code: e.target.value })}
          >
            <option value="">Select…</option>
            {languages.map((l) => (
              <option key={l.code} value={l.code}>
                {l.name} ({l.code})
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="row" style={{ marginTop: 12 }}>
        <div>
          <label>Model size</label>
          <select
            value={value.model_size}
            onChange={(e) =>
              onChange({ ...value, model_size: e.target.value as Options["model_size"] })
            }
          >
            <option value="tiny">tiny</option>
            <option value="base">base</option>
            <option value="small">small</option>
            <option value="medium">medium</option>
            <option value="large-v3">large-v3</option>
          </select>
        </div>

        <div>
          <label>Device</label>
          <select
            value={value.device}
            onChange={(e) => {
              const device = e.target.value as Options["device"];
              onChange({
                ...value,
                device,
                compute_type: device === "cpu" ? "int8" : "float16",
              });
            }}
          >
            <option value="cpu">cpu</option>
            <option value="cuda">cuda</option>
          </select>
        </div>
      </div>

      <div className="row" style={{ marginTop: 12 }}>
        <div>
          <label>Compute type</label>
          <select
            value={value.compute_type}
            onChange={(e) =>
              onChange({ ...value, compute_type: e.target.value as Options["compute_type"] })
            }
          >
            {computeTypeOptions.map((ct) => (
              <option key={ct} value={ct}>
                {ct}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label>Translate</label>
          <select
            value={value.translate ? "true" : "false"}
            onChange={(e) => onChange({ ...value, translate: e.target.value === "true" })}
          >
            <option value="false">Off</option>
            <option value="true">On (Argos)</option>
          </select>
        </div>
      </div>

      {value.translate ? (
        <div style={{ marginTop: 12 }}>
          <label>Target language</label>
          <select
            value={value.target_language_code}
            onChange={(e) => onChange({ ...value, target_language_code: e.target.value })}
            disabled={!targetOptions.length}
          >
            <option value="">Select…</option>
            {targetOptions.map((code) => (
              <option key={code} value={code}>
                {code}
              </option>
            ))}
          </select>
          {translatePairsMessage ? <p className="muted">{translatePairsMessage}</p> : null}
          {!translatePairs.length ? (
            <p className="muted" style={{ marginBottom: 0 }}>
              No Argos pairs detected. Install a translation model to enable this.
            </p>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}

