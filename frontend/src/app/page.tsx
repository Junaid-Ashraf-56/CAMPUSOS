"use client";

import React from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  Bot,
  Building2,
  CheckCircle2,
  FileCheck2,
  ShieldCheck,
  Sparkles,
  TrendingUp,
} from "lucide-react";
import { api } from "@/lib/api";
import { useRole } from "@/components/Providers";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

export default function OverviewDashboardPage() {
  const { persona, setRole } = useRole();

  const { data: requests } = useQuery({
    queryKey: ["overview-requests"],
    queryFn: () => api.listRequests(),
  });
  const { data: academics } = useQuery({
    queryKey: ["overview-academics"],
    queryFn: () => api.getAtRiskAnalytics(),
  });
  const { data: forecast } = useQuery({
    queryKey: ["overview-forecast"],
    queryFn: () => api.getWorkloadForecast("Registrar", 14),
  });
  const { data: bottlenecks } = useQuery({
    queryKey: ["overview-bottlenecks"],
    queryFn: () => api.getBottlenecks(),
  });

  const approvedCount =
    requests?.filter((r) => r.status === "approved").length ?? 0;

  return (
    <div className="space-y-8">
      {/* Hero Banner */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 p-8 text-white shadow-lg">
        <div className="relative z-10 flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div className="max-w-2xl space-y-3">
            <div className="inline-flex items-center gap-2 rounded-full border border-indigo-400/30 bg-indigo-500/20 px-3 py-1 text-xs font-medium text-indigo-200">
              <Sparkles className="h-3.5 w-3.5" />
              Active View: {persona.name} ({persona.role.toUpperCase()})
            </div>
            <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">
              Paperless Smart Campus, Powered by Predictive &amp; Generative AI
            </h1>
            <p className="text-sm text-slate-300 leading-relaxed sm:text-base">
              CampusOS eliminates manual paperwork, fragmented approvals, and reactive operations
              across Students, Faculty, and University Administration — with SHA-256 verifiable
              PDF credentials, real-time at-risk intervention, conflict-free booking, and 14-day
              workload forecasting.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <Link href="/student/requests" onClick={() => setRole("student")}>
              <Button size="lg" className="bg-white text-slate-900 hover:bg-indigo-50">
                <FileCheck2 className="h-4 w-4 text-indigo-600" />
                Request Certificate
              </Button>
            </Link>
            <Link href="/verify/cert-demo-001">
              <Button
                size="lg"
                variant="outline"
                className="border-white/25 bg-white/10 text-white hover:bg-white/20 hover:text-white"
              >
                <ShieldCheck className="h-4 w-4 text-emerald-400" />
                Verify Live QR Cert
              </Button>
            </Link>
          </div>
        </div>
      </div>

      {/* Live KPI Strip */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardContent className="p-5 flex items-center justify-between">
            <div>
              <p className="text-xs font-medium text-slate-500">Digital Requests</p>
              <p className="mt-1 text-2xl font-bold text-slate-900">
                {requests?.length ?? "—"}
              </p>
              <p className="mt-1 text-xs text-emerald-600 font-medium">
                {approvedCount} verifiable cert(s) issued
              </p>
            </div>
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600">
              <FileCheck2 className="h-5 w-5" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-5 flex items-center justify-between">
            <div>
              <p className="text-xs font-medium text-slate-500">High-Risk Students</p>
              <p className="mt-1 text-2xl font-bold text-rose-600">
                {academics?.high_risk_count ?? "—"}
              </p>
              <p className="mt-1 text-xs text-slate-500">
                Out of {academics?.total_students ?? 10} tracked students
              </p>
            </div>
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-rose-50 text-rose-600">
              <Activity className="h-5 w-5" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-5 flex items-center justify-between">
            <div>
              <p className="text-xs font-medium text-slate-500">Overcrowding Peaks</p>
              <p className="mt-1 text-2xl font-bold text-amber-600">
                {forecast?.overcrowded_days_count ?? "—"} days
              </p>
              <p className="mt-1 text-xs text-slate-500">
                Next 14 days (Registrar Office)
              </p>
            </div>
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-amber-50 text-amber-600">
              <TrendingUp className="h-5 w-5" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-5 flex items-center justify-between">
            <div>
              <p className="text-xs font-medium text-slate-500">SLA Bottlenecks</p>
              <p className="mt-1 text-2xl font-bold text-slate-900">
                {bottlenecks?.total_overdue ?? "—"}
              </p>
              <p className="mt-1 text-xs text-rose-600 font-medium">
                Avg {bottlenecks?.average_hours_overdue ?? 0}h overdue
              </p>
            </div>
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-slate-100 text-slate-700">
              <AlertTriangle className="h-5 w-5" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* 4 Core Modules Launchpad */}
      <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
        <Card className="group hover:border-indigo-300 transition-colors">
          <CardHeader>
            <div className="flex items-center justify-between">
              <Badge variant="info">Module 1 • Student &amp; Admin</Badge>
              <CheckCircle2 className="h-5 w-5 text-emerald-500" />
            </div>
            <CardTitle className="pt-2">Digital Administrative Workflows</CardTitle>
            <CardDescription>
              Automated fee &amp; disciplinary eligibility checks, two-stage digital sign-off,
              immutable audit trails, and SHA-256 QR verifiable PDF certificates.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-2">
            <Link href="/student/requests" onClick={() => setRole("student")}>
              <Button size="sm">
                Student Requests <ArrowRight className="h-3.5 w-3.5" />
              </Button>
            </Link>
            <Link href="/admin/approvals" onClick={() => setRole("admin")}>
              <Button size="sm" variant="outline">
                Admin Approval Queue
              </Button>
            </Link>
          </CardContent>
        </Card>

        <Card className="group hover:border-indigo-300 transition-colors">
          <CardHeader>
            <div className="flex items-center justify-between">
              <Badge variant="success">Module 2 • Faculty</Badge>
              <Building2 className="h-5 w-5 text-indigo-500" />
            </div>
            <CardTitle className="pt-2">Smart Academic &amp; Resource Management</CardTitle>
            <CardDescription>
              Real-time GPA &amp; attendance at-risk detection with AI-generated intervention plans,
              plus conflict-free classroom, lab, and equipment booking.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-2">
            <Link href="/faculty/analytics" onClick={() => setRole("faculty")}>
              <Button size="sm">
                At-Risk Analytics <ArrowRight className="h-3.5 w-3.5" />
              </Button>
            </Link>
            <Link href="/faculty/resources" onClick={() => setRole("faculty")}>
              <Button size="sm" variant="outline">
                Resource Booking
              </Button>
            </Link>
          </CardContent>
        </Card>

        <Card className="group hover:border-indigo-300 transition-colors">
          <CardHeader>
            <div className="flex items-center justify-between">
              <Badge variant="warning">Module 3 • Operations</Badge>
              <TrendingUp className="h-5 w-5 text-amber-500" />
            </div>
            <CardTitle className="pt-2">Predictive Campus Operations</CardTitle>
            <CardDescription>
              Time-series workload forecasting trained on 180 days of campus history to predict
              registration &amp; exam spikes and recommend balanced staffing.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Link href="/admin/forecast" onClick={() => setRole("admin")}>
              <Button size="sm">
                Open 14-Day Forecast <ArrowRight className="h-3.5 w-3.5" />
              </Button>
            </Link>
          </CardContent>
        </Card>

        <Card className="group hover:border-indigo-300 transition-colors">
          <CardHeader>
            <div className="flex items-center justify-between">
              <Badge variant="danger">Module 4 • GenAI &amp; Intelligence</Badge>
              <Bot className="h-5 w-5 text-violet-600" />
            </div>
            <CardTitle className="pt-2">Policy RAG Assistant &amp; Bottleneck AI</CardTitle>
            <CardDescription>
              Ask verified university policy questions with pgvector document citations, and monitor
              overdue departmental SLA bottlenecks with executive AI reports.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-2">
            <Link href="/student/assistant" onClick={() => setRole("student")}>
              <Button size="sm">
                Policy AI Chat <ArrowRight className="h-3.5 w-3.5" />
              </Button>
            </Link>
            <Link href="/admin/intelligence" onClick={() => setRole("admin")}>
              <Button size="sm" variant="outline">
                Bottleneck Monitor
              </Button>
            </Link>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
