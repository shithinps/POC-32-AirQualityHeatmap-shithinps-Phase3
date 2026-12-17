"use client";

import React, { useMemo, useState } from "react";
import { AlertTriangle, BarChart3, Layers, MapPin } from "lucide-react";
import type { BreakdownsApiResponse } from "../../types/intelligence";
import { formatLabel } from "../../types/intelligence";

interface PrimaryIntelligenceViewProps {
  breakdowns: BreakdownsApiResponse;
}

type ViewTab = "countries" | "cities" | "aqi" | "stations";

function statusBadgeClass(status: string, present: boolean): string {
  if (!present) return "bg-amber-500/10 text-amber-300 border-amber-500/40";
  if (status === "good") return "bg-emerald-500/15 text-emerald-300 border-emerald-500/40";
  if (status === "moderate") return "bg-yellow-500/15 text-yellow-300 border-yellow-500/40";
  if (status === "unhealthy_for_sensitive_groups") return "bg-orange-500/15 text-orange-300 border-orange-500/40";
  if (status === "unhealthy") return "bg-rose-500/15 text-rose-300 border-rose-500/40";
  if (status === "very_unhealthy") return "bg-purple-500/15 text-purple-300 border-purple-500/40";
  return "bg-slate-500/15 text-slate-300 border-slate-500/40";
}

function statusBarClass(status: string): string {
  if (status === "good") return "bg-emerald-400";
  if (status === "moderate") return "bg-yellow-400";
  if (status === "unhealthy_for_sensitive_groups") return "bg-orange-400";
  if (status === "unhealthy") return "bg-rose-400";
  if (status === "very_unhealthy") return "bg-purple-400";
  return "bg-slate-600";
}

export default function PrimaryIntelligenceView({ breakdowns }: PrimaryIntelligenceViewProps) {
  const [activeTab, setActiveTab] = useState<ViewTab>("countries");
  const [cityCountryFilter, setCityCountryFilter] = useState<string>("");

  const globalMean = breakdowns.baseline.overall_mean_pm25;
  const equalCountryMean = breakdowns.baseline_comparison.equal_weighted_14_country_mean_pm25;
  const minThreshold = breakdowns.min_group_size_threshold;

  const maxCountryMean = useMemo(
    () => Math.max(...breakdowns.country_comparisons.map((r) => r.mean_pm25), globalMean, 1),
    [breakdowns.country_comparisons, globalMean]
  );

  const maxCityMean = useMemo(
    () => Math.max(...breakdowns.city_comparisons.map((r) => r.mean_pm25), globalMean, 1),
    [breakdowns.city_comparisons, globalMean]
  );

  const maxStatusShare = useMemo(
    () => Math.max(...breakdowns.status_comparisons.map((r) => r.share_pct), 1),
    [breakdowns.status_comparisons]
  );

  const cityCountries = useMemo(
    () => Array.from(new Set(breakdowns.city_comparisons.map((c) => c.country))).sort(),
    [breakdowns.city_comparisons]
  );

  const filteredCities = useMemo(() => {
    if (!cityCountryFilter) return breakdowns.city_comparisons;
    return breakdowns.city_comparisons.filter((c) => c.country === cityCountryFilter);
  }, [breakdowns.city_comparisons, cityCountryFilter]);

  const absentTiers = useMemo(
    () => breakdowns.status_comparisons.filter((s) => !s.present_in_snapshot || s.record_count === 0),
    [breakdowns.status_comparisons]
  );

  const globalLineCountryPct = Math.min(100, (globalMean / maxCountryMean) * 100);
  const globalLineCityPct = Math.min(100, (globalMean / maxCityMean) * 100);

  const tabs: { id: ViewTab; label: string; count: string; icon: React.ReactNode }[] = [
    {
      id: "countries",
      label: "Country Comparisons",
      count: String(breakdowns.country_comparisons.length),
      icon: <BarChart3 className="w-3.5 h-3.5" aria-hidden="true" />,
    },
    {
      id: "cities",
      label: "City Comparisons",
      count: String(breakdowns.city_comparisons.length),
      icon: <MapPin className="w-3.5 h-3.5" aria-hidden="true" />,
    },
    {
      id: "aqi",
      label: "AQI Tiers",
      count: `${breakdowns.status_comparisons.length - absentTiers.length}/${breakdowns.status_comparisons.length}`,
      icon: <Layers className="w-3.5 h-3.5" aria-hidden="true" />,
    },
    {
      id: "stations",
      label: "Station Extremes",
      count: String(breakdowns.top_stations.length + breakdowns.bottom_stations.length),
      icon: <AlertTriangle className="w-3.5 h-3.5" aria-hidden="true" />,
    },
  ];

  return (
    <section
      aria-labelledby="di-primary-view-heading"
      className="bg-[#0B1117] border border-[#1F2937] rounded-xl p-5 space-y-4"
    >
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        <div>
          <h3 id="di-primary-view-heading" className="text-sm font-mono uppercase tracking-wider text-cyan-300">
            Track A — Comparative Intelligence Views
          </h3>
          <p className="text-xs text-slate-400 mt-0.5">
            All metrics in <span className="font-mono text-slate-200">ug_m3</span> (µg/m³) · Record-weighted baseline{" "}
            <strong className="font-mono text-slate-200">{globalMean.toFixed(2)}</strong> vs equal-weighted country mean{" "}
            <strong className="font-mono text-slate-200">{equalCountryMean.toFixed(2)}</strong> · Min group size ≥{" "}
            <span className="font-mono text-slate-200">{minThreshold}</span> ({breakdowns.min_group_size_check})
          </p>
        </div>

        <div role="tablist" aria-label="Comparative breakdown views" className="flex flex-wrap gap-1.5">
          {tabs.map((tab) => {
            const active = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                role="tab"
                type="button"
                aria-selected={active}
                data-testid={`tab-${tab.id}`}
                onClick={() => setActiveTab(tab.id)}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border text-xs font-mono transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 ${
                  active
                    ? "bg-cyan-500/15 border-cyan-500/40 text-cyan-200"
                    : "bg-[#0f172a] border-[#1F2937] text-slate-300 hover:bg-[#161B22]"
                }`}
              >
                {tab.icon}
                <span>{tab.label}</span>
                <span className="text-[10px] px-1.5 py-0.5 rounded bg-black/30 text-slate-300">
                  {tab.count}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {activeTab === "countries" && (
        <div role="tabpanel" className="space-y-4">
          <div className="rounded-lg bg-[#0f172a]/60 border border-[#1F2937] p-3 text-xs text-slate-300 flex flex-wrap items-center justify-between gap-2">
            <span>
              <strong className="text-amber-300">Sampling-Weight Note:</strong>{" "}
              {formatLabel(breakdowns.baseline_comparison.largest_sample_country)} contributes{" "}
              <strong className="font-mono text-white">{breakdowns.baseline_comparison.largest_sample_country_n}</strong>{" "}
              stations ({breakdowns.baseline_comparison.largest_sample_share_pct}% of snapshot,{" "}
              {breakdowns.baseline_comparison.largest_sample_pm25_mass_share_pct}% of PM2.5 mass). Rankings use
              per-station mean &amp; median — never raw station totals.
            </span>
            <span className="font-mono text-[11px] text-slate-400">
              Dashed line = global mean ({globalMean.toFixed(2)} ug_m3)
            </span>
          </div>

          <div className="space-y-2">
            {breakdowns.country_comparisons.map((row) => {
              const barPct = Math.min(100, (row.mean_pm25 / maxCountryMean) * 100);
              const belowMin = row.record_count < minThreshold;
              const aboveGlobal = row.gap_vs_global_mean >= 0;
              return (
                <div
                  key={row.country}
                  className="grid grid-cols-12 items-center gap-2 text-xs bg-[#0f172a]/50 border border-[#1F2937] rounded-lg px-3 py-2"
                >
                  <div className="col-span-5 sm:col-span-3 flex items-center gap-2 min-w-0">
                    <span className="font-mono text-[11px] text-slate-400 w-6 shrink-0">#{row.mean_rank}</span>
                    <span className="font-medium text-slate-100 truncate">{formatLabel(row.country)}</span>
                    <span className="font-mono text-[10px] text-slate-400 shrink-0">n={row.record_count}</span>
                    {belowMin && (
                      <span className="text-[10px] px-1.5 rounded bg-amber-500/20 text-amber-300 border border-amber-500/40">
                        n&lt;{minThreshold}
                      </span>
                    )}
                  </div>
                  <div className="col-span-4 sm:col-span-6 relative h-4 bg-[#161B22] rounded overflow-hidden">
                    <div
                      className={`h-full rounded transition-all ${aboveGlobal ? "bg-rose-500/80" : "bg-emerald-500/80"}`}
                      style={{ width: `${barPct}%` }}
                    />
                    <div
                      title={`Global mean baseline: ${globalMean.toFixed(2)} ug_m3`}
                      className="absolute top-0 bottom-0 w-px border-l border-dashed border-cyan-300/90"
                      style={{ left: `${globalLineCountryPct}%` }}
                    />
                  </div>
                  <div className="col-span-3 text-right font-mono">
                    <span className="text-slate-100 font-semibold">{row.mean_pm25.toFixed(2)}</span>
                    <span className={`block text-[10px] ${aboveGlobal ? "text-rose-300" : "text-emerald-300"}`}>
                      {aboveGlobal ? "+" : ""}{row.gap_vs_global_mean.toFixed(2)} vs base
                    </span>
                  </div>
                </div>
              );
            })}
          </div>

          <div className="overflow-x-auto border border-[#1F2937] rounded-lg">
            <table className="w-full text-left border-collapse text-xs">
              <thead className="bg-[#161B22] text-[10px] font-mono uppercase text-slate-400">
                <tr>
                  <th className="px-3 py-2.5">Rank (Mean / Med)</th>
                  <th className="px-3 py-2.5">Country</th>
                  <th className="px-3 py-2.5 text-right">Stations (n)</th>
                  <th className="px-3 py-2.5 text-right">Share (%)</th>
                  <th className="px-3 py-2.5 text-right">Mass (%)</th>
                  <th className="px-3 py-2.5 text-right">Mean (ug_m3)</th>
                  <th className="px-3 py-2.5 text-right">Median (ug_m3)</th>
                  <th className="px-3 py-2.5 text-right">10% Trim</th>
                  <th className="px-3 py-2.5 text-right">Std Dev</th>
                  <th className="px-3 py-2.5 text-right">Gap vs Base</th>
                  <th className="px-3 py-2.5 text-right">Very Unhealthy</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1F2937]">
                {breakdowns.country_comparisons.map((r) => (
                  <tr key={r.country} className="hover:bg-[#161B22]/60">
                    <td className="px-3 py-2 font-mono text-slate-300">
                      #{r.mean_rank} / #{r.median_rank}
                    </td>
                    <td className="px-3 py-2 font-medium text-white">{formatLabel(r.country)}</td>
                    <td className="px-3 py-2 text-right font-mono text-slate-300">{r.record_count}</td>
                    <td className="px-3 py-2 text-right font-mono text-slate-400">{r.record_share_pct.toFixed(2)}%</td>
                    <td className="px-3 py-2 text-right font-mono text-slate-400">{r.pm25_mass_share_pct.toFixed(2)}%</td>
                    <td className="px-3 py-2 text-right font-mono text-cyan-300 font-semibold">{r.mean_pm25.toFixed(2)}</td>
                    <td className="px-3 py-2 text-right font-mono text-slate-200">{r.median_pm25.toFixed(2)}</td>
                    <td className="px-3 py-2 text-right font-mono text-slate-300">{r.trimmed_mean_10pct.toFixed(2)}</td>
                    <td className="px-3 py-2 text-right font-mono text-slate-400">{r.std_pm25.toFixed(2)}</td>
                    <td
                      className={`px-3 py-2 text-right font-mono ${
                        r.gap_vs_global_mean >= 0 ? "text-rose-300" : "text-emerald-300"
                      }`}
                    >
                      {r.gap_vs_global_mean >= 0 ? "+" : ""}{r.gap_vs_global_mean.toFixed(2)}
                    </td>
                    <td className="px-3 py-2 text-right font-mono text-purple-300">
                      {r.very_unhealthy_pct.toFixed(2)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {activeTab === "cities" && (
        <div role="tabpanel" className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
            <span className="text-slate-400">
              Showing <strong className="font-mono text-white">{filteredCities.length}</strong> of{" "}
              <strong className="font-mono text-white">{breakdowns.city_comparisons.length}</strong> represented urban
              centers with country context.
            </span>
            <div className="flex items-center gap-2">
              <label htmlFor="di-city-country-filter" className="font-mono text-[10px] uppercase text-slate-400">
                Country context:
              </label>
              <select
                id="di-city-country-filter"
                value={cityCountryFilter}
                onChange={(e) => setCityCountryFilter(e.target.value)}
                className="bg-[#0f172a] border border-[#30363D] rounded-lg px-2.5 py-1 text-xs text-slate-100 focus:outline-none focus:border-cyan-400"
              >
                <option value="">All countries</option>
                {cityCountries.map((c) => (
                  <option key={c} value={c}>
                    {formatLabel(c)}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="space-y-1.5">
            {filteredCities.map((row) => {
              const barPct = Math.min(100, (row.mean_pm25 / maxCityMean) * 100);
              const aboveGlobal = row.gap_vs_global_mean >= 0;
              return (
                <div
                  key={`${row.country}:${row.city}`}
                  className="grid grid-cols-12 items-center gap-2 text-xs bg-[#0f172a]/50 border border-[#1F2937] rounded-lg px-3 py-1.5"
                >
                  <div className="col-span-5 sm:col-span-4 flex items-center gap-2 min-w-0">
                    <span className="font-mono text-[11px] text-slate-400 w-6 shrink-0">#{row.city_rank}</span>
                    <span className="font-medium text-white truncate">{formatLabel(row.city)}</span>
                    <span className="text-[10px] text-slate-400 truncate hidden sm:inline">
                      ({formatLabel(row.country)})
                    </span>
                  </div>
                  <div className="col-span-4 sm:col-span-5 relative h-3.5 bg-[#161B22] rounded overflow-hidden">
                    <div
                      className={`h-full rounded ${aboveGlobal ? "bg-orange-500/80" : "bg-cyan-500/80"}`}
                      style={{ width: `${barPct}%` }}
                    />
                    <div
                      className="absolute top-0 bottom-0 w-px border-l border-dashed border-white/70"
                      style={{ left: `${globalLineCityPct}%` }}
                    />
                  </div>
                  <div className="col-span-3 text-right font-mono">
                    <span className="text-slate-100">{row.mean_pm25.toFixed(2)}</span>
                    <span className="text-[10px] text-slate-400 ml-1.5">n={row.record_count}</span>
                  </div>
                </div>
              );
            })}
          </div>

          <div className="overflow-x-auto border border-[#1F2937] rounded-lg">
            <table className="w-full text-left border-collapse text-xs">
              <thead className="bg-[#161B22] text-[10px] font-mono uppercase text-slate-400">
                <tr>
                  <th className="px-3 py-2.5">Rank</th>
                  <th className="px-3 py-2.5">City</th>
                  <th className="px-3 py-2.5">Country</th>
                  <th className="px-3 py-2.5 text-right">Stations (n)</th>
                  <th className="px-3 py-2.5 text-right">Mean (ug_m3)</th>
                  <th className="px-3 py-2.5 text-right">Median (ug_m3)</th>
                  <th className="px-3 py-2.5 text-right">Min–Max</th>
                  <th className="px-3 py-2.5 text-right">Gap vs Global</th>
                  <th className="px-3 py-2.5 text-right">Gap vs Country</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1F2937]">
                {filteredCities.map((c) => (
                  <tr key={`${c.country}:${c.city}`} className="hover:bg-[#161B22]/60">
                    <td className="px-3 py-2 font-mono text-slate-300">#{c.city_rank}</td>
                    <td className="px-3 py-2 font-medium text-white">{formatLabel(c.city)}</td>
                    <td className="px-3 py-2 text-slate-300">{formatLabel(c.country)}</td>
                    <td className="px-3 py-2 text-right font-mono text-slate-300">{c.record_count}</td>
                    <td className="px-3 py-2 text-right font-mono text-cyan-300 font-semibold">{c.mean_pm25.toFixed(2)}</td>
                    <td className="px-3 py-2 text-right font-mono text-slate-200">{c.median_pm25.toFixed(2)}</td>
                    <td className="px-3 py-2 text-right font-mono text-slate-400">
                      {c.min_pm25.toFixed(1)}–{c.max_pm25.toFixed(1)}
                    </td>
                    <td
                      className={`px-3 py-2 text-right font-mono ${
                        c.gap_vs_global_mean >= 0 ? "text-rose-300" : "text-emerald-300"
                      }`}
                    >
                      {c.gap_vs_global_mean >= 0 ? "+" : ""}{c.gap_vs_global_mean.toFixed(2)}
                    </td>
                    <td
                      className={`px-3 py-2 text-right font-mono ${
                        c.gap_vs_country_mean > 0 ? "text-amber-300" : c.gap_vs_country_mean < 0 ? "text-cyan-300" : "text-slate-400"
                      }`}
                    >
                      {c.gap_vs_country_mean >= 0 ? "+" : ""}{c.gap_vs_country_mean.toFixed(2)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {activeTab === "aqi" && (
        <div role="tabpanel" className="space-y-4">
          {absentTiers.length > 0 && (
            <div className="rounded-lg bg-amber-500/10 border border-amber-500/40 p-3.5 text-xs text-amber-100 flex items-start gap-2.5">
              <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" aria-hidden="true" />
              <span>
                <strong>Absent Category Identified:</strong>{" "}
                {absentTiers.map((t) => `'${t.status}' (${t.record_count} stations)`).join(", ")} is absent from the
                canonical snapshot ({breakdowns.baseline.total_records.toLocaleString()} records). It is surfaced
                explicitly as <span className="font-mono">conditional</span> rather than omitted.
              </span>
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {breakdowns.status_comparisons.map((row) => {
              const present = row.present_in_snapshot && row.record_count > 0;
              const widthPct = present ? Math.max(2, (row.share_pct / maxStatusShare) * 100) : 0;
              return (
                <article
                  key={row.status}
                  className={`rounded-xl p-4 space-y-2.5 border ${
                    present
                      ? "bg-[#0f172a]/70 border-[#1F2937]"
                      : "bg-amber-500/5 border-dashed border-amber-500/50"
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <span className={`text-[11px] font-mono px-2 py-0.5 rounded border ${statusBadgeClass(row.status, present)}`}>
                      {formatLabel(row.status)}
                    </span>
                    <span className="font-mono text-[10px] text-slate-400">
                      {present ? "POPULATED" : "ABSENT"}
                    </span>
                  </div>
                  <div className="flex items-baseline justify-between gap-2 font-mono">
                    <span className="text-xl font-bold text-white">{row.record_count.toLocaleString()}</span>
                    <span className="text-xs text-slate-400">{row.share_pct.toFixed(2)}% share</span>
                  </div>
                  <div className="h-2.5 bg-[#161B22] rounded overflow-hidden">
                    <div className={`h-full rounded ${statusBarClass(row.status)}`} style={{ width: `${widthPct}%` }} />
                  </div>
                  <p className="text-[11px] font-mono text-slate-400">
                    {present && row.mean_pm25 !== null && row.min_pm25 !== null && row.max_pm25 !== null
                      ? `Mean ${row.mean_pm25.toFixed(2)} ug_m3 · Range ${row.min_pm25.toFixed(1)}–${row.max_pm25.toFixed(1)}`
                      : "0 records observed in snapshot (no benchmark value)"}
                  </p>
                </article>
              );
            })}
          </div>
        </div>
      )}

      {activeTab === "stations" && (
        <div role="tabpanel" className="grid grid-cols-1 xl:grid-cols-2 gap-4">
          <div className="space-y-2">
            <h4 className="text-xs font-mono uppercase tracking-wider text-rose-300">
              Highest Synthetic PM2.5 Stations ({breakdowns.top_stations.length})
            </h4>
            <div className="overflow-x-auto border border-[#1F2937] rounded-lg">
              <table className="w-full text-left border-collapse text-xs">
                <thead className="bg-[#161B22] text-[10px] font-mono uppercase text-slate-400">
                  <tr>
                    <th className="px-3 py-2">Record / Station</th>
                    <th className="px-3 py-2">City, Country</th>
                    <th className="px-3 py-2 text-right">PM2.5 (ug_m3)</th>
                    <th className="px-3 py-2 text-right">vs City</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#1F2937]">
                  {breakdowns.top_stations.map((s) => (
                    <tr key={s.record_id} className="hover:bg-[#161B22]/60">
                      <td className="px-3 py-2 font-mono text-slate-200">
                        {s.record_id} <span className="text-slate-500">(#{s.entity_id})</span>
                      </td>
                      <td className="px-3 py-2 text-slate-300">
                        {formatLabel(s.subcategory)}, {formatLabel(s.category)}
                      </td>
                      <td className="px-3 py-2 text-right font-mono text-rose-300 font-semibold">
                        {s.metric_value.toFixed(1)}
                      </td>
                      <td className="px-3 py-2 text-right font-mono text-slate-400">
                        {s.gap_vs_city_mean >= 0 ? "+" : ""}{s.gap_vs_city_mean.toFixed(2)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="space-y-2">
            <h4 className="text-xs font-mono uppercase tracking-wider text-emerald-300">
              Lowest Synthetic PM2.5 Stations ({breakdowns.bottom_stations.length})
            </h4>
            <div className="overflow-x-auto border border-[#1F2937] rounded-lg">
              <table className="w-full text-left border-collapse text-xs">
                <thead className="bg-[#161B22] text-[10px] font-mono uppercase text-slate-400">
                  <tr>
                    <th className="px-3 py-2">Record / Station</th>
                    <th className="px-3 py-2">City, Country</th>
                    <th className="px-3 py-2 text-right">PM2.5 (ug_m3)</th>
                    <th className="px-3 py-2 text-right">vs City</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#1F2937]">
                  {breakdowns.bottom_stations.map((s) => (
                    <tr key={s.record_id} className="hover:bg-[#161B22]/60">
                      <td className="px-3 py-2 font-mono text-slate-200">
                        {s.record_id} <span className="text-slate-500">(#{s.entity_id})</span>
                      </td>
                      <td className="px-3 py-2 text-slate-300">
                        {formatLabel(s.subcategory)}, {formatLabel(s.category)}
                      </td>
                      <td className="px-3 py-2 text-right font-mono text-emerald-300 font-semibold">
                        {s.metric_value.toFixed(1)}
                      </td>
                      <td className="px-3 py-2 text-right font-mono text-slate-400">
                        {s.gap_vs_city_mean >= 0 ? "+" : ""}{s.gap_vs_city_mean.toFixed(2)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
