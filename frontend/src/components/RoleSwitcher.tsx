"use client";

import React from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Activity,
  Bot,
  Building2,
  CheckSquare,
  FileText,
  GraduationCap,
  LayoutDashboard,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  UserCheck,
  Users,
} from "lucide-react";
import { useRole } from "@/components/Providers";
import type { RoleType } from "@/lib/types";
import { cn } from "@/lib/utils";

const ROLE_TABS: { role: RoleType; label: string; icon: React.ReactNode; defaultPath: string }[] = [
  {
    role: "student",
    label: "Student",
    icon: <GraduationCap className="h-4 w-4" />,
    defaultPath: "/student/requests",
  },
  {
    role: "faculty",
    label: "Faculty",
    icon: <Users className="h-4 w-4" />,
    defaultPath: "/faculty/analytics",
  },
  {
    role: "admin",
    label: "Admin",
    icon: <ShieldCheck className="h-4 w-4" />,
    defaultPath: "/admin/approvals",
  },
];

const NAV_BY_ROLE: Record<
  RoleType,
  { href: string; label: string; icon: React.ReactNode }[]
> = {
  student: [
    { href: "/", label: "Overview", icon: <LayoutDashboard className="h-4 w-4" /> },
    { href: "/student/requests", label: "My Requests", icon: <FileText className="h-4 w-4" /> },
    { href: "/student/assistant", label: "Policy AI Assistant", icon: <Bot className="h-4 w-4" /> },
    { href: "/verify/cert-demo-001", label: "Verify Credential", icon: <ShieldCheck className="h-4 w-4" /> },
  ],
  faculty: [
    { href: "/", label: "Overview", icon: <LayoutDashboard className="h-4 w-4" /> },
    { href: "/faculty/analytics", label: "At-Risk Monitor", icon: <Activity className="h-4 w-4" /> },
    { href: "/faculty/resources", label: "Resource Booking", icon: <Building2 className="h-4 w-4" /> },
    { href: "/admin/approvals", label: "Approvals Queue", icon: <CheckSquare className="h-4 w-4" /> },
  ],
  admin: [
    { href: "/", label: "Overview", icon: <LayoutDashboard className="h-4 w-4" /> },
    { href: "/admin/approvals", label: "Approvals Queue", icon: <CheckSquare className="h-4 w-4" /> },
    { href: "/admin/forecast", label: "Workload Forecast", icon: <TrendingUp className="h-4 w-4" /> },
    { href: "/admin/intelligence", label: "Bottleneck AI", icon: <Sparkles className="h-4 w-4" /> },
  ],
};

export function RoleSwitcherNav() {
  const { role, persona, setRole } = useRole();
  const pathname = usePathname();
  const router = useRouter();

  const handleSwitch = (newRole: RoleType, defaultPath: string) => {
    setRole(newRole);
    if (pathname !== "/" && !pathname.startsWith("/verify")) {
      router.push(defaultPath);
    }
  };

  const navItems = NAV_BY_ROLE[role];

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6">
        {/* Brand */}
        <Link href="/" className="flex items-center gap-2.5 group">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-600 to-violet-600 text-white shadow-sm shadow-indigo-600/30 transition-transform group-hover:scale-105">
            <Sparkles className="h-5 w-5" />
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <span className="text-base font-bold tracking-tight text-slate-900">
                CampusOS
              </span>
              <span className="rounded-md bg-indigo-50 px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wider text-indigo-700">
                AI Campus
              </span>
            </div>
            <p className="text-[11px] text-slate-500 leading-none">
              Paperless Smart University
            </p>
          </div>
        </Link>

        {/* Role-aware nav links */}
        <nav className="hidden md:flex items-center gap-1">
          {navItems.map((item) => {
            const active =
              item.href === "/"
                ? pathname === "/"
                : pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "flex items-center gap-1.5 rounded-xl px-3 py-2 text-sm font-medium transition-colors",
                  active
                    ? "bg-indigo-50 text-indigo-700"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                )}
              >
                {item.icon}
                {item.label}
              </Link>
            );
          })}
        </nav>

        {/* Instant Role Switcher */}
        <div className="flex items-center gap-3">
          <div className="flex items-center rounded-xl border border-slate-200 bg-slate-100/80 p-1">
            {ROLE_TABS.map((tab) => {
              const isSelected = role === tab.role;
              return (
                <button
                  key={tab.role}
                  type="button"
                  onClick={() => handleSwitch(tab.role, tab.defaultPath)}
                  className={cn(
                    "flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition-all cursor-pointer",
                    isSelected
                      ? "bg-white text-indigo-700 shadow-sm"
                      : "text-slate-600 hover:text-slate-900"
                  )}
                >
                  {tab.icon}
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </div>

          <div className="hidden lg:flex items-center gap-2 rounded-xl border border-slate-200/80 bg-slate-50 px-3 py-1.5">
            <UserCheck className="h-4 w-4 text-emerald-600" />
            <div className="leading-tight">
              <p className="text-xs font-semibold text-slate-800">{persona.name}</p>
              <p className="text-[10px] text-slate-500">{persona.department}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Mobile nav strip */}
      <div className="flex md:hidden items-center gap-1 overflow-x-auto border-t border-slate-100 px-4 py-2">
        {navItems.map((item) => {
          const active =
            item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex shrink-0 items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium",
                active
                  ? "bg-indigo-50 text-indigo-700"
                  : "text-slate-600 hover:bg-slate-100"
              )}
            >
              {item.icon}
              {item.label}
            </Link>
          );
        })}
      </div>
    </header>
  );
}
