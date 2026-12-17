"use client";

import React from "react";
import type { AssistantSuggestion } from "../../types/assistant";

interface SuggestedQuestionsProps {
  suggestions: AssistantSuggestion[];
  disabled?: boolean;
  onSelect: (question: string) => void;
}

export default function SuggestedQuestions({ suggestions, disabled = false, onSelect }: SuggestedQuestionsProps) {
  if (!suggestions.length) return null;

  return (
    <div data-testid="assistant-suggestions" className="space-y-2">
      <p className="text-[11px] font-mono uppercase tracking-wider text-slate-400">
        Approved Suggested Questions ({suggestions.length})
      </p>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2">
        {suggestions.map((item) => (
          <button
            key={item.id}
            type="button"
            disabled={disabled}
            data-testid={`assistant-suggestion-${item.id}`}
            onClick={() => onSelect(item.question)}
            className="text-left rounded-lg border border-[#30363D] bg-[#161B22] hover:bg-[#1F2937] hover:border-cyan-500/40 disabled:opacity-50 disabled:cursor-not-allowed px-3 py-2 transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 min-w-0"
          >
            <span className="block text-[11px] font-mono text-cyan-300 break-words">{item.label}</span>
            <span className="block text-[11px] text-slate-400 mt-0.5 leading-snug break-words whitespace-normal">
              {item.question}
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}
