"use client";

import React from "react";
import { ShieldAlert } from "lucide-react";
import type { IntelligenceMetadata, IntelligenceSummary } from "../../types/intelligence";
import DataFreshnessBadge from "./DataFreshnessBadge";

interface IntelligenceHeaderProps {
  metadata: IntelligenceMetadata;
  summary: IntelligenceSummary;
}

export default function IntelligenceHeader({ metadata, summary }: IntelligenceHeaderProps) {
  const qualityTone =
    metadata.quality_status === "validated"
      ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/40"
      : metadata.quality_status === "conditional"
      ? "bg-amber-500/15 text-amber-300 border-amber-500/40"
      : "bg-rose-500/15 text-rose-300 border-rose-500/40";

  return (
    <section
      aria-labelledby="di-page-title"
      className="bg-[#0B1117] border border-[#1F2937] rounded-xl p-5 sm:p-6 space-y-4"
    >
      <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-4">
        <div className="space-y-2 max-w-3xl">
          <div className="flex flex-wrap items-center gap-2 text-[11px] font-mono">
            <span className="px-2 py-0.5 rounded bg-cyan-500/15 text-cyan-300 border border-cyan-500/30">
              {metadata.approved_track}
            </span>
            <span className={`px-2 py-0.5 rounded border uppercase ${qualityTone}`}>
              Quality: {metadata.quality_status}
            </span>
            <span className="px-2 py-0.5 rounded bg-amber-500/10 text-amber-200 border border-amber-500/30 inline-flex items-center gap-1">
              <ShieldAlert className="w-3 h-3" aria-hidden="true" />
              Synthetic Snapshot Only
            </span>
          </div>
          <h2 id="di-page-title" className="text-xl sm:text-2xl font-semibold text-white tracking-tight">
            Air Quality Decision Intelligence Workspace
          </h2>
          <p className="text-sm text-slate-300 leading-relaxed">
            {summary.decision_to_be_supported}
          </p>
        </div>

        <DataFreshnessBadge metadata={metadata} />
      </div>

      <div className="pt-3 border-t border-[#1F2937] text-xs text-slate-400">
        <span className="font-mono uppercase text-slate-500 mr-2">Primary Analytical Question:</span>
        <span className="text-slate-200">{summary.primary_analytical_question}</span>
      </div>
    </section>
  );
}
