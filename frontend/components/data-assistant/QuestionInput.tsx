"use client";

import React from "react";
import { RotateCcw, Send } from "lucide-react";

interface QuestionInputProps {
  value: string;
  maxLength: number;
  disabled?: boolean;
  onChange: (value: string) => void;
  onSubmit: (question: string) => void;
  onReset: () => void;
}

export default function QuestionInput({
  value,
  maxLength,
  disabled = false,
  onChange,
  onSubmit,
  onReset,
}: QuestionInputProps) {
  const trimmedLen = value.trim().length;

  const handleFormSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (disabled || trimmedLen === 0) return;
    onSubmit(value.trim());
  };

  return (
    <form onSubmit={handleFormSubmit} className="space-y-2">
      <label htmlFor="assistant-question-input" className="sr-only">
        Ask a bounded Track A comparative question
      </label>
      <div className="flex flex-col sm:flex-row gap-2">
        <input
          id="assistant-question-input"
          data-testid="assistant-input"
          type="text"
          value={value}
          maxLength={maxLength}
          disabled={disabled}
          onChange={(e) => onChange(e.target.value)}
          placeholder="Ask about country/city rankings, AQI tiers, India mass share, RES-0001, method, or limitations..."
          className="flex-1 min-w-0 rounded-lg bg-[#0f172a] border border-[#30363D] px-3.5 py-2.5 text-xs sm:text-sm text-white placeholder-slate-500 focus:outline-none focus:border-cyan-400 focus:ring-1 focus:ring-cyan-400 disabled:opacity-50"
        />
        <div className="flex gap-2 shrink-0">
          <button
            type="submit"
            data-testid="assistant-submit"
            disabled={disabled || trimmedLen === 0}
            className="inline-flex items-center justify-center gap-1.5 px-4 py-2.5 rounded-lg bg-cyan-500/20 border border-cyan-500/50 text-xs font-mono text-cyan-200 hover:bg-cyan-500/30 disabled:opacity-40 disabled:cursor-not-allowed focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400"
          >
            <Send className="w-3.5 h-3.5" aria-hidden="true" />
            Ask
          </button>
          <button
            type="button"
            data-testid="assistant-reset"
            onClick={onReset}
            disabled={disabled}
            aria-label="Clear assistant answer"
            className="inline-flex items-center justify-center gap-1.5 px-3 py-2.5 rounded-lg bg-[#161B22] border border-[#30363D] text-xs font-mono text-slate-300 hover:bg-[#1F2937] hover:text-white disabled:opacity-40 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400"
          >
            <RotateCcw className="w-3.5 h-3.5" aria-hidden="true" />
            <span className="hidden sm:inline">Reset</span>
          </button>
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] font-mono text-slate-500">
        <span>Bounded Track A comparative scope only · No forecasts, health advisories, or raw CSV dumps.</span>
        <span>
          {value.length}/{maxLength} chars
        </span>
      </div>
    </form>
  );
}
