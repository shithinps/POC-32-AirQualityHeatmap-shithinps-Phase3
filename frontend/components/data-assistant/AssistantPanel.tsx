"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Bot, ChevronDown, ChevronUp, MessageSquare, ShieldCheck } from "lucide-react";
import {
  fetchAssistantSuggestions,
  submitAssistantQuery,
} from "../../services/assistantService";
import type {
  AssistantQueryResponse,
  AssistantSessionContext,
  AssistantSuggestion,
  AssistantUIState,
} from "../../types/assistant";
import type { IntelligenceMetadata } from "../../types/intelligence";
import AnswerCard from "./AnswerCard";
import AssistantStatus from "./AssistantStatus";
import QuestionInput from "./QuestionInput";
import SuggestedQuestions from "./SuggestedQuestions";
import UnsupportedQuestionState from "./UnsupportedQuestionState";

interface AssistantPanelProps {
  metadata: IntelligenceMetadata;
  onInspectResult: (resultId: string) => void;
}

const DEFAULT_MAX_LEN = 500;

export default function AssistantPanel({ metadata, onInspectResult }: AssistantPanelProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [suggestions, setSuggestions] = useState<AssistantSuggestion[]>([]);
  const [maxLen, setMaxLen] = useState(DEFAULT_MAX_LEN);
  const [suggestionsError, setSuggestionsError] = useState<string | null>(null);
  const [suggestionsLoaded, setSuggestionsLoaded] = useState(false);

  const [question, setQuestion] = useState("");
  const [uiState, setUiState] = useState<AssistantUIState>("ready");
  const [response, setResponse] = useState<AssistantQueryResponse | null>(null);
  const [queryError, setQueryError] = useState<string | null>(null);

  // Temporary in-memory session context only (never persisted to browser storage)
  const [sessionCtx, setSessionCtx] = useState<AssistantSessionContext>({});

  useEffect(() => {
    if (!isOpen || suggestionsLoaded) return;
    const controller = new AbortController();
    fetchAssistantSuggestions(controller.signal)
      .then((res) => {
        setSuggestions(res.suggestions);
        setMaxLen(res.max_question_length || DEFAULT_MAX_LEN);
        setSuggestionsError(null);
        setSuggestionsLoaded(true);
      })
      .catch((err) => {
        if (err instanceof DOMException && err.name === "AbortError") return;
        setSuggestionsError(err instanceof Error ? err.message : "Unable to load approved suggestions");
      });
    return () => controller.abort();
  }, [isOpen, suggestionsLoaded]);

  const runQuestion = useCallback(
    async (rawQ: string) => {
      const cleaned = rawQ.trim();
      if (!cleaned) return;
      setQuestion(cleaned);
      setUiState("thinking");
      setQueryError(null);
      setResponse(null);
      try {
        const res = await submitAssistantQuery(cleaned, sessionCtx);
        setResponse(res);
        setUiState(res.status);
        if (res.status === "answered") {
          const firstRef = res.evidence_references.find((r) => Boolean(r.result_id));
          setSessionCtx({
            last_intent: res.intent,
            last_result_id: firstRef?.result_id ?? null,
            last_group_key: firstRef?.group_key ?? null,
          });
        }
      } catch (err) {
        setQueryError(err instanceof Error ? err.message : "Unable to reach assistant endpoint");
        setUiState("error");
      }
    },
    [sessionCtx]
  );

  const handleReset = useCallback(() => {
    setQuestion("");
    setResponse(null);
    setQueryError(null);
    setUiState("ready");
    setSessionCtx({});
  }, []);

  return (
    <section
      aria-labelledby="di-assistant-heading"
      data-testid="assistant-section"
      className="bg-[#0B1117] border border-[#1F2937] rounded-xl overflow-hidden"
    >
      <div className="px-4 sm:px-5 py-3.5 flex flex-wrap items-center justify-between gap-3 bg-[#0f172a]/50">
        <div className="flex items-start gap-2.5 min-w-0">
          <div className="p-1.5 rounded-lg bg-cyan-500/15 border border-cyan-500/30 text-cyan-300 shrink-0 mt-0.5">
            <Bot className="w-4 h-4" aria-hidden="true" />
          </div>
          <div className="min-w-0">
            <h3
              id="di-assistant-heading"
              className="text-sm font-mono uppercase tracking-wider text-cyan-300 break-words"
            >
              Guided Data Assistant (Deterministic · Mode A)
            </h3>
            <p className="text-xs text-slate-400 mt-0.5 break-words">
              Complements the Data Intelligence workspace with grounded Track A answers, evidence links, and strict scope guards.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <span className="hidden md:inline-flex items-center gap-1 text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-500/10 border border-emerald-500/30 text-emerald-300">
            <ShieldCheck className="w-3 h-3" aria-hidden="true" />
            No External LLM
          </span>
          <button
            type="button"
            data-testid="assistant-toggle"
            aria-expanded={isOpen}
            aria-controls="di-assistant-panel-body"
            onClick={() => setIsOpen((prev) => !prev)}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-cyan-500/40 bg-cyan-500/15 text-xs font-mono text-cyan-200 hover:bg-cyan-500/25 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400"
          >
            <MessageSquare className="w-3.5 h-3.5" aria-hidden="true" />
            <span>{isOpen ? "Hide Assistant" : "Open Assistant"}</span>
            {isOpen ? (
              <ChevronUp className="w-3.5 h-3.5" aria-hidden="true" />
            ) : (
              <ChevronDown className="w-3.5 h-3.5" aria-hidden="true" />
            )}
          </button>
        </div>
      </div>

      {isOpen && (
        <div
          id="di-assistant-panel-body"
          data-testid="assistant-panel"
          className="p-4 sm:p-5 space-y-4 border-t border-[#1F2937]"
        >
          <AssistantStatus
            state={uiState}
            dataVersion={response?.metadata.data_version ?? metadata.data_version}
            methodVersion={response?.metadata.method_version ?? metadata.method_version}
          />

          <QuestionInput
            value={question}
            maxLength={maxLen}
            disabled={uiState === "thinking"}
            onChange={setQuestion}
            onSubmit={runQuestion}
            onReset={handleReset}
          />

          {suggestionsError && (
            <div className="rounded-lg bg-rose-500/10 border border-rose-500/40 p-3 text-xs text-rose-200 break-words">
              Unable to load suggested questions: {suggestionsError}
            </div>
          )}

          <SuggestedQuestions
            suggestions={suggestions}
            disabled={uiState === "thinking"}
            onSelect={runQuestion}
          />

          {uiState === "thinking" && (
            <div className="rounded-lg bg-[#0f172a] border border-[#1F2937] p-4 space-y-2 animate-pulse">
              <div className="h-3.5 bg-[#1F2937] rounded w-2/3" />
              <div className="h-3.5 bg-[#1F2937] rounded w-5/6" />
              <div className="h-3.5 bg-[#1F2937] rounded w-1/2" />
            </div>
          )}

          {uiState === "answered" && response && (
            <AnswerCard
              response={response}
              onInspectResult={onInspectResult}
              onFollowUp={runQuestion}
            />
          )}

          {(uiState === "missing_parameter" ||
            uiState === "ambiguous" ||
            uiState === "unsupported" ||
            uiState === "unsafe" ||
            uiState === "unavailable" ||
            uiState === "error") && (
            <UnsupportedQuestionState
              response={response}
              errorMessage={queryError}
              onSelectAlternative={runQuestion}
            />
          )}
        </div>
      )}
    </section>
  );
}
