"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";

interface TopbarProps {
  totalStations?: number;
  totalOperators?: number;
  totalCountries?: number;
  activeStations?: number;
  onOpenAbout?: () => void;
}

export function Topbar({
  totalStations = 1800,
  activeStations,
  onOpenAbout = () => {},
}: TopbarProps) {
  const pathname = usePathname();
  const displayCount = activeStations ?? totalStations;
  const isIntelligence = pathname?.startsWith("/data-intelligence");

  return (
    <header className="absolute top-0 left-0 right-0 z-30 h-14 bg-[#0a0e14]/90 backdrop-blur-md border-b border-[#1f2937] px-3 sm:px-6 flex items-center justify-between gap-2">
      <div className="flex items-center gap-2 sm:gap-3 min-w-0">
        <div className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse shrink-0" />
        <h1 className="text-xs sm:text-sm font-semibold tracking-wide text-white truncate">
          AIR QUALITY HEATMAP
        </h1>
        <span className="text-[10px] text-gray-400 font-mono hidden lg:inline shrink-0">
          GLOBAL MONITORING NETWORK
        </span>
      </div>

      <nav aria-label="Primary navigation" className="flex items-center gap-1 sm:gap-2 shrink-0">
        <Link
          href="/"
          className={`text-[11px] sm:text-xs font-mono px-2 sm:px-3 py-1 rounded-md border transition whitespace-nowrap focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400 ${
            !isIntelligence
              ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/40"
              : "bg-transparent text-gray-300 border-[#30363d] hover:bg-[#161b22] hover:text-white"
          }`}
        >
          Operational View
        </Link>
        <Link
          href="/data-intelligence"
          className={`text-[11px] sm:text-xs font-mono px-2 sm:px-3 py-1 rounded-md border transition whitespace-nowrap focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400 ${
            isIntelligence
              ? "bg-cyan-500/15 text-cyan-300 border-cyan-500/40"
              : "bg-transparent text-gray-300 border-[#30363d] hover:bg-[#161b22] hover:text-white"
          }`}
        >
          Data Intelligence
        </Link>
      </nav>

      <div className="flex items-center gap-3 sm:gap-5 shrink-0">
        <div className="hidden md:flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-emerald-400" />
          <span className="text-xs font-mono text-emerald-400 font-medium">
            ONLINE
          </span>
        </div>

        <div className="hidden sm:flex flex-col items-end">
          <span className="text-[9px] font-mono uppercase text-gray-400">
            STATIONS
          </span>
          <span
            suppressHydrationWarning
            className="text-xs font-bold font-mono tracking-wider text-white"
          >
            {displayCount?.toLocaleString()}
          </span>
        </div>

        <button
          type="button"
          onClick={onOpenAbout}
          className="text-xs px-2.5 py-1 rounded bg-[#161b22] hover:bg-[#1f2937] text-gray-300 border border-[#30363d] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400"
        >
          Info
        </button>
      </div>
    </header>
  );
}
