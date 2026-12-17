"use client";

import React from "react";
import { AlertTriangle, CheckCircle, Info, Loader, ShieldX } from "lucide-react";
import type { AssistantUIState } from "../../types/assistant";

interface AssistantStatusProps {
  state: AssistantUIState;
  dataVersion?: string | null;
  methodVersion?: string | null;
}

const STATE_CONFIG: Record<
  AssistantUIState,
  { label: string; badgeClass: string; detail: string; icon: "info" | "loader" | "ok" | "warn" | "unsafe" }
> = {
  ready: {
    label: "Ready",
    badgeClass: "bg-cyan-500/15 text-cyan-300 border-cyan-500/40",
    detail: "Choose an approved question or ask within Track A scope.",
    icon: "info",
  },
  thinking: {
    label: "Validating",
    badgeClass: "bg-blue-500/15 text-blue-300 border-blue-500/40",
    detail: "Running scope guard, deterministic query, and evidence validation...",
    icon: "loader",
  },
  answered: {
    label: "Answered",
    badgeClass: "bg-emerald-500/15 text-emerald-300 border-emerald-500/40",
    detail: "Grounded strictly in approved Track A evidence.",
    icon: "ok",
  },
  missing_parameter: {
    label: "Needs Detail",
    badgeClass: "bg-amber-500/15 text-amber-300 border-amber-500/40",
    detail: "A required parameter is missing for this lookup.",
    icon: "warn",
  },
  ambiguous: {
    label: "Clarify",
    badgeClass: "bg-amber-500/15 text-amber-300 border-amber-500/40",
    detail: "Select one of the bounded interpretations below.",
    icon: "warn",
  },
  unsupported: {
    label: "Out of Scope",
    badgeClass: "bg-slate-500/20 text-slate-200 border-slate-500/40",
    detail: "Outside the approved comparative benchmark scope.",
    icon: "info",
  },
  unsafe: {
    label: "Blocked (Unsafe)",
    badgeClass: "bg-rose-500/15 text-rose-300 border-rose-500/40",
    detail: "Safety guard rejected the request; retrieval was not executed.",
    icon: "unsafe",
  },
  unavailable: {
    label: "Unavailable",
    badgeClass: "bg-amber-500/15 text-amber-300 border-amber-500/40",
    detail: "Approved data does not contain the requested record or field.",
    icon: "warn",
  },
  error: {
    label: "Error",
    badgeClass: "bg-rose-500/15 text-rose-300 border-rose-500/40",
    detail: "Failed safely without generating a fallback answer.",
    icon: "unsafe",
  },
};

export default function AssistantStatus({ state, dataVersion, methodVersion }: AssistantStatusProps) {
  const cfg = STATE_CONFIG[state];

  return (
    <div
      role="status"
      aria-live="polite"
      data-testid="assistant-status"
      className="flex flex-wrap items-center justify-between gap-2 text-xs bg-[#0f172a]/70 border border-[#1F2937] rounded-lg px-3 py-2"
    >
      <div className="flex items-center gap-2 min-w-0">
        <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded border font-mono text-[11px] uppercase shrink-0 ${cfg.badgeClass}`}>
          {cfg.icon === "loader" && <Loader className="w-3 h-3 animate-spin" aria-hidden="true" />}
          {cfg.icon === "ok" && <CheckCircle className="w-3 h-3" aria-hidden="true" />}
          {cfg.icon === "warn" && <AlertTriangle className="w-3 h-3" aria-hidden="true" />}
          {cfg.icon === "unsafe" && <ShieldX className="w-3 h-3" aria-hidden="true" />}
          {cfg.icon === "info" && <Info className="w-3 h-3" aria-hidden="true" />}
          {cfg.label}
        </span>
        <span className="text-slate-300 break-words">{cfg.detail}</span>
      </div>

      <span className="font-mono text-[10px] text-slate-400 shrink-0">
        Mode A · Deterministic · data v{dataVersion || "—"} · method v{methodVersion || "—"}
      </span>
    </div>
  );
}
