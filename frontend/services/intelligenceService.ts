import type {
  BreakdownsApiResponse,
  IntelligenceQueryFilters,
  ResultDetailApiResponse,
  ResultsApiResponse,
  SummaryApiResponse,
} from "../types/intelligence";
import {
  validateBreakdownsResponse,
  validateResultDetailResponse,
  validateResultsResponse,
  validateSummaryResponse,
} from "./intelligenceValidator";

export function getIntelligenceApiBase(): string {
  const configured = process.env.NEXT_PUBLIC_API_URL || "https://poc32-backend.onrender.com";
  return configured.endsWith("/") ? configured.slice(0, -1) : configured;
}

async function fetchJson(path: string, signal?: AbortSignal): Promise<unknown> {
  const url = `${getIntelligenceApiBase()}${path}`;
  let response: Response;
  try {
    response = await fetch(url, { cache: "no-store", signal });
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      throw err;
    }
    throw new Error(`Network failure reaching ${url}`);
  }
  if (!response.ok) {
    let detail = response.statusText;
    try {
      const errBody = (await response.json()) as { detail?: { message?: string } | string };
      if (typeof errBody.detail === "string") {
        detail = errBody.detail;
      } else if (errBody.detail && typeof errBody.detail.message === "string") {
        detail = errBody.detail.message;
      }
    } catch {
      // Keep statusText if error response body is not JSON
    }
    throw new Error(`API ${response.status} on ${path}: ${detail}`);
  }
  try {
    return await response.json();
  } catch {
    throw new Error(`Invalid JSON payload returned from ${path}`);
  }
}

export async function fetchIntelligenceSummary(signal?: AbortSignal): Promise<SummaryApiResponse> {
  const data = await fetchJson("/api/intelligence/summary", signal);
  validateSummaryResponse(data);
  return data;
}

export async function fetchIntelligenceBreakdowns(signal?: AbortSignal): Promise<BreakdownsApiResponse> {
  const data = await fetchJson("/api/intelligence/breakdowns", signal);
  validateBreakdownsResponse(data);
  return data;
}

export async function fetchIntelligenceResults(
  filters: IntelligenceQueryFilters,
  signal?: AbortSignal
): Promise<ResultsApiResponse> {
  const params = new URLSearchParams();
  if (filters.metric_name) params.set("metric_name", filters.metric_name);
  if (filters.result_category) params.set("result_category", filters.result_category);
  if (filters.quality_status) params.set("quality_status", filters.quality_status);
  if (filters.search.trim()) params.set("search", filters.search.trim());
  params.set("sort_by", filters.sort_by);
  params.set("sort_order", filters.sort_order);
  params.set("page", String(filters.page));
  params.set("page_size", String(filters.page_size));

  const data = await fetchJson(`/api/intelligence/results?${params.toString()}`, signal);
  validateResultsResponse(data);
  return data;
}

export async function fetchIntelligenceResultDetail(
  resultId: string,
  signal?: AbortSignal
): Promise<ResultDetailApiResponse> {
  const data = await fetchJson(`/api/intelligence/results/${encodeURIComponent(resultId)}`, signal);
  validateResultDetailResponse(data);
  return data;
}
