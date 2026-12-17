"use client";

import React, { createContext, useContext, useState } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type { RoleType } from "@/lib/types";

export interface DemoPersonaInfo {
  role: RoleType;
  userId: string;
  name: string;
  title: string;
  department: string;
}

export const DEMO_PERSONAS: Record<RoleType, DemoPersonaInfo> = {
  student: {
    role: "student",
    userId: "user-student-01",
    name: "Aisha Khan",
    title: "B.S. Computer Science (CS-2023-041)",
    department: "Computer Science",
  },
  faculty: {
    role: "faculty",
    userId: "user-faculty-01",
    name: "Dr. Tariq Mehmood",
    title: "Department Coordinator",
    department: "Computer Science",
  },
  admin: {
    role: "admin",
    userId: "user-admin-01",
    name: "Prof. Kamran Qureshi",
    title: "University Administrator",
    department: "Administration",
  },
};

interface RoleContextValue {
  role: RoleType;
  persona: DemoPersonaInfo;
  setRole: (role: RoleType) => void;
}

const RoleContext = createContext<RoleContextValue>({
  role: "student",
  persona: DEMO_PERSONAS.student,
  setRole: () => {},
});

export function useRole() {
  return useContext(RoleContext);
}

export function Providers({ children }: { children: React.ReactNode }) {
  const [role, setRole] = useState<RoleType>("student");
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 10_000,
            refetchOnWindowFocus: false,
          },
        },
      })
  );

  return (
    <QueryClientProvider client={queryClient}>
      <RoleContext.Provider value={{ role, persona: DEMO_PERSONAS[role], setRole }}>
        {children}
      </RoleContext.Provider>
    </QueryClientProvider>
  );
}
