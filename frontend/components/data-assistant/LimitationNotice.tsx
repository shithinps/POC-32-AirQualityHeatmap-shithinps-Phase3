"use client";

import React from "react";
import { AlertTriangle } from "lucide-react";

interface LimitationNoticeProps {
  limitation: string;
  isStale?: boolean;
  staleReasons?: string[];
}

export default function LimitationNotice({ limitation, isStale = false, staleReasons = [] }: LimitationNoticeProps) {
  return (
    <div
      data-testid="assistant-limitation"
      className="rounded-lg bg-amber-500/10 border border-amber-500/35 p-3 text-xs text-amber-100 space-y-1.5"
    >
      <div className="flex items-start gap-2">
        <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" aria-hidden="true" />
        <div className="space-y-1 min-w-0">
          <span className="font-mono text-[10px] uppercase tracking-wider text-amber-300 block">
            Synthetic Data &amp; Scope Limitation
          </span>
          <p className="leading-relaxed break-words">{limitation}</p>
        </div>
      </div>

      {isStale && staleReasons.length > 0 && (
        <div className="pt-1.5 border-t border-amber-500/30 text-[11px] text-amber-200">
          <strong className="font-mono uppercase text-amber-300 mr-1">Version / Freshness Warning:</strong>
          {staleReasons.join("; ")}
        </div>
      )}
    </div>
  );
}
