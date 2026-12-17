import type {
  BreakdownsApiResponse,
  IntelligenceMetadata,
  IntelligenceResult,
  ResultDetailApiResponse,
  ResultsApiResponse,
  SummaryApiResponse,
} from "../types/intelligence";

const QUALITY_STATUSES = new Set(["validated", "conditional", "rejected"]);

const REQUIRED_RESULT_STRINGS = [
  "result_id",
  "result_type",
  "metric_name",
  "finding",
  "method_version",
  "data_version",
  "generated_at",
  "quality_status",
  "limitation",
] as const;

export function validateMetadata(value: unknown): asserts value is IntelligenceMetadata {
  if (!value || typeof value !== "object") {
    throw new Error("Contract violation: metadata must be an object");
  }
  const m = value as Record<string, unknown>;
  for (const field of ["approved_track", "data_version", "method_version", "generated_at", "quality_status"]) {
    if (typeof m[field] !== "string" || !m[field]) {
      throw new Error(`Contract violation: invalid metadata.${field}`);
    }
  }
  if (!QUALITY_STATUSES.has(String(m.quality_status))) {
    throw new Error(`Contract violation: unsupported metadata.quality_status '${String(m.quality_status)}'`);
  }
  if (Number.isNaN(Date.parse(String(m.generated_at)))) {
    throw new Error("Contract violation: metadata.generated_at is not a valid ISO timestamp");
  }
  if (typeof m.result_count !== "number" || m.result_count < 0) {
    throw new Error("Contract violation: metadata.result_count must be a non-negative number");
  }
}

export function validateIntelligenceResult(value: unknown): asserts value is IntelligenceResult {
  if (!value || typeof value !== "object") {
    throw new Error("Contract violation: intelligence result must be an object");
  }
  const item = value as Record<string, unknown>;
  for (const field of REQUIRED_RESULT_STRINGS) {
    if (typeof item[field] !== "string" || !item[field]) {
      throw new Error(`Contract violation: invalid required field '${field}'`);
    }
  }
  if (!QUALITY_STATUSES.has(String(item.quality_status))) {
    throw new Error(`Contract violation: unsupported quality_status '${String(item.quality_status)}'`);
  }
  if (Number.isNaN(Date.parse(String(item.generated_at)))) {
    throw new Error(`Contract violation: invalid generated_at on ${String(item.result_id)}`);
  }
  if (!Array.isArray(item.evidence)) {
    throw new Error(`Contract violation: evidence must be an array on ${String(item.result_id)}`);
  }
  for (const ev of item.evidence) {
    const evObj = ev as Record<string, unknown>;
    if (!ev || typeof ev !== "object" || typeof evObj.factor !== "string") {
      throw new Error(`Contract violation: malformed evidence item on ${String(item.result_id)}`);
    }
  }
}

export function validateSummaryResponse(value: unknown): asserts value is SummaryApiResponse {
  if (!value || typeof value !== "object") {
    throw new Error("Contract violation: summary payload must be an object");
  }
  const data = value as Record<string, unknown>;
  const meta = data.metadata;
  validateMetadata(meta);
  const summary = data.summary as Record<string, unknown>;
  const vm = data.validation_metrics as Record<string, unknown>;
  if (!summary || typeof summary !== "object") {
    throw new Error("Contract violation: summary object missing");
  }
  if (!vm || typeof vm !== "object") {
    throw new Error("Contract violation: validation_metrics object missing");
  }
  if (summary.data_version !== meta.data_version || vm.data_version !== meta.data_version) {
    throw new Error("Contract violation: data_version mismatch across summary and validation metrics");
  }
  if (summary.method_version !== meta.method_version || vm.method_version !== meta.method_version) {
    throw new Error("Contract violation: method_version mismatch across summary and validation metrics");
  }
  if (summary.result_count !== meta.result_count) {
    throw new Error("Contract violation: summary.result_count does not match metadata.result_count");
  }
}

export function validateResultsResponse(value: unknown): asserts value is ResultsApiResponse {
  if (!value || typeof value !== "object") {
    throw new Error("Contract violation: results payload must be an object");
  }
  const data = value as Record<string, unknown>;
  const meta = data.metadata;
  validateMetadata(meta);
  if (!Array.isArray(data.items)) {
    throw new Error("Contract violation: results.items must be an array");
  }
  const seenIds = new Set<string>();
  for (const raw of data.items) {
    const item = raw;
    validateIntelligenceResult(item);
    if (seenIds.has(item.result_id)) {
      throw new Error(`Contract violation: duplicate result_id '${item.result_id}'`);
    }
    seenIds.add(item.result_id);
    if (item.data_version !== meta.data_version || item.method_version !== meta.method_version) {
      throw new Error(`Contract violation: version mismatch on ${item.result_id}`);
    }
  }
  if (!data.pagination || typeof data.pagination !== "object") {
    throw new Error("Contract violation: pagination metadata missing");
  }
}

export function validateResultDetailResponse(value: unknown): asserts value is ResultDetailApiResponse {
  if (!value || typeof value !== "object") {
    throw new Error("Contract violation: detail payload must be an object");
  }
  const data = value as Record<string, unknown>;
  validateMetadata(data.metadata);
  validateIntelligenceResult(data.item);
}

export function validateBreakdownsResponse(value: unknown): asserts value is BreakdownsApiResponse {
  if (!value || typeof value !== "object") {
    throw new Error("Contract violation: breakdowns payload must be an object");
  }
  const data = value as Record<string, unknown>;
  validateMetadata(data.metadata);
  if (!Array.isArray(data.country_comparisons) || data.country_comparisons.length === 0) {
    throw new Error("Contract violation: country_comparisons must be a non-empty array");
  }
  if (!Array.isArray(data.city_comparisons) || data.city_comparisons.length === 0) {
    throw new Error("Contract violation: city_comparisons must be a non-empty array");
  }
  if (!Array.isArray(data.status_comparisons) || data.status_comparisons.length === 0) {
    throw new Error("Contract violation: status_comparisons must be a non-empty array");
  }
  if (!Array.isArray(data.weak_cases)) {
    throw new Error("Contract violation: weak_cases must be an array");
  }
}
