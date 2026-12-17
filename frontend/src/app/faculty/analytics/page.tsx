"use client";

import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Activity,
  AlertTriangle,
  BookOpen,
  CheckCircle2,
  Loader2,
  Sparkles,
  X,
} from "lucide-react";
import { api } from "@/lib/api";
import type { SupportPlan } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function FacultyAnalyticsPage() {
  const queryClient = useQueryClient();
  const [riskFilter, setRiskFilter] = useState<string>("all");
  const [activePlan, setActivePlan] = useState<SupportPlan | null>(null);
  const [generatingFor, setGeneratingFor] = useState<string | null>(null);

  const { data, isLoading } = useQuery({
    queryKey: ["faculty-analytics", riskFilter],
    queryFn: () =>
      api.getAtRiskAnalytics(riskFilter === "all" ? undefined : riskFilter),
  });

  const planMutation = useMutation({
    mutationFn: (studentId: string) => {
      setGeneratingFor(studentId);
      return api.generateSupportPlan(studentId);
    },
    onSuccess: (plan) => {
      setActivePlan(plan);
      setGeneratingFor(null);
      queryClient.invalidateQueries({ queryKey: ["faculty-analytics"] });
    },
    onError: () => {
      setGeneratingFor(null);
    },
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold tracking-tight text-slate-900">
            <Activity className="h-6 w-6 text-indigo-600" />
            At-Risk Student Monitor &amp; AI Support Plans
          </h1>
          <p className="text-sm text-slate-500">
            Real-time GPA and attendance tracking with automated risk flags (&lt; 75% attendance or GPA &lt; 2.50).
          </p>
        </div>

        <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white p-1">
          {["all", "high", "medium", "low"].map((lvl) => (
            <button
              key={lvl}
              type="button"
              onClick={() => setRiskFilter(lvl)}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold capitalize transition-colors cursor-pointer ${
                riskFilter === lvl
                  ? "bg-indigo-600 text-white"
                  : "text-slate-600 hover:bg-slate-100"
              }`}
            >
              {lvl}
            </button>
          ))}
        </div>
      </div>

      {/* Summary KPIs */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-4">
        <Card>
          <CardContent className="p-5">
            <p className="text-xs font-medium text-slate-500">High-Risk Students</p>
            <p className="mt-1 text-2xl font-bold text-rose-600">
              {data?.high_risk_count ?? "—"}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-5">
            <p className="text-xs font-medium text-slate-500">Medium-Risk Watch</p>
            <p className="mt-1 text-2xl font-bold text-amber-600">
              {data?.medium_risk_count ?? "—"}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-5">
            <p className="text-xs font-medium text-slate-500">Cohort Average GPA</p>
            <p className="mt-1 text-2xl font-bold text-slate-900">
              {data?.average_gpa.toFixed(2) ?? "—"}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-5">
            <p className="text-xs font-medium text-slate-500">Average Attendance</p>
            <p className="mt-1 text-2xl font-bold text-emerald-600">
              {data ? `${data.average_attendance}%` : "—"}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Student Risk Table */}
      <Card>
        <CardHeader>
          <CardTitle>Student Academic Standing</CardTitle>
          <CardDescription>
            Click &ldquo;Generate AI Support Plan&rdquo; on any student to build a tailored intervention roadmap.
          </CardDescription>
        </CardHeader>
        <CardContent className="overflow-x-auto">
          {isLoading ? (
            <div className="flex items-center gap-2 py-8 text-sm text-slate-500">
              <Loader2 className="h-4 w-4 animate-spin" />
              Loading academic analytics...
            </div>
          ) : (
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-xs uppercase tracking-wider text-slate-500">
                  <th className="pb-3 pr-4">Student</th>
                  <th className="pb-3 pr-4">Department</th>
                  <th className="pb-3 pr-4">GPA</th>
                  <th className="pb-3 pr-4">Attendance</th>
                  <th className="pb-3 pr-4">Risk Level</th>
                  <th className="pb-3 text-right">Intervention</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data?.students.map((st) => (
                  <tr key={st.record_id} className="hover:bg-slate-50/70">
                    <td className="py-3.5 pr-4">
                      <p className="font-semibold text-slate-900">{st.student_name}</p>
                      <p className="text-xs text-slate-500">
                        {st.student_roll_no} • {st.semester}
                      </p>
                    </td>
                    <td className="py-3.5 pr-4 text-slate-700">{st.department}</td>
                    <td className="py-3.5 pr-4">
                      <span
                        className={`font-semibold ${
                          st.gpa < 2.5 ? "text-rose-600" : "text-slate-900"
                        }`}
                      >
                        {st.gpa.toFixed(2)}
                      </span>
                      <span className="text-xs text-slate-400"> / 4.00</span>
                    </td>
                    <td className="py-3.5 pr-4">
                      <div className="flex items-center gap-2">
                        <div className="h-2 w-20 overflow-hidden rounded-full bg-slate-200">
                          <div
                            className={`h-full rounded-full ${
                              st.attendance_rate < 70
                                ? "bg-rose-500"
                                : st.attendance_rate < 75
                                  ? "bg-amber-500"
                                  : "bg-emerald-500"
                            }`}
                            style={{ width: `${Math.min(100, st.attendance_rate)}%` }}
                          />
                        </div>
                        <span className="text-xs font-semibold text-slate-700">
                          {st.attendance_rate.toFixed(1)}%
                        </span>
                      </div>
                    </td>
                    <td className="py-3.5 pr-4">
                      <Badge
                        variant={
                          st.risk_level === "high"
                            ? "danger"
                            : st.risk_level === "medium"
                              ? "warning"
                              : "success"
                        }
                        className="capitalize"
                      >
                        {st.risk_level === "high" && (
                          <AlertTriangle className="h-3 w-3" />
                        )}
                        {st.risk_level} risk
                      </Badge>
                    </td>
                    <td className="py-3.5 text-right">
                      <Button
                        size="sm"
                        variant={st.risk_level === "high" ? "primary" : "outline"}
                        onClick={() => planMutation.mutate(st.student_id)}
                        disabled={generatingFor === st.student_id}
                      >
                        {generatingFor === st.student_id ? (
                          <Loader2 className="h-3.5 w-3.5 animate-spin" />
                        ) : (
                          <Sparkles className="h-3.5 w-3.5" />
                        )}
                        AI Support Plan
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </CardContent>
      </Card>

      {/* AI Support Plan Modal */}
      {activePlan && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-sm">
          <div className="w-full max-w-2xl rounded-3xl border border-slate-200 bg-white p-6 shadow-2xl space-y-5 max-h-[90vh] overflow-y-auto">
            <div className="flex items-start justify-between gap-4">
              <div>
                <Badge variant="info" className="mb-2">
                  <Sparkles className="h-3 w-3" />
                  AI-Generated Academic Intervention Plan
                </Badge>
                <h2 className="text-xl font-bold text-slate-900">
                  {activePlan.student_name} — {activePlan.department}
                </h2>
                <p className="text-xs text-slate-500">
                  GPA: {activePlan.gpa.toFixed(2)} • Attendance:{" "}
                  {activePlan.attendance_rate.toFixed(1)}% • Risk:{" "}
                  <span className="uppercase font-semibold">
                    {activePlan.risk_level}
                  </span>
                </p>
              </div>
              <button
                type="button"
                onClick={() => setActivePlan(null)}
                className="rounded-xl p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700 cursor-pointer"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="rounded-2xl bg-indigo-50/60 border border-indigo-100 p-4 text-sm text-slate-800 leading-relaxed whitespace-pre-line">
              {activePlan.summary}
            </div>

            <div className="space-y-2.5">
              <h3 className="text-sm font-semibold text-slate-900">
                Actionable Intervention Steps
              </h3>
              <ul className="space-y-2">
                {activePlan.action_items.map((item, idx) => (
                  <li
                    key={idx}
                    className="flex items-start gap-2.5 rounded-xl border border-slate-200/80 bg-slate-50/70 p-3 text-sm text-slate-700"
                  >
                    <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="space-y-2">
              <h3 className="text-sm font-semibold text-slate-900">
                Recommended Campus Support Resources
              </h3>
              <div className="grid grid-cols-1 gap-2">
                {activePlan.recommended_resources.map((res, idx) => (
                  <div
                    key={idx}
                    className="flex items-center gap-2 rounded-xl border border-indigo-100 bg-white px-3.5 py-2.5 text-xs font-medium text-slate-700"
                  >
                    <BookOpen className="h-4 w-4 text-indigo-600 shrink-0" />
                    {res}
                  </div>
                ))}
              </div>
            </div>

            <div className="flex justify-end pt-2">
              <Button onClick={() => setActivePlan(null)}>Done</Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
