"use client";

import React from "react";
import { ArrowRight } from "lucide-react";
import type { AssistantEvidenceReference } from "../../types/assistant";

interface EvidenceReferencesProps {
  references: AssistantEvidenceReference[];
  onInspectResult?: (resultId: string) => void;
}

export default function EvidenceReferences({ references, onInspectResult }: EvidenceReferencesProps) {
  if (!references.length) return null;

  return (
    <div data-testid="assistant-evidence-list" className="space-y-2">
      <h4 className="text-[11px] font-mono uppercase tracking-wider text-slate-300">
        Evidence References ({references.length})
      </h4>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
        {references.map((ref, idx) => {
          const canOpen = Boolean(ref.result_id && onInspectResult);
          return (
            <div
              key={`${ref.result_id ?? "none"}-${ref.record_id ?? "none"}-${idx}`}
              className="rounded-lg bg-[#0f172a] border border-[#1F2937] p-2.5 text-xs space-y-1.5 min-w-0"
            >
              <div className="flex flex-wrap items-center justify-between gap-1.5">
                <span className="font-mono text-cyan-300 break-words min-w-0">{ref.label}</span>
                {canOpen && ref.result_id && (
                  <button
                    type="button"
                    data-testid={`assistant-evidence-${ref.result_id}`}
                    onClick={() => onInspectResult?.(ref.result_id as string)}
                    className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-cyan-500/15 border border-cyan-500/40 text-[10px] font-mono text-cyan-200 hover:bg-cyan-500/25 shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400"
                  >
                    Open {ref.result_id}
                    <ArrowRight className="w-3 h-3" aria-hidden="true" />
                  </button>
                )}
              </div>

              {ref.contribution !== null && ref.contribution !== undefined && (
                <p className="text-[11px] text-slate-400 break-words">{String(ref.contribution)}</p>
              )}

              <div className="flex flex-wrap gap-1.5 font-mono text-[10px] text-slate-500">
                {ref.group_key && <span className="break-all">{ref.group_key}</span>}
                {ref.record_id && <span>record: {ref.record_id}</span>}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
