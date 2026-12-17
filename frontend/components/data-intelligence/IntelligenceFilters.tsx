"use client";

import React from "react";
import { Filter, Search, X } from "lucide-react";
import type { AvailableFilters, IntelligenceQueryFilters } from "../../types/intelligence";
import { formatLabel } from "../../types/intelligence";

interface IntelligenceFiltersProps {
  filters: IntelligenceQueryFilters;
  available: AvailableFilters;
  onChange: (next: IntelligenceQueryFilters) => void;
  onReset: () => void;
}

export default function IntelligenceFilters({
  filters,
  available,
  onChange,
  onReset,
}: IntelligenceFiltersProps) {
  const hasActiveFilter = Boolean(
    filters.metric_name || filters.result_category || filters.quality_status || filters.search.trim()
  );

  return (
    <div className="bg-[#0f172a]/70 border border-[#1F2937] rounded-lg p-3.5 space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-slate-300">
          <Filter className="w-3.5 h-3.5 text-cyan-400" aria-hidden="true" />
          Contract-Supported Filters
        </div>
        {hasActiveFilter && (
          <button
            type="button"
            onClick={onReset}
            className="inline-flex items-center gap-1 text-xs font-mono px-2.5 py-1 rounded bg-[#161B22] border border-[#30363D] text-slate-200 hover:bg-[#1F2937] transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400"
          >
            <X className="w-3 h-3" aria-hidden="true" />
            Clear filters
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-2.5">
        <div className="lg:col-span-2">
          <label htmlFor="di-search" className="block text-[10px] font-mono uppercase text-slate-400 mb-1">
            Search finding / group / ID
          </label>
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5" aria-hidden="true" />
            <input
              id="di-search"
              type="text"
              value={filters.search}
              onChange={(e) => onChange({ ...filters, search: e.target.value, page: 1 })}
              placeholder="e.g. egypt, new_delhi, RES-0001"
              className="w-full bg-[#0B1117] border border-[#30363D] rounded-lg pl-8 pr-3 py-1.5 text-xs text-slate-100 placeholder:text-slate-500 focus:outline-none focus:border-cyan-400"
            />
          </div>
        </div>

        <div>
          <label htmlFor="di-metric" className="block text-[10px] font-mono uppercase text-slate-400 mb-1">
            Metric
          </label>
          <select
            id="di-metric"
            value={filters.metric_name}
            onChange={(e) => onChange({ ...filters, metric_name: e.target.value, page: 1 })}
            className="w-full bg-[#0B1117] border border-[#30363D] rounded-lg px-2.5 py-1.5 text-xs text-slate-100 focus:outline-none focus:border-cyan-400"
          >
            <option value="">All metrics</option>
            {available.metric_names.map((m) => (
              <option key={m} value={m}>
                {formatLabel(m)}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="di-category" className="block text-[10px] font-mono uppercase text-slate-400 mb-1">
            Category
          </label>
          <select
            id="di-category"
            value={filters.result_category}
            onChange={(e) => onChange({ ...filters, result_category: e.target.value, page: 1 })}
            className="w-full bg-[#0B1117] border border-[#30363D] rounded-lg px-2.5 py-1.5 text-xs text-slate-100 focus:outline-none focus:border-cyan-400"
          >
            <option value="">All categories</option>
            {available.result_categories.map((c) => (
              <option key={c} value={c}>
                {formatLabel(c)}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="di-quality" className="block text-[10px] font-mono uppercase text-slate-400 mb-1">
            Quality status
          </label>
          <select
            id="di-quality"
            value={filters.quality_status}
            onChange={(e) => onChange({ ...filters, quality_status: e.target.value, page: 1 })}
            className="w-full bg-[#0B1117] border border-[#30363D] rounded-lg px-2.5 py-1.5 text-xs text-slate-100 focus:outline-none focus:border-cyan-400"
          >
            <option value="">All statuses</option>
            {available.quality_statuses.map((q) => (
              <option key={q} value={q}>
                {formatLabel(q)}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="di-sort" className="block text-[10px] font-mono uppercase text-slate-400 mb-1">
            Sort order
          </label>
          <div className="flex gap-1.5">
            <select
              id="di-sort"
              value={filters.sort_by}
              onChange={(e) =>
                onChange({
                  ...filters,
                  sort_by: e.target.value as IntelligenceQueryFilters["sort_by"],
                  page: 1,
                })
              }
              className="w-full bg-[#0B1117] border border-[#30363D] rounded-lg px-2 py-1.5 text-xs text-slate-100 focus:outline-none focus:border-cyan-400"
            >
              <option value="priority_rank">Rank</option>
              <option value="result_value">Value</option>
              <option value="result_id">Result ID</option>
              <option value="group_key">Group</option>
              <option value="metric_name">Metric</option>
              <option value="result_category">Category</option>
            </select>
            <button
              type="button"
              onClick={() =>
                onChange({
                  ...filters,
                  sort_order: filters.sort_order === "asc" ? "desc" : "asc",
                  page: 1,
                })
              }
              aria-label={`Toggle sort direction (currently ${filters.sort_order})`}
              className="px-2.5 py-1.5 rounded-lg bg-[#0B1117] border border-[#30363D] text-xs font-mono text-cyan-300 hover:bg-[#161B22] shrink-0"
            >
              {filters.sort_order.toUpperCase()}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
