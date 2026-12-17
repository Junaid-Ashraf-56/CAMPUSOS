"use client";

import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  AlertTriangle,
  Loader2,
  Sparkles,
  TrendingUp,
  Users,
} from "lucide-react";
import { api } from "@/lib/api";
import { ForecastChart } from "@/components/ForecastChart";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function AdminForecastPage() {
  const [department, setDepartment] = useState("Registrar");

  const { data, isLoading } = useQuery({
    queryKey: ["workload-forecast", department],
    queryFn: () => api.getWorkloadForecast(department, 14),
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold tracking-tight text-slate-900">
            <TrendingUp className="h-6 w-6 text-indigo-600" />
            Predictive Workload &amp; Overcrowding Forecast
          </h1>
          <p className="text-sm text-slate-500">
            14-day time-series forecasting trained on 180 days of campus admissions, registration, and exam history.
          </p>
        </div>

        <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white p-1 self-start">
          {(
            data?.available_departments ?? [
              "Registrar",
              "Financial Aid",
              "Computer Science",
            ]
          ).map((dept) => (
            <button
              key={dept}
              type="button"
              onClick={() => setDepartment(dept)}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition-colors cursor-pointer ${
                department === dept
                  ? "bg-indigo-600 text-white"
                  : "text-slate-600 hover:bg-slate-100"
              }`}
            >
              {dept}
            </button>
          ))}
        </div>
      </div>

      {isLoading || !data ? (
        <div className="flex items-center gap-2 py-12 text-sm text-slate-500">
          <Loader2 className="h-4 w-4 animate-spin text-indigo-600" />
          Computing 14-day predictive workload model...
        </div>
      ) : (
        <>
          {/* KPI Cards */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <Card>
              <CardContent className="p-5">
                <p className="text-xs font-medium text-slate-500">
                  Daily Office Capacity
                </p>
                <p className="mt-1 text-2xl font-bold text-slate-900">
                  {data.office_capacity} req/day
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-5">
                <p className="text-xs font-medium text-slate-500">
                  Forecasted Peak Load
                </p>
                <p className="mt-1 text-2xl font-bold text-indigo-600">
                  {data.peak_predicted_count} req/day
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-5">
                <p className="text-xs font-medium text-slate-500">
                  Overcrowding Alert Days (&gt;100%)
                </p>
                <p
                  className={`mt-1 text-2xl font-bold ${
                    data.overcrowded_days_count > 0
                      ? "text-rose-600"
                      : "text-emerald-600"
                  }`}
                >
                  {data.overcrowded_days_count} day(s)
                </p>
              </CardContent>
            </Card>
          </div>

          {/* Chart Card */}
          <Card>
            <CardHeader className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <CardTitle>{data.department} — 14-Day Predicted Volume</CardTitle>
                <CardDescription>
                  Red bars indicate days predicted to exceed daily office capacity ({data.office_capacity} requests/day).
                </CardDescription>
              </div>
              {data.overcrowded_days_count > 0 && (
                <Badge variant="danger">
                  <AlertTriangle className="h-3.5 w-3.5" />
                  Overcrowding Risk Detected
                </Badge>
              )}
            </CardHeader>
            <CardContent>
              <ForecastChart
                data={data.forecast}
                officeCapacity={data.office_capacity}
              />
            </CardContent>
          </Card>

          {/* AI Staffing Recommendations */}
          <Card className="border-indigo-200/70 bg-gradient-to-br from-white to-indigo-50/40">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-indigo-600" />
                AI Staffing &amp; Schedule Allocation Recommendations
              </CardTitle>
              <CardDescription>
                Proactive actions to eliminate queues before peak surges arrive
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {data.staffing_recommendations.map((rec, idx) => (
                <div
                  key={idx}
                  className="flex items-start gap-3 rounded-xl border border-indigo-100 bg-white p-4 text-sm text-slate-800"
                >
                  <div className="flex h-6 w-6 shrink-0 items-center justify-center rounded-lg bg-indigo-100 text-xs font-bold text-indigo-700">
                    {idx + 1}
                  </div>
                  <p className="leading-relaxed">{rec}</p>
                </div>
              ))}
            </CardContent>
          </Card>

          {/* Daily Breakdown Chips */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Users className="h-4 w-4 text-slate-600" />
                Peak Day Breakdown
              </CardTitle>
            </CardHeader>
            <CardContent className="grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-7">
              {data.forecast.map((pt) => (
                <div
                  key={pt.date}
                  className={`rounded-xl border p-3 text-center ${
                    pt.is_overcrowded
                      ? "border-rose-200 bg-rose-50/70"
                      : "border-slate-200/80 bg-slate-50/60"
                  }`}
                >
                  <p className="text-[11px] font-medium text-slate-500">
                    {new Date(pt.date + "T00:00:00").toLocaleDateString("en-US", {
                      weekday: "short",
                      month: "short",
                      day: "numeric",
                    })}
                  </p>
                  <p
                    className={`mt-1 text-lg font-bold ${
                      pt.is_overcrowded ? "text-rose-600" : "text-slate-900"
                    }`}
                  >
                    {pt.predicted_count}
                  </p>
                  <p className="text-[11px] font-semibold text-slate-600">
                    {pt.utilization_pct}% load
                  </p>
                  {pt.event_hint !== "normal" && (
                    <Badge
                      variant={pt.is_overcrowded ? "danger" : "warning"}
                      className="mt-1.5 text-[10px] capitalize"
                    >
                      {pt.event_hint}
                    </Badge>
                  )}
                </div>
              ))}
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}
