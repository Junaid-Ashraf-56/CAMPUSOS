"use client";

import React from "react";
import {
  Bar,
  CartesianGrid,
  Cell,
  ComposedChart,
  Legend,
  Line,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { ForecastPoint } from "@/lib/types";

interface ForecastChartProps {
  data: ForecastPoint[];
  officeCapacity: number;
}

export function ForecastChart({ data, officeCapacity }: ForecastChartProps) {
  const formatted = data.map((d) => ({
    ...d,
    shortDate: new Date(d.date + "T00:00:00").toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
    }),
  }));

  return (
    <div className="h-[340px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart
          data={formatted}
          margin={{ top: 16, right: 20, left: 0, bottom: 8 }}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
          <XAxis
            dataKey="shortDate"
            tick={{ fontSize: 12, fill: "#64748b" }}
            axisLine={{ stroke: "#cbd5e1" }}
            tickLine={false}
          />
          <YAxis
            tick={{ fontSize: 12, fill: "#64748b" }}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip
            contentStyle={{
              borderRadius: "12px",
              border: "1px solid #e2e8f0",
              boxShadow: "0 10px 25px -5px rgb(0 0 0 / 0.1)",
              fontSize: "12px",
            }}
            formatter={(value: number, name: string) => [
              name === "utilization_pct" ? `${value}%` : `${value} requests`,
              name === "predicted_count"
                ? "Predicted Volume"
                : name === "office_capacity"
                  ? "Daily Capacity"
                  : "Utilization",
            ]}
          />
          <Legend wrapperStyle={{ fontSize: "12px", paddingTop: "8px" }} />
          <ReferenceLine
            y={officeCapacity}
            stroke="#dc2626"
            strokeDasharray="6 4"
            strokeWidth={2}
            label={{
              value: `Max Capacity (${officeCapacity}/day)`,
              position: "insideTopRight",
              fill: "#dc2626",
              fontSize: 11,
              fontWeight: 600,
            }}
          />
          <Bar
            dataKey="predicted_count"
            name="Predicted Volume"
            radius={[8, 8, 0, 0]}
            maxBarSize={36}
          >
            {formatted.map((entry, idx) => (
              <Cell
                key={`cell-${idx}`}
                fill={entry.is_overcrowded ? "#ef4444" : "#4f46e5"}
              />
            ))}
          </Bar>
          <Line
            type="monotone"
            dataKey="office_capacity"
            name="Office Capacity"
            stroke="#0f172a"
            strokeWidth={2}
            dot={false}
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
