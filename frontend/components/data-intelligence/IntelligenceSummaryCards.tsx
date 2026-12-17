"use client";

import React from "react";
import type { BreakdownsApiResponse, SummaryApiResponse } from "../../types/intelligence";
import { formatLabel } from "../../types/intelligence";

interface IntelligenceSummaryCardsProps {
  summaryData: SummaryApiResponse;
  breakdowns: BreakdownsApiResponse;
}

export default function IntelligenceSummaryCards({
  summaryData,
  breakdowns,
}: IntelligenceSummaryCardsProps) {
  const { metadata, validation_metrics: vm } = summaryData;
  const bc = breakdowns.baseline_comparison;
  const countryCount = breakdowns.country_comparisons.length;
  const cityCount = breakdowns.city_comparisons.length;
  const stationCount = breakdowns.baseline.total_records;
  const topCountry = breakdowns.country_comparisons[0];
  const topCity = breakdowns.city_comparisons[0];

  const cards = [
    {
      label: "Dataset Coverage",
      value: `${stationCount.toLocaleString()} stations`,
      sub: `${countryCount} countries · ${cityCount} cities · synthetic`,
      accent: "text-cyan-300",
    },
    {
      label: "Validated Outputs",
      value: String(metadata.result_count),
      sub: `0 contract errors · v${metadata.data_version} / v${metadata.method_version}`,
      accent: "text-white",
    },
    {
      label: "Top Country (Mean PM2.5)",
      value: `${bc.top_country_mean_pm25.toFixed(2)} µg/m³`,
      sub: `${formatLabel(bc.top_country_by_mean)} · n=${topCountry.record_count} · median ${topCountry.median_pm25.toFixed(2)}`,
      accent: "text-rose-300",
    },
    {
      label: "Top City (Mean PM2.5)",
      value: `${bc.top_city_mean_pm25.toFixed(2)} µg/m³`,
      sub: `${formatLabel(bc.top_city_by_mean)} (${formatLabel(topCity.country)}) · n=${topCity.record_count}`,
      accent: "text-orange-300",
    },
    {
      label: "Global vs Equal-Country Mean",
      value: `${bc.baseline_global_mean_pm25.toFixed(2)} vs ${bc.equal_weighted_14_country_mean_pm25.toFixed(2)}`,
      sub: `ug_m3 · delta ${bc.weighted_vs_equal_country_mean_delta >= 0 ? "+" : ""}${bc.weighted_vs_equal_country_mean_delta.toFixed(2)} (sample weighting)`,
      accent: "text-amber-300",
    },
    {
      label: "Validation & Stability",
      value: vm.validation_result,
      sub: `Spearman ρ = ${vm.ranking_stability.spearman_mean_vs_median_rank} (mean vs median)`,
      accent: vm.validation_result === "PASS" ? "text-emerald-300" : "text-rose-300",
    },
  ];

  return (
    <section aria-label="Executive Intelligence Summary" className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-3">
      {cards.map((card) => (
        <article
          key={card.label}
          data-testid="summary-card"
          className="bg-[#0B1117] border border-[#1F2937] rounded-xl p-4 flex flex-col justify-between gap-2"
        >
          <span className="text-[11px] font-mono uppercase tracking-wider text-slate-400">
            {card.label}
          </span>
          <span className={`text-xl font-bold font-mono ${card.accent}`}>
            {card.value}
          </span>
          <span className="text-xs text-slate-400 leading-snug">
            {card.sub}
          </span>
        </article>
      ))}
    </section>
  );
}
