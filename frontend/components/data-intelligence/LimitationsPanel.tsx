"use client";

import React from "react";
import { AlertTriangle, ShieldAlert } from "lucide-react";
import type { BreakdownsApiResponse, IntelligenceSummary } from "../../types/intelligence";

interface LimitationsPanelProps {
  summary: IntelligenceSummary;
  breakdowns: BreakdownsApiResponse;
}

export default function LimitationsPanel({ summary, breakdowns }: LimitationsPanelProps) {
  return (
    <section
      aria-labelledby="di-limitations-heading"
      data-testid="limitations-panel"
      className="bg-[#0B1117] border border-amber-500/30 rounded-xl p-5 space-y-4"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <ShieldAlert className="w-4 h-4 text-amber-400" aria-hidden="true" />
          <h3 id="di-limitations-heading" className="text-sm font-mono uppercase tracking-wider text-amber-300">
            Limitations, Weak Cases &amp; Unsupported Uses
          </h3>
        </div>
        <span className="text-[11px] font-mono text-amber-200/80">
          {breakdowns.weak_cases_reviewed_count} weak cases documented
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
        {summary.important_limitations.map((lim, idx) => (
          <div
            key={idx}
            className="rounded-lg bg-amber-500/5 border border-amber-500/25 p-3 text-xs text-amber-100 flex gap-2 items-start leading-relaxed"
          >
            <AlertTriangle className="w-3.5 h-3.5 text-amber-400 shrink-0 mt-0.5" aria-hidden="true" />
            <span>{lim}</span>
          </div>
        ))}
      </div>

      <div className="rounded-lg bg-rose-500/10 border border-rose-500/30 p-3 text-xs text-rose-100">
        <strong className="font-mono uppercase text-rose-300 mr-2">Unsupported Uses:</strong>
        Do not present these synthetic snapshot figures as live regulatory telemetry, clinical or public-health
        advisories, longitudinal trend forecasts, predictive models, or physical resource-allocation directives.
      </div>

      <div className="overflow-x-auto border border-[#1F2937] rounded-lg">
        <table className="w-full text-left border-collapse text-xs">
          <thead className="bg-[#161B22] text-[10px] font-mono uppercase text-slate-400">
            <tr>
              <th className="px-3 py-2">Case</th>
              <th className="px-3 py-2">Scope</th>
              <th className="px-3 py-2">Concern</th>
              <th className="px-3 py-2">Control / Limitation</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#1F2937]">
            {breakdowns.weak_cases.map((wc) => (
              <tr key={wc.case_id} className="hover:bg-[#161B22]/60 align-top">
                <td className="px-3 py-2 font-mono text-amber-300 whitespace-nowrap">{wc.case_id}</td>
                <td className="px-3 py-2 text-slate-200 min-w-[180px]">{wc.record_or_group}</td>
                <td className="px-3 py-2 text-slate-300 min-w-[220px]">{wc.concern}</td>
                <td className="px-3 py-2 text-slate-400 min-w-[220px]">{wc.action_or_limitation}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
