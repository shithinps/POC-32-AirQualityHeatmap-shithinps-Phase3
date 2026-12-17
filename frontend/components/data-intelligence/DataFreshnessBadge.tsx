"use client";

import React from "react";
import { AlertTriangle, CheckCircle, Clock } from "lucide-react";
import type { IntelligenceMetadata } from "../../types/intelligence";
import { formatTimestamp } from "../../types/intelligence";

interface DataFreshnessBadgeProps {
  metadata: IntelligenceMetadata;
}

export default function DataFreshnessBadge({ metadata }: DataFreshnessBadgeProps) {
  const isStale = metadata.is_stale;

  return (
    <div
      data-testid="freshness-badge"
      className={`rounded-lg border px-3 py-2 text-xs font-mono flex flex-wrap items-center gap-x-4 gap-y-1 ${
        isStale
          ? "bg-amber-500/10 border-amber-500/40 text-amber-200"
          : "bg-[#0f172a] border-[#1f2937] text-slate-300"
      }`}
    >
      <span className="inline-flex items-center gap-1.5 font-semibold">
        {isStale ? (
          <AlertTriangle className="w-3.5 h-3.5 text-amber-400" aria-hidden="true" />
        ) : (
          <CheckCircle className="w-3.5 h-3.5 text-emerald-400" aria-hidden="true" />
        )}
        {isStale ? "STALE / MISMATCH" : "CURRENT"}
      </span>
      <span className="text-slate-400">
        data: <strong className="text-slate-100">v{metadata.data_version}</strong>
      </span>
      <span className="text-slate-400">
        method: <strong className="text-slate-100">v{metadata.method_version}</strong>
      </span>
      <span className="inline-flex items-center gap-1 text-slate-400">
        <Clock className="w-3 h-3" aria-hidden="true" />
        {formatTimestamp(metadata.generated_at)}
      </span>
      <span className="text-slate-400">
        source: <strong className="text-slate-200">Post #3 validated JSON</strong>
      </span>
    </div>
  );
}
