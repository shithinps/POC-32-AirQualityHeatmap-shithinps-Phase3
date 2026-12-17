"use client";

import React from "react";
import { AlertTriangle, Info, ShieldX } from "lucide-react";
import type { AssistantQueryResponse } from "../../types/assistant";

interface UnsupportedQuestionStateProps {
  response?: AssistantQueryResponse | null;
  errorMessage?: string | null;
  onSelectAlternative: (question: string) => void;
}

export default function UnsupportedQuestionState({
  response,
  errorMessage,
  onSelectAlternative,
}: UnsupportedQuestionStateProps) {
  const status = errorMessage ? "error" : response?.status || "unsupported";
  const isUnsafe = status === "unsafe";
  const isError = status === "error";

  const wrapperClass = isUnsafe || isError
    ? "bg-rose-500/10 border-rose-500/40 text-rose-100"
    : "bg-amber-500/10 border-amber-500/40 text-amber-100";

  const heading =
    status === "unsafe"
      ? "Unsafe Request Blocked"
      : status === "missing_parameter"
      ? "Additional Detail Required"
      : status === "ambiguous"
      ? "Clarification Needed"
      : status === "unavailable"
      ? "Information Not Available in Approved Snapshot"
      : status === "error"
      ? "Assistant Service Error"
      : "Outside Approved Track A Scope";

  const message =
    errorMessage ||
    response?.answer ||
    "This question cannot be answered from the approved comparative outputs.";

  const alternatives = response?.suggested_follow_ups || [];

  return (
    <div
      role="alert"
      data-testid="assistant-non-answer"
      className={`rounded-xl border p-4 space-y-3 text-xs ${wrapperClass}`}
    >
      <div className="flex items-start gap-2.5">
        {isUnsafe || isError ? (
          <ShieldX className="w-4 h-4 text-rose-300 shrink-0 mt-0.5" aria-hidden="true" />
        ) : status === "unsupported" ? (
          <Info className="w-4 h-4 text-amber-300 shrink-0 mt-0.5" aria-hidden="true" />
        ) : (
          <AlertTriangle className="w-4 h-4 text-amber-300 shrink-0 mt-0.5" aria-hidden="true" />
        )}
        <div className="space-y-1 min-w-0">
          <p className="font-mono text-[11px] uppercase tracking-wider">{heading}</p>
          <p className="text-sm leading-relaxed break-words">{message}</p>
          {response?.missing_parameter && (
            <p className="font-mono text-[11px] opacity-80">Required parameter: {response.missing_parameter}</p>
          )}
        </div>
      </div>

      {response?.limitation && (
        <p className="text-[11px] opacity-80 border-t border-white/10 pt-2 break-words">{response.limitation}</p>
      )}

      {alternatives.length > 0 && (
        <div className="space-y-1.5">
          <span className="block font-mono text-[10px] uppercase tracking-wider opacity-85">
            Supported Alternatives
          </span>
          <div className="flex flex-wrap gap-2">
            {alternatives.map((q, idx) => (
              <button
                key={idx}
                type="button"
                data-testid={`assistant-followup-${idx}`}
                onClick={() => onSelectAlternative(q)}
                className="text-left text-[11px] px-2.5 py-1 rounded-md bg-black/30 border border-white/20 hover:bg-black/50 break-words whitespace-normal focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400"
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
