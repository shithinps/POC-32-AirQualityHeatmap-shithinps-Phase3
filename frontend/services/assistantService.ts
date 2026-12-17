import { getIntelligenceApiBase } from "./intelligenceService";
import type {
  AssistantQueryResponse,
  AssistantResponseStatus,
  AssistantSessionContext,
  AssistantSuggestionsResponse,
} from "../types/assistant";

const ALLOWED_STATUSES = new Set<AssistantResponseStatus>([
  "answered",
  "missing_parameter",
  "ambiguous",
  "unsupported",
  "unsafe",
  "unavailable",
  "error",
]);

function validateSuggestionsPayload(data: unknown): asserts data is AssistantSuggestionsResponse {
  if (!data || typeof data !== "object") {
    throw new Error("Assistant contract violation: suggestions payload must be an object");
  }
  const obj = data as Record<string, unknown>;
  if (!Array.isArray(obj.suggestions) || typeof obj.data_version !== "string" || typeof obj.method_version !== "string") {
    throw new Error("Assistant contract violation: suggestions payload missing required fields");
  }
}

function validateQueryResponsePayload(data: unknown): asserts data is AssistantQueryResponse {
  if (!data || typeof data !== "object") {
    throw new Error("Assistant contract violation: query response must be an object");
  }
  const obj = data as Record<string, unknown>;
  if (typeof obj.answer_id !== "string" || typeof obj.answer !== "string" || typeof obj.limitation !== "string") {
    throw new Error("Assistant contract violation: response missing answer_id, answer, or limitation");
  }
  if (!ALLOWED_STATUSES.has(String(obj.status) as AssistantResponseStatus)) {
    throw new Error(`Assistant contract violation: unsupported status '${String(obj.status)}'`);
  }
  if (!Array.isArray(obj.evidence_references) || !Array.isArray(obj.key_values) || !Array.isArray(obj.suggested_follow_ups)) {
    throw new Error("Assistant contract violation: evidence_references, key_values, and suggested_follow_ups must be arrays");
  }
  if (!obj.metadata || typeof obj.metadata !== "object") {
    throw new Error("Assistant contract violation: metadata object missing");
  }
}

async function parseErrorDetail(response: Response, path: string): Promise<string> {
  let detail = response.statusText;
  try {
    const body = (await response.json()) as { detail?: { message?: string } | string };
    if (typeof body.detail === "string") {
      detail = body.detail;
    } else if (body.detail && typeof body.detail.message === "string") {
      detail = body.detail.message;
    }
  } catch {
    // Keep HTTP statusText when body is not JSON
  }
  return `API ${response.status} on ${path}: ${detail}`;
}

export async function fetchAssistantSuggestions(signal?: AbortSignal): Promise<AssistantSuggestionsResponse> {
  const path = "/api/assistant/suggestions";
  const url = `${getIntelligenceApiBase()}${path}`;
  let response: Response;
  try {
    response = await fetch(url, { cache: "no-store", signal });
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") throw err;
    throw new Error(`Network failure reaching ${url}`);
  }
  if (!response.ok) {
    throw new Error(await parseErrorDetail(response, path));
  }
  const data: unknown = await response.json();
  validateSuggestionsPayload(data);
  return data;
}

export async function submitAssistantQuery(
  question: string,
  sessionContext?: AssistantSessionContext,
  signal?: AbortSignal
): Promise<AssistantQueryResponse> {
  const path = "/api/assistant/query";
  const url = `${getIntelligenceApiBase()}${path}`;
  let response: Response;
  try {
    response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      cache: "no-store",
      body: JSON.stringify({
        question,
        session_context: sessionContext ?? null,
      }),
      signal,
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") throw err;
    throw new Error(`Network failure reaching ${url}`);
  }
  if (!response.ok) {
    throw new Error(await parseErrorDetail(response, path));
  }
  const data: unknown = await response.json();
  validateQueryResponsePayload(data);
  return data;
}
