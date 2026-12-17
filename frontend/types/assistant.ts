export type AssistantResponseStatus =
  | "answered"
  | "missing_parameter"
  | "ambiguous"
  | "unsupported"
  | "unsafe"
  | "unavailable"
  | "error";

export type AssistantUIState =
  | "ready"
  | "thinking"
  | "answered"
  | "missing_parameter"
  | "ambiguous"
  | "unsupported"
  | "unsafe"
  | "unavailable"
  | "error";

export interface AssistantSuggestion {
  id: string;
  label: string;
  question: string;
  intent: string;
}

export interface AssistantSuggestionsResponse {
  mode: string;
  llm_enabled: boolean;
  approved_track: string;
  data_version: string;
  method_version: string;
  is_stale: boolean;
  stale_reasons: string[];
  max_question_length: number;
  supported_question_count: number;
  supported_intent_count: number;
  suggestions: AssistantSuggestion[];
}

export interface AssistantEvidenceReference {
  result_id: string | null;
  record_id: string | null;
  group_key: string | null;
  label: string;
  contribution: string | number | boolean | null;
}

export interface AssistantKeyValue {
  name: string;
  value: string | number | boolean | null;
  unit: string;
}

export interface AssistantResponseMetadata {
  mode: string;
  data_version: string | null;
  method_version: string | null;
  generated_at: string | null;
  quality_status: string | null;
  is_stale: boolean;
  stale_reasons: string[];
}

export interface AssistantQueryResponse {
  answer_id: string;
  status: AssistantResponseStatus;
  classification?: string;
  intent: string | null;
  answer: string;
  missing_parameter?: string | null;
  evidence_references: AssistantEvidenceReference[];
  key_values: AssistantKeyValue[];
  metadata: AssistantResponseMetadata;
  limitation: string;
  suggested_follow_ups: string[];
}

export interface AssistantSessionContext {
  last_intent?: string | null;
  last_result_id?: string | null;
  last_group_key?: string | null;
}
