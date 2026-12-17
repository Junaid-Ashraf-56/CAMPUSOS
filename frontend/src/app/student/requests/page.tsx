"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  CheckCircle2,
  Download,
  ExternalLink,
  FileText,
  Loader2,
  PlusCircle,
  ShieldCheck,
  Sparkles,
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

export default function StudentRequestsPage() {
  const queryClient = useQueryClient();
  const [requestType, setRequestType] = useState("character_certificate");
  const [purpose, setPurpose] = useState(
    "Graduate School & Merit Scholarship Application"
  );
  const [feedback, setFeedback] = useState<string | null>(null);

  const { data: requests, isLoading } = useQuery({
    queryKey: ["student-requests", "user-student-01"],
    queryFn: () => api.listRequests({ student_id: "user-student-01" }),
  });

  const submitMutation = useMutation({
    mutationFn: () =>
      api.submitRequest({
        student_id: "user-student-01",
        request_type: requestType,
        purpose,
      }),
    onSuccess: (created) => {
      setFeedback(
        `Request submitted! Automatically verified eligibility and routed to ${created.current_stage}.`
      );
      queryClient.invalidateQueries({ queryKey: ["student-requests"] });
      queryClient.invalidateQueries({ queryKey: ["admin-requests"] });
    },
    onError: (err: Error) => {
      setFeedback(`Submission blocked: ${err.message}`);
    },
  });

  return (
    <div className="space-y-8">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Digital Administrative Requests
          </h1>
          <p className="text-sm text-slate-500">
            Submit paperless applications with instant automated eligibility checks and verifiable PDF credentials.
          </p>
        </div>
        <Badge variant="info" className="self-start sm:self-auto px-3 py-1">
          Student: Aisha Khan (CS-2023-041)
        </Badge>
      </div>

      {/* Submission Card */}
      <Card className="border-indigo-200/70 bg-gradient-to-br from-white to-indigo-50/30">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <PlusCircle className="h-5 w-5 text-indigo-600" />
            New Paperless Application
          </CardTitle>
          <CardDescription>
            CampusOS automatically verifies your tuition fee and disciplinary standing before routing.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-5">
          {/* Live Automated Eligibility Badges */}
          <div className="flex flex-wrap items-center gap-3 rounded-xl border border-emerald-200/80 bg-emerald-50/70 px-4 py-3">
            <span className="text-xs font-semibold uppercase tracking-wider text-emerald-900">
              Live Automated Eligibility Check:
            </span>
            <Badge variant="success">
              <CheckCircle2 className="h-3.5 w-3.5" />
              Tuition Fee Cleared
            </Badge>
            <Badge variant="success">
              <CheckCircle2 className="h-3.5 w-3.5" />
              Disciplinary Record Clear
            </Badge>
            <Badge variant="outline" className="text-emerald-800 border-emerald-200">
              48h SLA Guarantee
            </Badge>
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-700">
                Application Type
              </label>
              <select
                value={requestType}
                onChange={(e) => setRequestType(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-sm text-slate-900 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
              >
                <option value="character_certificate">Character Certificate</option>
                <option value="transcript">Official Transcript</option>
                <option value="leave">Medical / Academic Leave</option>
              </select>
            </div>
            <div className="md:col-span-2">
              <label className="mb-1.5 block text-xs font-semibold text-slate-700">
                Purpose / Notes
              </label>
              <input
                type="text"
                value={purpose}
                onChange={(e) => setPurpose(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-sm text-slate-900 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
                placeholder="Reason for requesting this credential..."
              />
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <Button
              size="lg"
              onClick={() => submitMutation.mutate()}
              disabled={submitMutation.isPending || !purpose.trim()}
            >
              {submitMutation.isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Sparkles className="h-4 w-4" />
              )}
              Request{" "}
              {requestType === "character_certificate"
                ? "Character Certificate"
                : requestType === "transcript"
                  ? "Official Transcript"
                  : "Leave Approval"}
            </Button>

            {feedback && (
              <span className="text-sm font-medium text-indigo-700">
                {feedback}
              </span>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Request History & Multi-Stage Trackers */}
      <div className="space-y-4">
        <h2 className="text-lg font-semibold text-slate-900">
          Your Applications &amp; Verifiable Credentials
        </h2>

        {isLoading && (
          <div className="flex items-center gap-2 text-sm text-slate-500">
            <Loader2 className="h-4 w-4 animate-spin" />
            Loading your applications...
          </div>
        )}

        {requests?.map((req) => (
          <Card key={req.id}>
            <CardHeader className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
              <div className="space-y-1">
                <div className="flex flex-wrap items-center gap-2">
                  <FileText className="h-4 w-4 text-indigo-600" />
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
                </div>
                <CardDescription>{req.purpose}</CardDescription>
                <p className="text-xs text-slate-500">
                  Submitted {new Date(req.created_at).toLocaleString()} • Current Stage:{" "}
                  <span className="font-semibold text-slate-700">
                    {req.current_stage}
                  </span>
                </p>
              </div>

              {req.certificate && (
                <div className="flex flex-wrap gap-2">
                  <a
                    href={api.certificateDownloadUrl(req.certificate.id)}
                    target="_blank"
                    rel="noreferrer"
                  >
                    <Button variant="success" size="sm">
                      <Download className="h-4 w-4" />
                      Download Verifiable PDF
                    </Button>
                  </a>
                  <Link href={`/verify/${req.certificate.id}`}>
                    <Button variant="outline" size="sm">
                      <ShieldCheck className="h-4 w-4 text-emerald-600" />
                      Verify Online
                      <ExternalLink className="h-3 w-3" />
                    </Button>
                  </Link>
                </div>
              )}
            </CardHeader>

            <CardContent className="space-y-4">
              {req.certificate && (
                <div className="rounded-xl border border-emerald-200 bg-emerald-50/50 px-4 py-2.5 text-xs text-emerald-900 flex flex-wrap items-center justify-between gap-2">
                  <span className="font-semibold">
                    SHA-256 Fingerprint:{" "}
                    <code className="font-mono text-[11px] bg-white px-2 py-0.5 rounded border border-emerald-200">
                      {req.certificate.verification_hash.slice(0, 32)}...
                    </code>
                  </span>
                  <span>Certificate ID: {req.certificate.id}</span>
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
