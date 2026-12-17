"use client";

import React, { useEffect } from "react";
import { AlertTriangle, X } from "lucide-react";
import type { IntelligenceResult } from "../../types/intelligence";
import { formatLabel, formatTimestamp, formatUnit } from "../../types/intelligence";

interface EvidencePanelProps {
  result: IntelligenceResult | null;
  loading: boolean;
  error: string | null;
  onClose: () => void;
}

export default function EvidencePanel({ result, loading, error, onClose }: EvidencePanelProps) {
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [onClose]);

  if (!result && !loading && !error) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="evidence-panel-title"
      className="fixed inset-0 z-50 bg-black/75 backdrop-blur-sm flex items-center justify-end p-0 sm:p-4"
      onClick={onClose}
    >
      <div
        data-testid="evidence-panel"
        className="w-full max-w-xl h-full sm:h-auto sm:max-h-[90vh] overflow-y-auto bg-[#0B1117] border border-[#30363D] sm:rounded-xl p-5 space-y-4 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-3 pb-3 border-b border-[#1F2937]">
          <div>
            <p className="text-[10px] font-mono uppercase tracking-widest text-cyan-400">
              Evidence &amp; Provenance Drawer
            </p>
            <h3 id="evidence-panel-title" className="text-base font-semibold text-white mt-0.5">
              {result ? result.result_id : "Loading finding..."}
            </h3>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close evidence panel"
            className="p-1.5 rounded bg-[#161B22] border border-[#30363D] text-slate-300 hover:text-white hover:bg-[#1F2937]"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {loading && (
          <div className="space-y-3 animate-pulse py-6">
            <div className="h-4 bg-[#1F2937] rounded w-3/4" />
            <div className="h-16 bg-[#1F2937] rounded" />
            <div className="h-24 bg-[#1F2937] rounded" />
          </div>
        )}

        {error && !loading && (
          <div className="rounded-lg bg-rose-500/10 border border-rose-500/40 p-4 text-xs text-rose-200">
            {error}
          </div>
        )}

        {result && !loading && (
          <div className="space-y-4 text-xs">
            <div className="flex flex-wrap items-center gap-2 font-mono">
              <span
                className={`px-2 py-0.5 rounded border uppercase ${
                  result.quality_status === "validated"
                    ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/40"
                    : result.quality_status === "conditional"
                    ? "bg-amber-500/15 text-amber-300 border-amber-500/40"
                    : "bg-rose-500/15 text-rose-300 border-rose-500/40"
                }`}
              >
                {result.quality_status}
              </span>
              <span className="px-2 py-0.5 rounded bg-[#161B22] border border-[#30363D] text-slate-300">
                data v{result.data_version}
              </span>
              <span className="px-2 py-0.5 rounded bg-[#161B22] border border-[#30363D] text-slate-300">
                method v{result.method_version}
              </span>
              {result.priority_rank !== null && (
                <span className="px-2 py-0.5 rounded bg-cyan-500/15 border border-cyan-500/30 text-cyan-300">
                  Rank #{result.priority_rank}
                </span>
              )}
            </div>

            {result.quality_status === "conditional" && (
              <div className="rounded-lg bg-amber-500/10 border border-amber-500/40 p-3 flex items-start gap-2 text-amber-200">
                <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" aria-hidden="true" />
                <span>Conditional quality output — interpret with the documented limitation below before drawing conclusions.</span>
              </div>
            )}

            <div className="rounded-lg bg-[#0f172a] border border-[#1F2937] p-3.5 space-y-1.5">
              <span className="text-[10px] font-mono uppercase text-slate-400 block">Approved Finding</span>
              <p className="text-sm text-white leading-relaxed">{result.finding}</p>
            </div>

            <div className="grid grid-cols-2 gap-2.5 font-mono">
              <div className="bg-[#161B22] border border-[#30363D] rounded-lg p-2.5">
                <span className="text-[10px] uppercase text-slate-400 block">Result Value</span>
                <span className="text-sm font-bold text-cyan-300">
                  {result.result_value !== null ? result.result_value : "N/A"}{" "}
                  <span className="text-[11px] font-normal text-slate-400">{formatUnit(result.result_unit)}</span>
                </span>
              </div>
              <div className="bg-[#161B22] border border-[#30363D] rounded-lg p-2.5">
                <span className="text-[10px] uppercase text-slate-400 block">Metric &amp; Category</span>
                <span className="text-slate-100 block truncate">{formatLabel(result.metric_name)}</span>
                <span className="text-[10px] text-slate-400 block truncate">{formatLabel(result.result_category)}</span>
              </div>
              <div className="bg-[#161B22] border border-[#30363D] rounded-lg p-2.5">
                <span className="text-[10px] uppercase text-slate-400 block">Group Key</span>
                <span className="text-slate-100 break-all">{result.group_key || "—"}</span>
              </div>
              <div className="bg-[#161B22] border border-[#30363D] rounded-lg p-2.5">
                <span className="text-[10px] uppercase text-slate-400 block">Record / Entity Ref</span>
                <span className="text-slate-100">
                  {result.record_id || "Aggregate"} {result.entity_id !== null ? `(#${result.entity_id})` : ""}
                </span>
              </div>
            </div>

            <div className="space-y-2">
              <h4 className="text-[11px] font-mono uppercase tracking-wider text-slate-300">
                Supporting Canonical Evidence ({result.evidence.length})
              </h4>
              <div className="border border-[#1F2937] rounded-lg overflow-hidden">
                <table className="w-full text-left border-collapse">
                  <thead className="bg-[#161B22] text-[10px] font-mono uppercase text-slate-400">
                    <tr>
                      <th className="px-3 py-2">Factor</th>
                      <th className="px-3 py-2">Value</th>
                      <th className="px-3 py-2">Context / Contribution</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#1F2937]">
                    {result.evidence.map((ev, idx) => (
                      <tr key={idx} className="bg-[#0B1117]">
                        <td className="px-3 py-2 font-mono text-slate-200">{formatLabel(ev.factor)}</td>
                        <td className="px-3 py-2 font-mono text-cyan-300">{String(ev.value ?? "N/A")}</td>
                        <td className="px-3 py-2 text-slate-400">
                          {ev.contribution !== undefined && ev.contribution !== null ? String(ev.contribution) : "—"}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="rounded-lg bg-amber-500/10 border border-amber-500/30 p-3 space-y-1">
              <span className="text-[10px] font-mono uppercase text-amber-300 block">Limitation</span>
              <p className="text-amber-100 leading-relaxed">{result.limitation}</p>
            </div>

            <div className="text-[11px] font-mono text-slate-400 flex flex-wrap justify-between gap-2 pt-2 border-t border-[#1F2937]">
              <span>Snapshot: {formatTimestamp(result.period_start)}</span>
              <span>Generated: {formatTimestamp(result.generated_at)}</span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
