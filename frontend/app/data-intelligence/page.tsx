"use client";

import React, { useCallback, useEffect, useState } from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";
import { Topbar } from "../../components/Topbar";
import AboutModal from "../../components/AboutModal";
import IntelligenceHeader from "../../components/data-intelligence/IntelligenceHeader";
import IntelligenceSummaryCards from "../../components/data-intelligence/IntelligenceSummaryCards";
import PrimaryIntelligenceView from "../../components/data-intelligence/PrimaryIntelligenceView";
import KeyFindingsPanel from "../../components/data-intelligence/KeyFindingsPanel";
import IntelligenceFilters from "../../components/data-intelligence/IntelligenceFilters";
import PriorityOrExceptionTable from "../../components/data-intelligence/PriorityOrExceptionTable";
import EvidencePanel from "../../components/data-intelligence/EvidencePanel";
import MethodologyPanel from "../../components/data-intelligence/MethodologyPanel";
import LimitationsPanel from "../../components/data-intelligence/LimitationsPanel";
import AssistantPanel from "../../components/data-assistant/AssistantPanel";
import {
  fetchIntelligenceBreakdowns,
  fetchIntelligenceResultDetail,
  fetchIntelligenceResults,
  fetchIntelligenceSummary,
} from "../../services/intelligenceService";
import type {
  BreakdownsApiResponse,
  IntelligenceQueryFilters,
  IntelligenceResult,
  PaginationMeta,
  SummaryApiResponse,
} from "../../types/intelligence";

const INITIAL_FILTERS: IntelligenceQueryFilters = {
  metric_name: "",
  result_category: "",
  quality_status: "",
  search: "",
  sort_by: "priority_rank",
  sort_order: "asc",
  page: 1,
  page_size: 10,
};

export default function DataIntelligencePage() {
  const [isAboutOpen, setIsAboutOpen] = useState(false);

  const [summaryData, setSummaryData] = useState<SummaryApiResponse | null>(null);
  const [breakdowns, setBreakdowns] = useState<BreakdownsApiResponse | null>(null);
  const [coreLoading, setCoreLoading] = useState(true);
  const [coreError, setCoreError] = useState<string | null>(null);

  const [filters, setFilters] = useState<IntelligenceQueryFilters>(INITIAL_FILTERS);
  const [items, setItems] = useState<IntelligenceResult[]>([]);
  const [pagination, setPagination] = useState<PaginationMeta>({
    page: 1,
    page_size: INITIAL_FILTERS.page_size,
    total_items: 0,
    total_pages: 0,
  });
  const [resultsLoading, setResultsLoading] = useState(true);
  const [resultsError, setResultsError] = useState<string | null>(null);

  const [selectedResult, setSelectedResult] = useState<IntelligenceResult | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailError, setDetailError] = useState<string | null>(null);

  const loadCore = useCallback(async (signal?: AbortSignal) => {
    setCoreLoading(true);
    setCoreError(null);
    try {
      const [sumRes, bdRes] = await Promise.all([
        fetchIntelligenceSummary(signal),
        fetchIntelligenceBreakdowns(signal),
      ]);
      setSummaryData(sumRes);
      setBreakdowns(bdRes);
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") return;
      setCoreError(err instanceof Error ? err.message : "Failed to load validated intelligence outputs");
    } finally {
      setCoreLoading(false);
    }
  }, []);

  const loadResults = useCallback(async (activeFilters: IntelligenceQueryFilters, signal?: AbortSignal) => {
    setResultsLoading(true);
    setResultsError(null);
    try {
      const res = await fetchIntelligenceResults(activeFilters, signal);
      setItems(res.items);
      setPagination(res.pagination);
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") return;
      setResultsError(err instanceof Error ? err.message : "Failed to load intelligence findings");
      setItems([]);
    } finally {
      setResultsLoading(false);
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    loadCore(controller.signal);
    return () => controller.abort();
  }, [loadCore]);

  useEffect(() => {
    const controller = new AbortController();
    loadResults(filters, controller.signal);
    return () => controller.abort();
  }, [filters, loadResults]);

  const handleSelectResult = useCallback(async (resultId: string) => {
    setSelectedResult(null);
    setDetailError(null);
    setDetailLoading(true);
    try {
      const detail = await fetchIntelligenceResultDetail(resultId);
      setSelectedResult(detail.item);
    } catch (err) {
      setDetailError(err instanceof Error ? err.message : "Unable to load evidence details");
    } finally {
      setDetailLoading(false);
    }
  }, []);

  const closeEvidence = useCallback(() => {
    setSelectedResult(null);
    setDetailError(null);
    setDetailLoading(false);
  }, []);

  const resetFilters = useCallback(() => {
    setFilters(INITIAL_FILTERS);
  }, []);

  return (
    <div className="relative w-screen h-screen bg-[#0a0e14] text-slate-100 overflow-hidden flex flex-col">
      <Topbar
        totalStations={breakdowns?.baseline.total_records ?? 1800}
        onOpenAbout={() => setIsAboutOpen(true)}
      />

      <main className="flex-1 overflow-y-auto pt-14">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">
          {coreLoading && (
            <div data-testid="page-loading" className="space-y-4 animate-pulse">
              <div className="h-32 bg-[#0B1117] border border-[#1F2937] rounded-xl" />
              <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-3">
                {[1, 2, 3, 4, 5, 6].map((i) => (
                  <div key={i} className="h-24 bg-[#0B1117] border border-[#1F2937] rounded-xl" />
                ))}
              </div>
              <div className="h-72 bg-[#0B1117] border border-[#1F2937] rounded-xl" />
            </div>
          )}

          {!coreLoading && coreError && (
            <section
              role="alert"
              data-testid="page-error"
              className="bg-rose-500/10 border border-rose-500/40 rounded-xl p-6 space-y-3"
            >
              <div className="flex items-center gap-2 text-rose-300 font-mono text-sm uppercase">
                <AlertTriangle className="w-5 h-5" aria-hidden="true" />
                Intelligence Package Unavailable
              </div>
              <p className="text-sm text-rose-100">
                The Data Intelligence workspace failed safely rather than rendering unvalidated or fallback values.
              </p>
              <p className="text-xs font-mono text-rose-200/80 bg-black/30 rounded p-3 break-all">
                Diagnostic reference: {coreError}
              </p>
              <button
                type="button"
                onClick={() => {
                  loadCore();
                  loadResults(filters);
                }}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-rose-500/20 border border-rose-500/40 text-xs font-mono text-white hover:bg-rose-500/30"
              >
                <RefreshCw className="w-3.5 h-3.5" aria-hidden="true" />
                Retry Connection
              </button>
            </section>
          )}

          {!coreLoading && !coreError && summaryData && breakdowns && (
            <>
              {summaryData.metadata.is_stale && (
                <div
                  role="alert"
                  data-testid="stale-banner"
                  className="rounded-xl bg-amber-500/10 border border-amber-500/40 p-4 text-xs text-amber-100 flex items-start gap-2.5"
                >
                  <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" aria-hidden="true" />
                  <div className="space-y-1">
                    <strong className="font-mono uppercase text-amber-300 block">
                      Stale or Version-Mismatched Intelligence Detected
                    </strong>
                    <ul className="list-disc pl-4 space-y-0.5">
                      {summaryData.metadata.stale_reasons.map((reason, idx) => (
                        <li key={idx}>{reason}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}

              <IntelligenceHeader metadata={summaryData.metadata} summary={summaryData.summary} />

              <IntelligenceSummaryCards summaryData={summaryData} breakdowns={breakdowns} />

              <AssistantPanel metadata={summaryData.metadata} onInspectResult={handleSelectResult} />

              <PrimaryIntelligenceView breakdowns={breakdowns} />

              <KeyFindingsPanel summary={summaryData.summary} />

              <section
                aria-labelledby="di-results-heading"
                className="bg-[#0B1117] border border-[#1F2937] rounded-xl p-5 space-y-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <h3 id="di-results-heading" className="text-sm font-mono uppercase tracking-wider text-cyan-300">
                      Finding Investigation &amp; Contract Explorer
                    </h3>
                    <p className="text-xs text-slate-400 mt-0.5">
                      Select any row to inspect supporting canonical evidence, result units, versions, and limitations.
                    </p>
                  </div>
                  <span className="text-[11px] font-mono text-slate-400">
                    Endpoint: GET /api/intelligence/results
                  </span>
                </div>

                <IntelligenceFilters
                  filters={filters}
                  available={summaryData.metadata.available_filters}
                  onChange={setFilters}
                  onReset={resetFilters}
                />

                <PriorityOrExceptionTable
                  items={items}
                  pagination={pagination}
                  filters={filters}
                  loading={resultsLoading}
                  error={resultsError}
                  onPageChange={(page) => setFilters((prev) => ({ ...prev, page }))}
                  onSelectResult={handleSelectResult}
                  onClearFilters={resetFilters}
                  onRetry={() => loadResults(filters)}
                />
              </section>

              <MethodologyPanel summaryData={summaryData} breakdowns={breakdowns} />

              <LimitationsPanel summary={summaryData.summary} breakdowns={breakdowns} />
            </>
          )}
        </div>
      </main>

      <EvidencePanel
        result={selectedResult}
        loading={detailLoading}
        error={detailError}
        onClose={closeEvidence}
      />

      <AboutModal isOpen={isAboutOpen} onClose={() => setIsAboutOpen(false)} />
    </div>
  );
}
