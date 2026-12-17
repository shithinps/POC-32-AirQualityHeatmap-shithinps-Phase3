"use client";

import React from "react";
import type { IntelligenceSummary } from "../../types/intelligence";
import { formatLabel } from "../../types/intelligence";

interface KeyFindingsPanelProps {
  summary: IntelligenceSummary;
}

export default function KeyFindingsPanel({ summary }: KeyFindingsPanelProps) {
  return (
    <section
      aria-labelledby="di-findings-heading"
      className="bg-[#0B1117] border border-[#1F2937] rounded-xl p-5 space-y-4"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 id="di-findings-heading" className="text-sm font-mono uppercase tracking-wider text-cyan-300">
          Approved Key Findings
        </h3>
        <span className="text-[11px] font-mono text-slate-400">
          Source: intelligence_summary.json (v{summary.data_version})
        </span>
      </div>

      <ul className="space-y-2.5">
        {summary.key_findings.map((finding, idx) => (
          <li
            key={idx}
            className="flex gap-3 items-start rounded-lg bg-[#0f172a]/70 border border-[#1F2937] p-3 text-xs sm:text-sm text-slate-200 leading-relaxed"
          >
            <span className="font-mono text-[11px] text-emerald-400 bg-emerald-500/10 border border-emerald-500/30 rounded px-1.5 py-0.5 shrink-0 mt-0.5">
              F{idx + 1}
            </span>
            <span>{finding}</span>
          </li>
        ))}
      </ul>

      {summary.priority_items.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
          {summary.priority_items.map((item) => (
            <div
              key={item.group_key}
              className="rounded-lg bg-[#161B22] border border-[#30363D] p-3.5 text-xs space-y-1"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="font-mono text-amber-300 font-semibold">
                  {formatLabel(item.group_key.replace(":", " · "))}
                </span>
                <span className="font-mono text-slate-400">
                  Rank #{item.rank} · n={item.record_count}
                </span>
              </div>
              <p className="text-lg font-bold font-mono text-white">
                {item.mean_pm25.toFixed(2)} µg/m³
              </p>
              <p className="text-slate-400">{item.reason}</p>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
