"use client";

import React from "react";
import type { AssistantQueryResponse } from "../../types/assistant";
import EvidenceReferences from "./EvidenceReferences";
import LimitationNotice from "./LimitationNotice";

interface AnswerCardProps {
  response: AssistantQueryResponse;
  onInspectResult?: (resultId: string) => void;
  onFollowUp: (question: string) => void;
}

export default function AnswerCard({ response, onInspectResult, onFollowUp }: AnswerCardProps) {
  const { metadata } = response;
  const qualityClass =
    metadata.quality_status === "validated"
      ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/40"
      : metadata.quality_status === "conditional"
      ? "bg-amber-500/15 text-amber-300 border-amber-500/40"
      : "bg-rose-500/15 text-rose-300 border-rose-500/40";

  return (
    <article
      data-testid="assistant-answer-card"
      className="rounded-xl bg-[#0f172a]/80 border border-cyan-500/30 p-4 space-y-4"
    >
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#1F2937] pb-2.5">
        <div className="flex flex-wrap items-center gap-2 font-mono text-[10px]">
          <span className="px-2 py-0.5 rounded bg-cyan-500/15 border border-cyan-500/40 text-cyan-300 uppercase">
            {response.intent || "grounded"}
          </span>
          <span className={`px-2 py-0.5 rounded border uppercase ${qualityClass}`}>
            {metadata.quality_status || "validated"}
          </span>
          <span
            data-testid="assistant-versions"
            className="px-2 py-0.5 rounded bg-[#161B22] border border-[#30363D] text-slate-300"
          >
            data v{metadata.data_version || "—"} · method v{metadata.method_version || "—"}
          </span>
        </div>
        <span className="font-mono text-[10px] text-slate-500">{response.answer_id}</span>
      </div>

      <p className="text-sm text-slate-100 leading-relaxed break-words">{response.answer}</p>

      {response.key_values.length > 0 && (
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2">
          {response.key_values.map((kv, idx) => (
            <div
              key={`${kv.name}-${idx}`}
              className="rounded-lg bg-[#161B22] border border-[#30363D] px-3 py-2 font-mono min-w-0"
            >
              <span className="block text-[10px] text-slate-400 break-words">{kv.name}</span>
              <span className="block text-sm font-bold text-cyan-300 mt-0.5">
                {kv.value !== null && kv.value !== undefined ? String(kv.value) : "N/A"}
                {kv.unit ? <span className="text-[10px] font-normal text-slate-400 ml-1">{kv.unit}</span> : null}
              </span>
            </div>
          ))}
        </div>
      )}

      <EvidenceReferences references={response.evidence_references} onInspectResult={onInspectResult} />

      <LimitationNotice
        limitation={response.limitation}
        isStale={metadata.is_stale}
        staleReasons={metadata.stale_reasons}
      />

      {response.suggested_follow_ups.length > 0 && (
        <div className="space-y-1.5 pt-1">
          <span className="block text-[10px] font-mono uppercase tracking-wider text-slate-400">
            Supported Follow-Ups
          </span>
          <div className="flex flex-wrap gap-2">
            {response.suggested_follow_ups.map((q, idx) => (
              <button
                key={idx}
                type="button"
                data-testid={`assistant-followup-${idx}`}
                onClick={() => onFollowUp(q)}
                className="text-left text-[11px] px-2.5 py-1 rounded-md border border-[#30363D] bg-[#161B22] text-slate-200 hover:border-cyan-500/40 hover:text-cyan-200 break-words whitespace-normal focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400"
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      )}
    </article>
  );
}
