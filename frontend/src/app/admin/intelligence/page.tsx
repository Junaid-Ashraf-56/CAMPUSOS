"use client";

import React from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Clock,
  Loader2,
  RefreshCw,
  Sparkles,
} from "lucide-react";
import { api } from "@/lib/api";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function AdminIntelligencePage() {
  const { data, isLoading, isFetching, refetch } = useQuery({
    queryKey: ["bottlenecks"],
    queryFn: () => api.getBottlenecks(),
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold tracking-tight text-slate-900">
            <Sparkles className="h-6 w-6 text-indigo-600" />
            Bottleneck Monitor &amp; Executive Intelligence
          </h1>
          <p className="text-sm text-slate-500">
            Automated SLA breach detection across campus departments with AI-generated executive performance reports.
          </p>
        </div>

        <Button onClick={() => refetch()} disabled={isFetching}>
          {isFetching ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <RefreshCw className="h-4 w-4" />
          )}
          Generate Executive Performance Report
        </Button>
      </div>

      {isLoading || !data ? (
        <div className="flex items-center gap-2 py-12 text-sm text-slate-500">
          <Loader2 className="h-4 w-4 animate-spin text-indigo-600" />
          Analyzing departmental SLA bottlenecks...
        </div>
      ) : (
        <>
          {/* Executive AI Report Card */}
          <Card className="border-indigo-200 bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 text-white">
            <CardHeader>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <Badge className="bg-indigo-500/20 text-indigo-200 border-indigo-400/30">
                  <Sparkles className="h-3 w-3" />
                  Executive Performance Report ({data.model_source})
                </Badge>
                <span className="text-xs text-slate-400">
                  Generated {new Date(data.generated_at).toLocaleString()}
                </span>
              </div>
              <CardTitle className="pt-2 text-white">
                Campus Approval Bottleneck Analysis
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-5">
              <p className="text-sm leading-relaxed text-slate-200 whitespace-pre-line">
                {data.executive_summary}
              </p>

              <div className="space-y-2">
                <p className="text-xs font-semibold uppercase tracking-wider text-indigo-300">
                  Recommended Executive Actions
                </p>
                <div className="grid grid-cols-1 gap-2.5 md:grid-cols-3">
                  {data.recommendations.map((rec, idx) => (
                    <div
                      key={idx}
                      className="rounded-xl border border-white/10 bg-white/5 p-3.5 text-xs leading-relaxed text-slate-200"
                    >
                      <CheckCircle2 className="mb-1.5 h-4 w-4 text-emerald-400" />
                      {rec}
                    </div>
                  ))}
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Department Bottleneck Breakdown */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <Card>
              <CardContent className="p-5">
                <p className="text-xs font-medium text-slate-500">
                  Total Overdue Requests
                </p>
                <p className="mt-1 text-2xl font-bold text-rose-600">
                  {data.total_overdue}
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-5">
                <p className="text-xs font-medium text-slate-500">
                  Average SLA Breach
                </p>
                <p className="mt-1 text-2xl font-bold text-amber-600">
                  {data.average_hours_overdue} hrs
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-5">
                <p className="text-xs font-medium text-slate-500">
                  Affected Departments
                </p>
                <p className="mt-1 text-2xl font-bold text-slate-900">
                  {data.department_breakdown.length}
                </p>
              </CardContent>
            </Card>
          </div>

          {data.department_breakdown.length > 0 && (
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              {data.department_breakdown.map((dept) => (
                <Card key={dept.department} className="border-rose-200/70">
                  <CardContent className="p-5 flex items-center justify-between">
                    <div>
                      <p className="text-sm font-bold text-slate-900">
                        {dept.department}
                      </p>
                      <p className="text-xs text-slate-500">
                        Average delay: {dept.avg_hours_overdue} hours past SLA
                      </p>
                    </div>
                    <Badge variant="danger" className="text-sm px-3 py-1">
                      {dept.overdue_count} overdue
                    </Badge>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}

          {/* Overdue Requests Table */}
          <Card>
            <CardHeader className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <CardTitle>Overdue Departmental Approvals</CardTitle>
                <CardDescription>
                  Requests currently exceeding their 48-hour institutional SLA deadline
                </CardDescription>
              </div>
              <Link href="/admin/approvals">
                <Button size="sm" variant="outline">
                  Resolve in Approval Queue <ArrowRight className="h-3.5 w-3.5" />
                </Button>
              </Link>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              {data.overdue_requests.length === 0 ? (
                <div className="py-8 text-center text-sm text-emerald-700 font-medium">
                  Zero SLA breaches! Every departmental queue is operating on schedule.
                </div>
              ) : (
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b border-slate-200 text-xs uppercase tracking-wider text-slate-500">
                      <th className="pb-3 pr-4">Student</th>
                      <th className="pb-3 pr-4">Request Type</th>
                      <th className="pb-3 pr-4">Stuck At Stage</th>
                      <th className="pb-3 pr-4">SLA Deadline</th>
                      <th className="pb-3 text-right">Delay</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {data.overdue_requests.map((item) => (
                      <tr key={item.request_id}>
                        <td className="py-3.5 pr-4">
                          <p className="font-semibold text-slate-900">
                            {item.student_name}
                          </p>
                          <p className="text-xs text-slate-500">
                            {item.student_roll_no || "N/A"}
                          </p>
                        </td>
                        <td className="py-3.5 pr-4 capitalize text-slate-700">
                          {item.request_type.replace(/_/g, " ")}
                        </td>
                        <td className="py-3.5 pr-4">
                          <Badge variant="warning">{item.current_stage}</Badge>
                        </td>
                        <td className="py-3.5 pr-4 text-xs text-slate-500">
                          {new Date(item.sla_deadline).toLocaleString()}
                        </td>
                        <td className="py-3.5 text-right">
                          <Badge variant="danger">
                            <Clock className="h-3 w-3" />
                            +{item.hours_overdue}h
                          </Badge>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}
