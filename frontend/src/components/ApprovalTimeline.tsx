"use client";

import React, { useState } from "react";
import {
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Clock,
  History,
  XCircle,
} from "lucide-react";
import type { ApprovalStep, AuditLog } from "@/lib/types";
import { cn } from "@/lib/utils";

interface ApprovalTimelineProps {
  steps: ApprovalStep[];
  auditLogs: AuditLog[];
  defaultExpandAudit?: boolean;
}

export function ApprovalTimeline({
  steps,
  auditLogs,
  defaultExpandAudit = false,
}: ApprovalTimelineProps) {
  const [showAudit, setShowAudit] = useState(defaultExpandAudit);

  return (
    <div className="space-y-4">
      {/* Multi-stage visual pipeline */}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        {steps.map((step) => {
          const isApproved = step.status === "approved";
          const isRejected = step.status === "rejected";
          return (
            <div
              key={step.id}
              className={cn(
                "flex items-start gap-3 rounded-xl border p-3.5 transition-colors",
                isApproved && "border-emerald-200 bg-emerald-50/60",
                isRejected && "border-rose-200 bg-rose-50/60",
                !isApproved && !isRejected && "border-slate-200 bg-slate-50/70"
              )}
            >
              <div className="mt-0.5 shrink-0">
                {isApproved ? (
                  <CheckCircle2 className="h-5 w-5 text-emerald-600" />
                ) : isRejected ? (
                  <XCircle className="h-5 w-5 text-rose-600" />
                ) : (
                  <Clock className="h-5 w-5 text-amber-500" />
                )}
              </div>
              <div className="min-w-0 flex-1">
                <div className="flex items-center justify-between gap-2">
                  <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Stage {step.step_order}
                  </p>
                  <span
                    className={cn(
                      "rounded-full px-2 py-0.5 text-[11px] font-semibold capitalize",
                      isApproved && "bg-emerald-100 text-emerald-800",
                      isRejected && "bg-rose-100 text-rose-800",
                      !isApproved && !isRejected && "bg-amber-100 text-amber-800"
                    )}
                  >
                    {step.status}
                  </span>
                </div>
                <p className="text-sm font-semibold text-slate-900">
                  {step.department}
                </p>
                {step.approver_name && (
                  <p className="text-xs text-slate-600">
                    By {step.approver_name}
                  </p>
                )}
                {step.remarks && (
                  <p className="mt-1 text-xs text-slate-600 italic">
                    &ldquo;{step.remarks}&rdquo;
                  </p>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Expandable Immutable Audit Trail */}
      <div className="rounded-xl border border-slate-200/80 bg-slate-50/60">
        <button
          type="button"
          onClick={() => setShowAudit((v) => !v)}
          className="flex w-full items-center justify-between px-4 py-2.5 text-xs font-semibold text-slate-700 hover:text-slate-900 cursor-pointer"
        >
          <span className="flex items-center gap-2">
            <History className="h-3.5 w-3.5 text-indigo-600" />
            Immutable Audit Trail ({auditLogs.length} events)
          </span>
          {showAudit ? (
            <ChevronUp className="h-4 w-4" />
          ) : (
            <ChevronDown className="h-4 w-4" />
          )}
        </button>

        {showAudit && (
          <div className="border-t border-slate-200/70 px-4 py-3 space-y-2.5">
            {auditLogs.map((log) => (
              <div
                key={log.id}
                className="flex flex-wrap items-start justify-between gap-2 text-xs border-l-2 border-indigo-400 pl-3"
              >
                <div>
                  <span className="font-semibold text-slate-900">
                    {log.action.replace(/_/g, " ")}
                  </span>
                  <span className="text-slate-500">
                    {" "}
                    — {log.actor_name || "CampusOS System"}
                  </span>
                </div>
                <span className="font-mono text-[11px] text-slate-500">
                  {new Date(log.timestamp).toLocaleString()}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
