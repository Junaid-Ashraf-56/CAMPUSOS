"use client";

import React, { useState } from "react";
import { BookOpen, Bot, Loader2, Send, Sparkles, User } from "lucide-react";
import { api } from "@/lib/api";
import type { AskPolicyResult } from "@/lib/types";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

interface ChatMessage {
  id: string;
  sender: "user" | "assistant";
  text: string;
  result?: AskPolicyResult;
}

const SUGGESTED_QUESTIONS = [
  "What are the eligibility requirements for a Character Certificate?",
  "What is the minimum attendance required to sit for final exams?",
  "How does the tuition refund schedule work if I drop a course?",
  "What GPA is required to stay off academic probation?",
];

export function PolicyChatWidget() {
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "welcome",
      sender: "assistant",
      text: "Hello! I am the CampusOS Policy Assistant powered by pgvector RAG. Ask me any question about university certificates, attendance, grading, tuition refunds, or room booking policies — every answer includes verified policy citations.",
    },
  ]);

  const ask = async (questionText: string) => {
    const trimmed = questionText.trim();
    if (!trimmed || loading) return;

    const userMsg: ChatMessage = {
      id: `u-${Date.now()}`,
      sender: "user",
      text: trimmed,
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const res = await api.askPolicyAssistant(trimmed, 3);
      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          sender: "assistant",
          text: res.answer,
          result: res,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          sender: "assistant",
          text:
            err instanceof Error
              ? `Error contacting Policy AI: ${err.message}`
              : "Unable to reach Policy AI right now.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col rounded-2xl border border-slate-200/80 bg-white shadow-sm overflow-hidden">
      {/* Suggested Quick Prompts */}
      <div className="border-b border-slate-100 bg-slate-50/70 px-5 py-3">
        <p className="mb-2 flex items-center gap-1.5 text-xs font-semibold text-slate-600">
          <Sparkles className="h-3.5 w-3.5 text-indigo-600" />
          Try an official policy query:
        </p>
        <div className="flex flex-wrap gap-2">
          {SUGGESTED_QUESTIONS.map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => ask(q)}
              disabled={loading}
              className="rounded-full border border-slate-200 bg-white px-3 py-1 text-xs font-medium text-slate-700 hover:border-indigo-300 hover:bg-indigo-50/50 hover:text-indigo-700 transition-colors cursor-pointer"
            >
              {q}
            </button>
          ))}
        </div>
      </div>

      {/* Chat Messages */}
      <div className="flex-1 space-y-5 p-5 max-h-[540px] overflow-y-auto">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex items-start gap-3 ${
              msg.sender === "user" ? "flex-row-reverse" : ""
            }`}
          >
            <div
              className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-xl ${
                msg.sender === "user"
                  ? "bg-slate-900 text-white"
                  : "bg-indigo-600 text-white"
              }`}
            >
              {msg.sender === "user" ? (
                <User className="h-4 w-4" />
              ) : (
                <Bot className="h-4 w-4" />
              )}
            </div>

            <div
              className={`max-w-[85%] space-y-3 ${
                msg.sender === "user" ? "items-end" : ""
              }`}
            >
              <div
                className={`rounded-2xl px-4 py-3 text-sm leading-relaxed whitespace-pre-line ${
                  msg.sender === "user"
                    ? "bg-slate-900 text-white"
                    : "border border-slate-200/80 bg-slate-50 text-slate-800"
                }`}
              >
                {msg.text}
              </div>

              {/* Grounded Citations */}
              {msg.result && msg.result.citations.length > 0 && (
                <div className="space-y-2">
                  <div className="flex items-center gap-2">
                    <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                      Verified Policy Citations
                    </span>
                    <Badge variant="info" className="text-[10px]">
                      {msg.result.model_source}
                    </Badge>
                  </div>
                  <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
                    {msg.result.citations.map((cit, idx) => (
                      <div
                        key={cit.chunk_id}
                        className="rounded-xl border border-indigo-100 bg-indigo-50/40 p-3 text-xs"
                      >
                        <div className="flex items-center justify-between gap-1 mb-1">
                          <span className="inline-flex items-center gap-1 font-semibold text-indigo-800">
                            <BookOpen className="h-3 w-3" />[{idx + 1}]{" "}
                            {cit.section}
                          </span>
                        </div>
                        <p className="font-medium text-slate-800 mb-1">
                          {cit.doc_title}
                        </p>
                        <p className="text-slate-600 line-clamp-3">
                          {cit.content}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex items-center gap-2.5 text-sm text-slate-500">
            <Loader2 className="h-4 w-4 animate-spin text-indigo-600" />
            Searching pgvector policy embeddings & drafting cited answer...
          </div>
        )}
      </div>

      {/* Input Form */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          ask(input);
        }}
        className="flex items-center gap-2 border-t border-slate-200/80 bg-white p-4"
      >
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about certificates, attendance, GPA probation, fee refunds..."
          className="flex-1 rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
        />
        <Button type="submit" disabled={loading || !input.trim()}>
          <Send className="h-4 w-4" />
          Ask AI
        </Button>
      </form>
    </div>
  );
}
