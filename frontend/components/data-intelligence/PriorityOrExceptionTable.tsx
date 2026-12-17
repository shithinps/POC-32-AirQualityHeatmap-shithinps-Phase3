"use client";

import React from "react";
import { ChevronLeft, ChevronRight, ExternalLink, SearchX } from "lucide-react";
import type {
  IntelligenceQueryFilters,
  IntelligenceResult,
  PaginationMeta,
} from "../../types/intelligence";
import { formatLabel, formatUnit } from "../../types/intelligence";

interface PriorityOrExceptionTableProps {
  items: IntelligenceResult[];
  pagination: PaginationMeta;
  filters: IntelligenceQueryFilters;
  loading: boolean;
  error: string | null;
  onPageChange: (nextPage: number) => void;
  onSelectResult: (resultId: string) => void;
  onClearFilters: () => void;
  onRetry: () => void;
}

export default function PriorityOrExceptionTable({
  items,
  pagination,
  filters,
  loading,
  error,
  onPageChange,
  onSelectResult,
  onClearFilters,
  onRetry,
}: PriorityOrExceptionTableProps) {
  const activeSummary = [
    filters.search.trim() ? `search="${filters.search.trim()}"` : null,
    filters.metric_name ? `metric=${filters.metric_name}` : null,
    filters.result_category ? `category=${filters.result_category}` : null,
    filters.quality_status ? `quality=${filters.quality_status}` : null,
  ]
    .filter(Boolean)
    .join(", ");

  if (loading) {
    return (
      <div className="space-y-2 py-4 animate-pulse" data-testid="results-loading">
        {[1, 2, 3, 4, 5].map((i) => (
          <div key={i} className="h-11 bg-[#161B22] rounded-lg border border-[#1F2937]" />
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div
        role="alert"
        data-testid="results-error"
        className="rounded-lg bg-rose-500/10 border border-rose-500/40 p-4 text-xs text-rose-200 flex flex-wrap items-center justify-between gap-3"
      >
        <div>
          <strong className="block font-mono uppercase text-rose-300">Results Query Failed</strong>
          <span>{error}</span>
        </div>
        <button
          type="button"
          onClick={onRetry}
          className="px-3 py-1.5 rounded bg-rose-500/20 border border-rose-500/40 text-rose-100 font-mono hover:bg-rose-500/30"
        >
          Retry
        </button>
      </div>
    );
  }

  if (items.length === 0) {
    return (
      <div
        data-testid="results-empty"
        className="rounded-lg bg-[#0f172a]/70 border border-dashed border-[#30363D] p-8 text-center space-y-3"
      >
        <SearchX className="w-8 h-8 text-slate-400 mx-auto" aria-hidden="true" />
        <h4 className="text-sm font-semibold text-white">No matching intelligence results</h4>
        <p className="text-xs text-slate-400">
          Active filters: <span className="font-mono text-slate-200">{activeSummary || "none"}</span>
        </p>
        <button
          type="button"
          onClick={onClearFilters}
          className="px-3 py-1.5 rounded-lg bg-[#161B22] border border-[#30363D] text-xs font-mono text-cyan-300 hover:bg-[#1F2937]"
        >
          Clear filters
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <div className="overflow-x-auto border border-[#1F2937] rounded-lg">
        <table data-testid="results-table" className="w-full text-left border-collapse text-xs">
          <thead className="bg-[#161B22] text-[10px] font-mono uppercase text-slate-400">
            <tr>
              <th className="px-3 py-2.5">ID</th>
              <th className="px-3 py-2.5">Rank</th>
              <th className="px-3 py-2.5">Group / Metric</th>
              <th className="px-3 py-2.5">Category</th>
              <th className="px-3 py-2.5 text-right">Value</th>
              <th className="px-3 py-2.5">Approved Finding</th>
              <th className="px-3 py-2.5">Quality</th>
              <th className="px-3 py-2.5">Versions</th>
              <th className="px-3 py-2.5 text-right">Evidence</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#1F2937]">
            {items.map((item) => (
              <tr key={item.result_id} className="hover:bg-[#161B22]/60 align-top">
                <td className="px-3 py-2.5 font-mono text-cyan-300 whitespace-nowrap">{item.result_id}</td>
                <td className="px-3 py-2.5 font-mono text-slate-300 whitespace-nowrap">
                  {item.priority_rank !== null ? `#${item.priority_rank}` : "—"}
                </td>
                <td className="px-3 py-2.5 font-mono text-slate-200 whitespace-nowrap">
                  <span className="block">{item.group_key || "—"}</span>
                  <span className="text-[10px] text-slate-400">{formatLabel(item.metric_name)}</span>
                </td>
                <td className="px-3 py-2.5 text-slate-300 whitespace-nowrap">
                  {formatLabel(item.result_category)}
                </td>
                <td className="px-3 py-2.5 text-right font-mono text-white whitespace-nowrap">
                  {item.result_value !== null ? item.result_value : "N/A"}
                  <span className="block text-[10px] text-slate-400">{formatUnit(item.result_unit)}</span>
                </td>
                <td className="px-3 py-2.5 text-slate-200 min-w-[240px] max-w-md leading-relaxed">
                  {item.finding}
                </td>
                <td className="px-3 py-2.5 whitespace-nowrap">
                  <span
                    className={`text-[10px] font-mono uppercase px-2 py-0.5 rounded border ${
                      item.quality_status === "validated"
                        ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/40"
                        : item.quality_status === "conditional"
                        ? "bg-amber-500/15 text-amber-300 border-amber-500/40"
                        : "bg-rose-500/15 text-rose-300 border-rose-500/40"
                    }`}
                  >
                    {item.quality_status}
                  </span>
                </td>
                <td className="px-3 py-2.5 font-mono text-[10px] text-slate-400 whitespace-nowrap">
                  d:{item.data_version}
                  <br />
                  m:{item.method_version}
                </td>
                <td className="px-3 py-2.5 text-right whitespace-nowrap">
                  <button
                    type="button"
                    data-testid={`inspect-${item.result_id}`}
                    onClick={() => onSelectResult(item.result_id)}
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-[#161B22] border border-[#30363D] text-[11px] font-mono text-cyan-300 hover:bg-[#1F2937] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400"
                  >
                    Inspect
                    <ExternalLink className="w-3 h-3" aria-hidden="true" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2 text-xs font-mono text-slate-400">
        <span>
          Page <strong className="text-white">{pagination.page}</strong> of{" "}
          <strong className="text-white">{Math.max(1, pagination.total_pages)}</strong> ·{" "}
          <strong className="text-white">{pagination.total_items}</strong> total matching results
        </span>
        <div className="flex items-center gap-2">
          <button
            type="button"
            disabled={pagination.page <= 1}
            onClick={() => onPageChange(pagination.page - 1)}
            className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-[#161B22] border border-[#30363D] text-slate-200 disabled:opacity-40 hover:bg-[#1F2937]"
          >
            <ChevronLeft className="w-3.5 h-3.5" aria-hidden="true" />
            Prev
          </button>
          <button
            type="button"
            disabled={pagination.page >= pagination.total_pages}
            onClick={() => onPageChange(pagination.page + 1)}
            className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-[#161B22] border border-[#30363D] text-slate-200 disabled:opacity-40 hover:bg-[#1F2937]"
          >
            Next
            <ChevronRight className="w-3.5 h-3.5" aria-hidden="true" />
          </button>
        </div>
      </div>
    </div>
  );
}
