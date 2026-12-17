"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  CheckCircle2,
  CheckSquare,
  Download,
  ExternalLink,
  Loader2,
  XCircle,
} from "lucide-react";
import { api } from "@/lib/api";
import { ApprovalTimeline } from "@/components/ApprovalTimeline";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function AdminApprovalsPage() {
  const queryClient = useQueryClient();
  const [filter, setFilter] = useState<"pending" | "overdue" | "all">("pending");
  const [remarksMap, setRemarksMap] = useState<Record<string, string>>({});
  const [busyId, setBusyId] = useState<string | null>(null);

  const { data: requests, isLoading } = useQuery({
    queryKey: ["admin-requests", filter],
    queryFn: () =>
      api.listRequests(
        filter === "pending"
          ? { status: "pending" }
          : filter === "overdue"
            ? { overdue_only: true }
            : {}
      ),
  });

  const decideMutation = useMutation({
    mutationFn: ({
      requestId,
      stage,
      decision,
    }: {
      requestId: string;
      stage: string;
      decision: "approved" | "rejected";
    }) => {
      setBusyId(requestId);
      const approverId =
        stage === "Registrar" ? "user-registrar-01" : "user-faculty-01";
      return api.decideRequest(requestId, {
        approver_id: approverId,
        decision,
        remarks:
          remarksMap[requestId]?.trim() ||
          (decision === "approved"
            ? `Verified and approved by ${stage}.`
            : `Returned by ${stage} for additional review.`),
      });
    },
    onSuccess: () => {
      setBusyId(null);
      queryClient.invalidateQueries({ queryKey: ["admin-requests"] });
      queryClient.invalidateQueries({ queryKey: ["student-requests"] });
      queryClient.invalidateQueries({ queryKey: ["bottlenecks"] });
      queryClient.invalidateQueries({ queryKey: ["overview-requests"] });
      queryClient.invalidateQueries({ queryKey: ["overview-bottlenecks"] });
    },
    onError: () => setBusyId(null),
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold tracking-tight text-slate-900">
            <CheckSquare className="h-6 w-6 text-indigo-600" />
            Multi-Department Approval Queue
          </h1>
          <p className="text-sm text-slate-500">
            Approve requests across Department Coordinator and Registrar stages — final approval automatically mints a verifiable SHA-256 PDF certificate.
          </p>
        </div>

        <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white p-1 self-start">
          {(["pending", "overdue", "all"] as const).map((tab) => (
            <button
              key={tab}
              type="button"
              onClick={() => setFilter(tab)}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold capitalize transition-colors cursor-pointer ${
                filter === tab
                  ? "bg-indigo-600 text-white"
                  : "text-slate-600 hover:bg-slate-100"
              }`}
            >
              {tab === "overdue" ? "SLA Overdue" : tab}
            </button>
          ))}
        </div>
      </div>

      {isLoading && (
        <div className="flex items-center gap-2 py-8 text-sm text-slate-500">
          <Loader2 className="h-4 w-4 animate-spin" />
          Loading departmental queue...
        </div>
      )}

      {!isLoading && requests?.length === 0 && (
        <Card>
          <CardContent className="py-12 text-center text-sm text-slate-500">
            No requests match this filter. Great job keeping queues clear!
          </CardContent>
        </Card>
      )}

      <div className="space-y-4">
        {requests?.map((req) => (
          <Card
            key={req.id}
            className={req.is_overdue ? "border-rose-200" : undefined}
          >
            <CardHeader className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
              <div className="space-y-1">
                <div className="flex flex-wrap items-center gap-2">
                  <CardTitle className="capitalize">
                    {req.request_type.replace(/_/g, " ")}
                  </CardTitle>
                  <Badge
                    variant={
                      req.status === "approved"
                        ? "success"
                        : req.status === "rejected"
                          ? "danger"
                          : "warning"
                    }
                    className="capitalize"
                  >
                    {req.status}
                  </Badge>
                  {req.is_overdue && (
                    <Badge variant="danger">
                      <AlertTriangle className="h-3 w-3" />
                      {req.hours_overdue}h Overdue
                    </Badge>
                  )}
                </div>
                <CardDescription>
                  <span className="font-semibold text-slate-800">
                    {req.student_name}
                  </span>{" "}
                  ({req.student_roll_no || "N/A"} • {req.student_department}) —{" "}
                  {req.purpose}
                </CardDescription>
                <p className="text-xs text-slate-500">
                  Active Stage:{" "}
                  <span className="font-semibold text-indigo-700">
                    {req.current_stage}
                  </span>{" "}
                  • SLA Deadline: {new Date(req.sla_deadline).toLocaleString()}
                </p>
              </div>

              {req.certificate && (
                <div className="flex gap-2">
                  <a
                    href={api.certificateDownloadUrl(req.certificate.id)}
                    target="_blank"
                    rel="noreferrer"
                  >
                    <Button size="sm" variant="success">
                      <Download className="h-3.5 w-3.5" />
                      PDF
                    </Button>
                  </a>
                  <Link href={`/verify/${req.certificate.id}`}>
                    <Button size="sm" variant="outline">
                      Verify <ExternalLink className="h-3 w-3" />
                    </Button>
                  </Link>
                </div>
              )}
            </CardHeader>

            <CardContent className="space-y-4">
              {req.status === "pending" && (
                <div className="flex flex-col gap-3 rounded-xl border border-indigo-100 bg-indigo-50/40 p-4 sm:flex-row sm:items-center">
                  <input
                    type="text"
                    value={remarksMap[req.id] || ""}
                    onChange={(e) =>
                      setRemarksMap((prev) => ({
                        ...prev,
                        [req.id]: e.target.value,
                      }))
                    }
                    placeholder={`Add ${req.current_stage} approval remarks (optional)...`}
                    className="flex-1 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-sm focus:border-indigo-500 focus:outline-none"
                  />
                  <div className="flex items-center gap-2">
                    <Button
                      size="sm"
                      variant="success"
                      disabled={busyId === req.id}
                      onClick={() =>
                        decideMutation.mutate({
                          requestId: req.id,
                          stage: req.current_stage,
                          decision: "approved",
                        })
                      }
                    >
                      {busyId === req.id ? (
                        <Loader2 className="h-3.5 w-3.5 animate-spin" />
                      ) : (
                        <CheckCircle2 className="h-3.5 w-3.5" />
                      )}
                      Approve Stage
                    </Button>
                    <Button
                      size="sm"
                      variant="danger"
                      disabled={busyId === req.id}
                      onClick={() =>
                        decideMutation.mutate({
                          requestId: req.id,
                          stage: req.current_stage,
                          decision: "rejected",
                        })
                      }
                    >
                      <XCircle className="h-3.5 w-3.5" />
                      Reject
                    </Button>
                  </div>
                </div>
              )}

              <ApprovalTimeline
                steps={req.approval_steps}
                auditLogs={req.audit_logs}
              />
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
