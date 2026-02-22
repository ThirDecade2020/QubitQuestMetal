import { useEffect, useMemo, useState } from "react";

const apiBase = import.meta.env.PROD
  ? (import.meta.env.VITE_API_BASE_URL || "")
  : "/api";

export default function App() {
  const [ibmToken, setIbmToken] = useState("");
  const [selectedAlgo, setSelectedAlgo] = useState("Bell Pair (IBM)");

  const [qasm, setQasm] = useState("Loading…");
  const [status, setStatus] = useState("Not started");
  const [error, setError] = useState("");

  const [runResult, setRunResult] = useState(null);

  const algoButtons = useMemo(
    () => [{ id: "bell", label: "Bell Pair (IBM)" }],
    []
  );

  useEffect(() => {
    fetch(`${apiBase}/bell/circuit`)
      .then((r) => r.json())
      .then((d) => setQasm(d.qasm))
      .catch(() => setQasm("Failed to load circuit"));
  }, []);

  async function runBell() {
    setError("");
    setRunResult(null);

    if (!ibmToken.trim()) {
      setError("Please paste your IBM token first.");
      return;
    }

    setStatus("Submitting to IBM hardware…");

    try {
      const res = await fetch(`${apiBase}/bell/run`, {
        method: "POST",
        headers: {
          "X-IBM-Token": ibmToken.trim(),
        },
      });

      const data = await res.json();

      if (!res.ok) {
        setStatus("Error");
        setError(data?.detail ? String(data.detail) : "Unknown error");
        return;
      }

      setRunResult(data);
      setStatus("Complete");
    } catch (e) {
      setStatus("Error");
      setError(String(e));
    }
  }

  return (
    <div style={{ display: "flex", height: "100vh", fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, Arial" }}>
      <div style={{ width: 260, borderRight: "1px solid #e5e7eb", padding: 16 }}>
        <div style={{ fontWeight: 700, fontSize: 18, marginBottom: 12 }}>Qubit Quest Metal</div>

        <div style={{ fontSize: 12, color: "#6b7280", marginBottom: 8 }}>Algorithms</div>
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {algoButtons.map((a) => (
            <button
              key={a.id}
              onClick={() => setSelectedAlgo(a.label)}
              style={{
                textAlign: "left",
                padding: "10px 12px",
                borderRadius: 10,
                border: "1px solid #e5e7eb",
                background: selectedAlgo === a.label ? "#111827" : "white",
                color: selectedAlgo === a.label ? "white" : "#111827",
                cursor: "pointer",
                fontWeight: 600,
              }}
            >
              {a.label}
            </button>
          ))}
        </div>

        <div style={{ marginTop: 18 }}>
          <div style={{ fontSize: 12, color: "#6b7280", marginBottom: 8 }}>IBM Token (demo)</div>
          <input
            type="password"
            value={ibmToken}
            onChange={(e) => setIbmToken(e.target.value)}
            placeholder="Paste IBM token here"
            style={{
              width: "100%",
              padding: "10px 12px",
              borderRadius: 10,
              border: "1px solid #e5e7eb",
              outline: "none",
            }}
          />
          <div style={{ fontSize: 11, color: "#6b7280", marginTop: 8 }}>
            Token is held in memory only.
          </div>
        </div>

        <div style={{ marginTop: 14 }}>
          <button
            onClick={runBell}
            style={{
              width: "100%",
              padding: "10px 12px",
              borderRadius: 10,
              border: "1px solid #111827",
              background: "#111827",
              color: "white",
              cursor: "pointer",
              fontWeight: 700,
            }}
          >
            Run on IBM (ibm_fez)
          </button>
          {error ? (
            <div style={{ marginTop: 10, fontSize: 12, color: "#ef4444", whiteSpace: "pre-wrap" }}>
              {error}
            </div>
          ) : null}
        </div>
      </div>

      <div style={{ flex: 1, padding: 20 }}>
        <div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between" }}>
          <div>
            <div style={{ fontSize: 22, fontWeight: 800 }}>{selectedAlgo}</div>
            <div style={{ color: "#6b7280", marginTop: 4 }}>
              IBM Quantum • Superconducting (Transmon) • Backend: ibm_fez
            </div>
          </div>
        </div>

        <div style={{ marginTop: 18, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
          <Card title="Run Status">
            <div style={{ fontWeight: 700 }}>{status}</div>
            {runResult?.shots_returned != null ? (
              <div style={{ marginTop: 8, color: "#6b7280" }}>
                Shots: {runResult.shots_returned}/{runResult.shots_requested}
              </div>
            ) : null}
          </Card>

          <Card title="Key Metrics">
            {runResult ? (
              <div style={{ display: "grid", gap: 8 }}>
                <MetricRow label="Bell Fidelity (P00+P11)" value={runResult.bell_fidelity?.toFixed?.(4) ?? String(runResult.bell_fidelity)} />
                <MetricRow
                  label="Logical gates (total / 2q)"
                  value={`${runResult.logical_gate_counts.total_gates} / ${runResult.logical_gate_counts.two_qubit_gates}`}
                />
                <MetricRow
                  label="Transpiled gates (total / 2q)"
                  value={`${runResult.transpiled_gate_counts.total_gates} / ${runResult.transpiled_gate_counts.two_qubit_gates}`}
                />
                <MetricRow label="Cost estimate" value={`$${runResult.cost_estimate?.estimated_cost ?? 0.0} (${runResult.cost_estimate?.model ?? "n/a"})`} />
              </div>
            ) : (
              "—"
            )}
          </Card>

          <Card title="Output Distribution">
            {runResult?.probs ? <Histogram probs={runResult.probs} /> : "—"}
          </Card>

          <Card title="Circuit (OpenQASM)">
            <pre style={{ fontSize: 12, whiteSpace: "pre-wrap" }}>{qasm}</pre>
          </Card>
        </div>
      </div>
    </div>
  );
}

function Card({ title, children }) {
  return (
    <div style={{ border: "1px solid #e5e7eb", borderRadius: 14, padding: 14, minHeight: 140 }}>
      <div style={{ fontSize: 12, color: "#6b7280", marginBottom: 10 }}>{title}</div>
      <div style={{ fontSize: 14 }}>{children}</div>
    </div>
  );
}

function MetricRow({ label, value }) {
  return (
    <div style={{ display: "flex", justifyContent: "space-between", gap: 12 }}>
      <div style={{ color: "#6b7280" }}>{label}</div>
      <div style={{ fontWeight: 800 }}>{value}</div>
    </div>
  );
}

function Histogram({ probs }) {
  const entries = Object.entries(probs)
    .map(([k, v]) => [k, Number(v)])
    .sort((a, b) => b[1] - a[1]);

  const max = entries.length ? entries[0][1] : 1;

  return (
    <div style={{ display: "grid", gap: 10 }}>
      {entries.map(([bitstring, p]) => {
        const w = Math.max(2, Math.round((p / max) * 220));
        return (
          <div key={bitstring} style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div style={{ width: 28, fontWeight: 800 }}>{bitstring}</div>
            <div style={{ height: 10, width: w, borderRadius: 999, background: "#111827" }} />
            <div style={{ color: "#6b7280", fontVariantNumeric: "tabular-nums" }}>{p.toFixed(4)}</div>
          </div>
        );
      })}
      <div style={{ marginTop: 6, fontSize: 12, color: "#6b7280" }}>
        (Bars are relative to the max probability)
      </div>
    </div>
  );
}
