import type {
  AskPolicyResult,
  BookingConflictDetail,
  BottleneckReport,
  CampusResource,
  FacultyAnalytics,
  ResourceBooking,
  ServiceRequest,
  SupportPlan,
  UserPersona,
  VerifyCertificateResult,
  WorkloadForecast,
} from "./types";

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  payload: unknown;

  constructor(message: string, status: number, payload?: unknown) {
    super(message);
    this.status = status;
    this.payload = payload;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });

  const text = await res.text();
  let data: unknown = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = text;
    }
  }

  if (!res.ok) {
    const detail =
      typeof data === "object" && data !== null && "detail" in data
        ? (data as { detail: unknown }).detail
        : res.statusText;
    const msg =
      typeof detail === "string"
        ? detail
        : typeof detail === "object" && detail !== null && "detail" in detail
          ? String((detail as { detail: unknown }).detail)
          : "Request failed";
    throw new ApiError(msg, res.status, detail);
  }

  return data as T;
}

export const api = {
  // Auth / Personas
  getPersonas: () => request<UserPersona[]>("/api/auth/personas"),

  // Module 1: Workflows
  listRequests: (params?: {
    student_id?: string;
    department?: string;
    status?: string;
    overdue_only?: boolean;
  }) => {
    const qs = new URLSearchParams();
    if (params?.student_id) qs.set("student_id", params.student_id);
    if (params?.department) qs.set("department", params.department);
    if (params?.status) qs.set("status", params.status);
    if (params?.overdue_only) qs.set("overdue_only", "true");
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return request<ServiceRequest[]>(`/api/workflows/requests${suffix}`);
  },
  submitRequest: (body: {
    student_id: string;
    request_type: string;
    purpose: string;
  }) =>
    request<ServiceRequest>("/api/workflows/requests", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  decideRequest: (
    requestId: string,
    body: { approver_id: string; decision: "approved" | "rejected"; remarks: string }
  ) =>
    request<ServiceRequest>(`/api/workflows/requests/${requestId}/decision`, {
      method: "POST",
      body: JSON.stringify(body),
    }),
  verifyCertificate: (certId: string) =>
    request<VerifyCertificateResult>(`/api/workflows/verify/${certId}`),
  certificateDownloadUrl: (certId: string) =>
    `${API_BASE_URL}/api/workflows/certificates/${certId}/download`,

  // Module 2: Academics & Resources
  getAtRiskAnalytics: (riskLevel?: string) =>
    request<FacultyAnalytics>(
      `/api/academics/at-risk${riskLevel ? `?risk_level=${riskLevel}` : ""}`
    ),
  generateSupportPlan: (studentId: string, advisorId = "user-faculty-01") =>
    request<SupportPlan>(`/api/academics/support-plan/${studentId}`, {
      method: "POST",
      body: JSON.stringify({ advisor_id: advisorId }),
    }),
  listResources: () => request<CampusResource[]>("/api/resources"),
  listBookings: () => request<ResourceBooking[]>("/api/resources/bookings"),
  createBooking: (body: {
    resource_id: string;
    booked_by: string;
    start_time: string;
    end_time: string;
    purpose: string;
  }) =>
    request<ResourceBooking>("/api/resources/bookings", {
      method: "POST",
      body: JSON.stringify(body),
    }),

  // Module 3: Predictive Operations
  getWorkloadForecast: (department = "Registrar", days = 14) =>
    request<WorkloadForecast>(
      `/api/operations/forecast?department=${encodeURIComponent(department)}&days=${days}`
    ),

  // Module 4: GenAI & Management Intelligence
  askPolicyAssistant: (question: string, top_k = 3) =>
    request<AskPolicyResult>("/api/intelligence/ask", {
      method: "POST",
      body: JSON.stringify({ question, top_k }),
    }),
  getBottlenecks: () => request<BottleneckReport>("/api/intelligence/bottlenecks"),
};

export function isBookingConflict(err: unknown): err is ApiError & {
  payload: BookingConflictDetail;
} {
  return err instanceof ApiError && err.status === 409 && typeof err.payload === "object" && err.payload !== null;
}
