"use client";

import React, { useState } from "react";
import { useParams } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import {
  Check,
  Copy,
  Download,
  Loader2,
  ShieldAlert,
  ShieldCheck,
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

export default function VerifyCertificatePage() {
  const params = useParams<{ certId: string }>();
  const certId = params?.certId || "cert-demo-001";
  const [copied, setCopied] = useState(false);

  const { data, isLoading } = useQuery({
    queryKey: ["verify-cert", certId],
    queryFn: () => api.verifyCertificate(certId),
  });

  const copyHash = () => {
    if (!data?.verification_hash) return;
    navigator.clipboard.writeText(data.verification_hash);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (isLoading) {
    return (
      <div className="flex min-h-[400px] items-center justify-center gap-2 text-slate-500">
        <Loader2 className="h-5 w-5 animate-spin text-indigo-600" />
        Validating SHA-256 cryptographic signature &amp; audit trail...
      </div>
    );
  }

  const isAuthentic = Boolean(data?.verified);

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      {/* Official Verification Banner */}
      <div
        className={`rounded-3xl border p-8 shadow-sm ${
          isAuthentic
            ? "border-emerald-200 bg-gradient-to-br from-emerald-50 via-white to-emerald-50/40"
            : "border-rose-200 bg-gradient-to-br from-rose-50 via-white to-rose-50/40"
        }`}
      >
        <div className="flex flex-col gap-5 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-start gap-4">
            <div
              className={`flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl ${
                isAuthentic
                  ? "bg-emerald-600 text-white shadow-md shadow-emerald-600/30"
                  : "bg-rose-600 text-white"
              }`}
            >
              {isAuthentic ? (
                <ShieldCheck className="h-8 w-8" />
              ) : (
                <ShieldAlert className="h-8 w-8" />
              )}
            </div>
            <div>
              <Badge
                variant={isAuthentic ? "success" : "danger"}
                className="mb-1.5 text-xs"
              >
                {data?.status_label || "Unverified"}
              </Badge>
              <h1 className="text-2xl font-bold text-slate-900">
                {isAuthentic
                  ? "Official University Credential Verified"
                  : "Credential Could Not Be Verified"}
              </h1>
              <p className="mt-1 text-sm text-slate-600">
                Certificate ID:{" "}
                <code className="font-mono font-semibold text-slate-900">
                  {certId}
                </code>
              </p>
            </div>
          </div>

          {isAuthentic && (
            <a
              href={api.certificateDownloadUrl(certId)}
              target="_blank"
              rel="noreferrer"
            >
              <Button variant="success">
                <Download className="h-4 w-4" />
                Download Official PDF
              </Button>
            </a>
          )}
        </div>
      </div>

      {isAuthentic && data && (
        <>
          {/* Student & Credential Metadata */}
          <Card>
            <CardHeader>
              <CardTitle>Credential Details</CardTitle>
              <CardDescription>
                Cryptographically signed by CampusOS Smart University Registry
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-5">
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
                <div className="rounded-xl bg-slate-50 p-3.5">
                  <p className="text-xs text-slate-500">Student Name</p>
                  <p className="mt-0.5 text-sm font-semibold text-slate-900">
                    {data.student_name}
                  </p>
                </div>
                <div className="rounded-xl bg-slate-50 p-3.5">
                  <p className="text-xs text-slate-500">Roll Number</p>
                  <p className="mt-0.5 text-sm font-semibold text-slate-900">
                    {data.student_roll_no || "N/A"}
                  </p>
                </div>
                <div className="rounded-xl bg-slate-50 p-3.5">
                  <p className="text-xs text-slate-500">Department</p>
                  <p className="mt-0.5 text-sm font-semibold text-slate-900">
                    {data.department}
                  </p>
                </div>
                <div className="rounded-xl bg-slate-50 p-3.5">
                  <p className="text-xs text-slate-500">Issued Date</p>
                  <p className="mt-0.5 text-sm font-semibold text-slate-900">
                    {data.issued_at
                      ? new Date(data.issued_at).toLocaleDateString()
                      : "N/A"}
                  </p>
                </div>
              </div>

              {data.verification_hash && (
                <div className="rounded-xl border border-slate-200 bg-slate-900 p-4 text-slate-100">
                  <div className="flex items-center justify-between gap-2 mb-1.5">
                    <span className="text-[11px] font-semibold uppercase tracking-wider text-emerald-400">
                      SHA-256 Cryptographic Fingerprint (Hash Match Confirmed)
                    </span>
                    <button
                      type="button"
                      onClick={copyHash}
                      className="inline-flex items-center gap-1 rounded-lg bg-white/10 px-2.5 py-1 text-xs text-white hover:bg-white/20 cursor-pointer"
                    >
                      {copied ? (
                        <>
                          <Check className="h-3.5 w-3.5 text-emerald-400" />
                          Copied
                        </>
                      ) : (
                        <>
                          <Copy className="h-3.5 w-3.5" />
                          Copy Hash
                        </>
                      )}
                    </button>
                  </div>
                  <p className="font-mono text-xs break-all text-slate-300">
                    {data.verification_hash}
                  </p>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Full Chronological Approval & Audit Trail */}
          <Card>
            <CardHeader>
              <CardTitle>Verified Approval Chain &amp; Immutable Audit Trail</CardTitle>
              <CardDescription>
                Every departmental sign-off recorded chronologically from submission to issuance.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <ApprovalTimeline
                steps={data.approval_steps}
                auditLogs={data.audit_logs}
                defaultExpandAudit
              />
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}
