export type QualityStatus = "validated" | "conditional" | "rejected";

export interface IntelligenceEvidence {
  factor: string;
  value: string | number | boolean | null;
  contribution?: string | number | boolean | null;
  source_record_id?: string | number | null;
}

export interface IntelligenceResult {
  result_id: string;
  result_type: string;
  record_id: string | null;
  entity_id: string | number | null;
  group_key: string | null;
  period_start: string | null;
  period_end: string | null;
  metric_name: string;
  result_value: number | null;
  result_unit: string | null;
  result_category: string | null;
  priority_rank: number | null;
  finding: string;
  evidence: IntelligenceEvidence[];
  method_version: string;
  data_version: string;
  generated_at: string;
  quality_status: QualityStatus;
  limitation: string;
}

export interface AvailableFilters {
  result_types: string[];
  metric_names: string[];
  result_categories: string[];
  quality_statuses: string[];
}

export interface IntelligenceMetadata {
  project_id: string;
  project_title: string;
  approved_track: string;
  data_version: string;
  method_version: string;
  expected_data_version: string;
  expected_method_version: string;
  generated_at: string;
  results_generated_at: string | null;
  quality_status: QualityStatus;
  validation_result: string;
  result_count: number;
  is_stale: boolean;
  stale_reasons: string[];
  freshness_rule: string;
  age_days: number;
  source_files: string[];
  available_filters: AvailableFilters;
}

export interface PriorityItem {
  group_key: string;
  rank: number;
  mean_pm25: number;
  record_count: number;
  reason: string;
}

export interface IntelligenceSummary {
  project_id: string;
  project_title: string;
  approved_track: string;
  primary_analytical_question: string;
  decision_to_be_supported: string;
  data_version: string;
  method_version: string;
  result_count: number;
  key_findings: string[];
  priority_items: PriorityItem[];
  validation_result: string;
  important_limitations: string[];
  generated_at: string;
}

export interface RankingStability {
  spearman_mean_vs_median_rank: number;
  spearman_mean_vs_trimmed_mean_rank: number;
  max_country_rank_shift_mean_vs_median: number;
}

export interface BaselineComparison {
  baseline_global_mean_pm25: number;
  baseline_global_median_pm25: number;
  equal_weighted_14_country_mean_pm25: number;
  weighted_vs_equal_country_mean_delta: number;
  largest_sample_country: string;
  largest_sample_country_n: number;
  largest_sample_share_pct: number;
  largest_sample_pm25_mass_share_pct: number;
  top_country_by_mean: string;
  top_country_mean_pm25: number;
  bottom_country_by_mean: string;
  bottom_country_mean_pm25: number;
  top_city_by_mean: string;
  top_city_mean_pm25: number;
  bottom_city_by_mean: string;
  bottom_city_mean_pm25: number;
}

export interface ValidationMetrics {
  approved_track: string;
  data_version: string;
  method_version: string;
  validation_result: string;
  independent_recalculation_mismatches: string[];
  narrative_consistency_errors: string[];
  min_group_size_threshold: number;
  observed_min_country_group_size: number;
  observed_min_city_group_size: number;
  min_group_size_check: string;
  ranking_stability: RankingStability;
  baseline_comparison: BaselineComparison;
  contract_schema_errors: string[];
  validated_result_count: number;
}

export interface SummaryApiResponse {
  metadata: IntelligenceMetadata;
  summary: IntelligenceSummary;
  validation_metrics: ValidationMetrics;
}

export interface PaginationMeta {
  page: number;
  page_size: number;
  total_items: number;
  total_pages: number;
}

export interface ResultsApiResponse {
  metadata: IntelligenceMetadata;
  items: IntelligenceResult[];
  pagination: PaginationMeta;
}

export interface ResultDetailApiResponse {
  metadata: IntelligenceMetadata;
  item: IntelligenceResult;
}

export interface CountryComparisonRow {
  country: string;
  record_count: number;
  record_share_pct: number;
  total_pm25: number;
  pm25_mass_share_pct: number;
  mean_pm25: number;
  median_pm25: number;
  trimmed_mean_10pct: number;
  std_pm25: number;
  iqr_pm25: number;
  min_pm25: number;
  max_pm25: number;
  gap_vs_global_mean: number;
  gap_vs_global_median: number;
  unhealthy_plus_count: number;
  unhealthy_plus_pct: number;
  very_unhealthy_count: number;
  very_unhealthy_pct: number;
  mean_rank: number;
  median_rank: number;
  rank_shift_mean_vs_median: number;
}

export interface CityComparisonRow {
  country: string;
  city: string;
  record_count: number;
  mean_pm25: number;
  median_pm25: number;
  std_pm25: number;
  min_pm25: number;
  max_pm25: number;
  gap_vs_global_mean: number;
  gap_vs_country_mean: number;
  very_unhealthy_count: number;
  very_unhealthy_pct: number;
  city_rank: number;
}

export interface StatusComparisonRow {
  status: string;
  record_count: number;
  share_pct: number;
  mean_pm25: number | null;
  median_pm25: number | null;
  min_pm25: number | null;
  max_pm25: number | null;
  present_in_snapshot: boolean;
}

export interface StationBenchmarkRow {
  record_id: string;
  entity_id: string | number;
  category: string;
  subcategory: string;
  status: string;
  metric_name: string;
  metric_value: number;
  metric_unit: string;
  latitude: number;
  longitude: number;
  observed_at: string;
  is_synthetic: boolean;
  data_version: string;
  city_mean_pm25: number;
  gap_vs_city_mean: number;
  gap_vs_global_mean: number;
}

export interface WeakCaseRow {
  case_id: string;
  record_or_group: string;
  output: string;
  concern: string;
  likely_cause: string;
  impact: string;
  action_or_limitation: string;
}

export interface BaselineDetails {
  baseline_method: string;
  overall_mean_pm25: number;
  overall_median_pm25: number;
  overall_total_pm25: number;
  total_records: number;
}

export interface BreakdownsApiResponse {
  metadata: IntelligenceMetadata;
  baseline: BaselineDetails;
  baseline_comparison: BaselineComparison;
  ranking_stability: RankingStability;
  min_group_size_threshold: number;
  min_group_size_check: string;
  country_comparisons: CountryComparisonRow[];
  city_comparisons: CityComparisonRow[];
  status_comparisons: StatusComparisonRow[];
  top_stations: StationBenchmarkRow[];
  bottom_stations: StationBenchmarkRow[];
  weak_cases: WeakCaseRow[];
  weak_cases_reviewed_count: number;
}

export interface IntelligenceQueryFilters {
  metric_name: string;
  result_category: string;
  quality_status: string;
  search: string;
  sort_by: "priority_rank" | "result_value" | "result_id" | "metric_name" | "group_key" | "result_category";
  sort_order: "asc" | "desc";
  page: number;
  page_size: number;
}

export function formatLabel(raw: string | null | undefined): string {
  if (!raw) return "—";
  return raw
    .split("_")
    .filter(Boolean)
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

export function formatUnit(unit: string | null | undefined): string {
  if (!unit) return "";
  if (unit === "ug_m3") return "µg/m³ (ug_m3)";
  return unit;
}

export function formatTimestamp(iso: string | null | undefined): string {
  if (!iso) return "Unknown";
  const parsed = Date.parse(iso);
  if (Number.isNaN(parsed)) return iso;
  return new Date(parsed).toISOString().replace("T", " ").replace(".000Z", " UTC");
}
