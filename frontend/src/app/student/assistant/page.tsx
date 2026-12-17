"use client";

import React from "react";
import { Bot, ShieldCheck } from "lucide-react";
import { PolicyChatWidget } from "@/components/PolicyChatWidget";
import { Badge } from "@/components/ui/badge";

export default function StudentAssistantPage() {
  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold tracking-tight text-slate-900">
            <Bot className="h-6 w-6 text-indigo-600" />
            GenAI Campus Policy Assistant
          </h1>
          <p className="text-sm text-slate-500">
            Grounded Retrieval-Augmented Generation (pgvector + Gemini) citing verified university policy handbooks.
          </p>
        </div>
        <Badge variant="success" className="self-start sm:self-auto px-3 py-1">
          <ShieldCheck className="h-3.5 w-3.5" />
          Zero Hallucination • Citation Grounded
        </Badge>
      </div>

      <PolicyChatWidget />
    </div>
  );
}
