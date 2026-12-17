"use client";

import React from "react";
import { CheckCircle, Scale } from "lucide-react";
import type { BreakdownsApiResponse, SummaryApiResponse } from "../../types/intelligence";

interface MethodologyPanelProps {
  summaryData: SummaryApiResponse;
  breakdowns: BreakdownsApiResponse;
}

export default function MethodologyPanel({ summaryData, breakdowns }: MethodologyPanelProps) {
  const { metadata, validation_metrics: vm } = summaryData;
  const bc = breakdowns.baseline_comparison;
  const rs = breakdowns.ranking_stability;

  const rows = [
    { label: "Approved Track", value: metadata.approved_track },
    { label: "Method Name", value: "Deterministic multi-level comparative aggregation (mean, median, 10%-trimmed mean, dispersion, baseline gap)" },
    { label: "Canonical Source", value: "Approved canonical snapshot (served strictly via validated Post #3 JSON outputs)" },
    { label: "Baseline Method", value: breakdowns.baseline.baseline_method },
    {
      label: "Baseline Comparison",
      value: `Global record-weighted mean ${bc.baseline_global_mean_pm25.toFixed(2)} ug_m3 (median ${bc.baseline_global_median_pm25.toFixed(2)}) vs equal-weighted country mean ${bc.equal_weighted_14_country_mean_pm25.toFixed(2)} ug_m3 (delta ${bc.weighted_vs_equal_country_mean_delta >= 0 ? "+" : ""}${bc.weighted_vs_equal_country_mean_delta.toFixed(2)})`,
    },
    {
      label: "Validation Metrics",
      value: `${vm.validation_result} · ${vm.independent_recalculation_mismatches.length} recalculation mismatches · ${vm.narrative_consistency_errors.length} narrative errors · ${vm.contract_schema_errors.length} schema errors`,
    },
    {
      label: "Ranking Stability",
      value: `Spearman mean vs median = ${rs.spearman_mean_vs_median_rank} (max rank shift ${rs.max_country_rank_shift_mean_vs_median}) · mean vs 10% trimmed = ${rs.spearman_mean_vs_trimmed_mean_rank}`,
    },
    {
      label: "Minimum Group Size",
      value: `Threshold >= ${vm.min_group_size_threshold} (${vm.min_group_size_check}; min country n=${vm.observed_min_country_group_size}, min city n=${vm.observed_min_city_group_size})`,
    },
    { label: "Versions & Rule", value: `data v${metadata.data_version} · method v${metadata.method_version} · ${metadata.freshness_rule}` },
  ];

  return (
    <section
      aria-labelledby="di-methodology-heading"
      data-testid="methodology-panel"
      className="bg-[#0B1117] border border-[#1F2937] rounded-xl p-5 space-y-4"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Scale className="w-4 h-4 text-cyan-400" aria-hidden="true" />
          <h3 id="di-methodology-heading" className="text-sm font-mono uppercase tracking-wider text-cyan-300">
            Methodology &amp; Validation Traceability
          </h3>
        </div>
        <span className="inline-flex items-center gap-1 text-[11px] font-mono text-emerald-300">
          <CheckCircle className="w-3.5 h-3.5" aria-hidden="true" />
          No frontend recalculation
        </span>
      </div>

      <dl className="divide-y divide-[#1F2937] border border-[#1F2937] rounded-lg overflow-hidden text-xs">
        {rows.map((row) => (
          <div key={row.label} className="grid grid-cols-1 sm:grid-cols-3 bg-[#0f172a]/50">
            <dt className="px-3.5 py-2.5 font-mono text-slate-400 sm:border-r border-[#1F2937]">
              {row.label}
            </dt>
            <dd className="px-3.5 py-2.5 text-slate-100 sm:col-span-2 leading-relaxed">{row.value}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}
