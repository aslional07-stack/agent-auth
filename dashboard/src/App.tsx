import { useCallback, useEffect, useState } from "react";
import { olayBasligi, tr } from "./i18n-tr";

type EventItem = {
  id: string;
  type: string;
  message: string;
  data: Record<string, unknown>;
  timestamp: string;
};

type DemoResult = {
  agent_id: string;
  policy_id: string;
  total_spent: number;
  steps: Array<{
    merchant: string;
    amount: number;
    verification_ms: number;
    transaction_id: string;
  }>;
};

const API = "/api/v1";

function useJuryMode() {
  if (window.location.pathname === "/juri" || window.location.pathname === "/juri/") {
    return true;
  }
  return new URLSearchParams(window.location.search).get("jury") === "1";
}

function formatTime(iso: string) {
  try {
    return new Date(iso).toLocaleString("tr-TR");
  } catch {
    return iso;
  }
}

export default function App() {
  const juryMode = useJuryMode();
  const [events, setEvents] = useState<EventItem[]>([]);
  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<DemoResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [avgMs, setAvgMs] = useState<number | null>(null);
  const [apiOk, setApiOk] = useState<boolean | null>(null);
  const [activeStep, setActiveStep] = useState(0);

  const fetchEvents = useCallback(async () => {
    const res = await fetch(`${API}/events?limit=50`);
    const data = await res.json();
    setEvents(data.events ?? []);
    const ms = (data.events ?? [])
      .map((e: EventItem) => e.data?.verification_ms)
      .filter((v: unknown) => typeof v === "number") as number[];
    if (ms.length) {
      setAvgMs(ms.reduce((a, b) => a + b, 0) / ms.length);
    }
  }, []);

  useEffect(() => {
    document.documentElement.lang = "tr";
    fetch("/health")
      .then((r) => setApiOk(r.ok))
      .catch(() => setApiOk(false));
  }, []);

  useEffect(() => {
    fetchEvents();
    const id = setInterval(fetchEvents, 1500);
    return () => clearInterval(id);
  }, [fetchEvents]);

  const runDemo = async () => {
    setRunning(true);
    setError(null);
    setResult(null);
    setActiveStep(0);
    try {
      if (apiOk === false) {
        throw new Error(tr.errorApiDown);
      }
      await fetch(`${API}/demo/reset`, { method: "POST" });
      setActiveStep(1);
      const res = await fetch(`${API}/demo/run-travel`, { method: "POST" });
      if (!res.ok) throw new Error(await res.text());
      const data: DemoResult = await res.json();
      setActiveStep(4);
      setResult(data);
      await fetchEvents();
    } catch (e) {
      setError(e instanceof Error ? e.message : tr.errorDemo);
    } finally {
      setRunning(false);
    }
  };

  const flowDone = Boolean(result);

  return (
    <div className={`app ${juryMode ? "jury-mode" : ""}`}>
      <header>
        <div className="brand">
          <h1>{tr.title}</h1>
          <p>{juryMode ? tr.subtitleJury : tr.subtitle}</p>
          <p
            className="api-status"
            data-ok={apiOk === true ? "yes" : apiOk === false ? "no" : "pending"}
          >
            {apiOk === true
              ? tr.apiConnected
              : apiOk === false
                ? tr.apiDisconnected
                : tr.apiChecking}
          </p>
        </div>
        <div className="actions">
          {!juryMode && (
            <button type="button" onClick={() => fetchEvents()}>
              {tr.btnRefresh}
            </button>
          )}
          <button
            type="button"
            className="primary"
            onClick={runDemo}
            disabled={running || apiOk === false}
          >
            {running ? tr.btnRunning : juryMode ? tr.btnDemoJury : tr.btnDemo}
          </button>
        </div>
      </header>

      {juryMode && (
        <aside className="jury-help">
          <strong>{tr.juryHelpTitle}</strong>
          <ul>
            {tr.juryHelpLines.map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>
        </aside>
      )}

      <div className="metrics">
        <div className="metric">
          <span>{tr.metricVerification}</span>
          <strong>{avgMs != null ? `${avgMs.toFixed(2)} ms` : "—"}</strong>
        </div>
        <div className="metric">
          <span>{tr.metricTotal}</span>
          <strong>{result ? `${result.total_spent.toLocaleString("tr-TR")} ₺` : "—"}</strong>
        </div>
        <div className="metric">
          <span>{tr.metricAgent}</span>
          <strong style={{ fontSize: "0.85rem" }}>{result?.agent_id ?? "—"}</strong>
        </div>
      </div>

      <div className="grid">
        <section className="panel">
          <h2>{tr.panelFlow}</h2>
          <div className="flow-steps">
            {tr.steps.map((label, i) => (
              <div
                key={label}
                className={`step ${flowDone || activeStep > i || (running && i <= activeStep) ? "done" : ""} ${
                  running && activeStep === i ? "active" : ""
                }`}
              >
                <span className="step-num">{i + 1}</span>
                <span>{label}</span>
              </div>
            ))}
          </div>
          {result && <div className="status-banner">{tr.successBanner(result.total_spent)}</div>}
          {error && <div className="status-banner error">{error}</div>}
        </section>

        <section className="panel">
          <h2>{tr.panelLog}</h2>
          <ul className="events">
            {events.length === 0 && (
              <li className="empty-log">Henüz olay yok. «Canlı Demo» butonuna basın.</li>
            )}
            {events.map((e) => (
              <li key={e.id} className={`type-${e.type}`}>
                <div className="event-type">{olayBasligi[e.type] ?? e.type}</div>
                <div className="event-msg">{e.message}</div>
                <div className="event-time">{formatTime(e.timestamp)}</div>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </div>
  );
}
