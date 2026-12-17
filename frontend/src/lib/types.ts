export type RoleType = "student" | "faculty" | "admin";

export interface UserPersona {
  id: string;
  name: string;
  email: string;
  role: string;
  department: string;
  student_roll_no?: string | null;
  fee_cleared: boolean;
  disciplinary_clear: boolean;
}

export interface ApprovalStep {
  id: string;
  step_order: number;
  department: string;
  approver_id?: string | null;
  approver_name?: string | null;
  status: "pending" | "approved" | "rejected";
  remarks?: string | null;
  decided_at?: string | null;
}

export interface AuditLog {
  id: string;
  actor_id?: string | null;
  actor_name?: string | null;
  action: string;
  metadata_json: Record<string, unknown>;
  timestamp: string;
}

export interface CertificateSummary {
  id: string;
  verification_hash: string;
  issued_at: string;
  download_url: string;
  verify_url: string;
}

export interface ServiceRequest {
  id: string;
  student_id: string;
  student_name: string;
  student_roll_no?: string | null;
  student_department: string;
  fee_cleared: boolean;
  disciplinary_clear: boolean;
  request_type: "character_certificate" | "transcript" | "leave" | string;
  purpose: string;
  status: "pending" | "approved" | "rejected";
  current_stage: string;
  sla_deadline: string;
  is_overdue: boolean;
  hours_overdue: number;
  created_at: string;
  approval_steps: ApprovalStep[];
  audit_logs: AuditLog[];
  certificate?: CertificateSummary | null;
}

export interface VerifyCertificateResult {
  verified: boolean;
  status_label: string;
  certificate_id: string;
  verification_hash?: string | null;
  hash_matches: boolean;
  student_name?: string | null;
  student_roll_no?: string | null;
  department?: string | null;
  request_type?: string | null;
  issued_at?: string | null;
  approval_steps: ApprovalStep[];
  audit_logs: AuditLog[];
}

export interface StudentAcademicItem {
  record_id: string;
  student_id: string;
  student_name: string;
  student_roll_no?: string | null;
  department: string;
  semester: string;
  gpa: number;
  attendance_rate: number;
  credits_completed: number;
  risk_level: "low" | "medium" | "high";
  risk_reasons: string[];
  has_support_plan: boolean;
}

export interface FacultyAnalytics {
  total_students: number;
  high_risk_count: number;
  medium_risk_count: number;
  low_risk_count: number;
  average_gpa: number;
  average_attendance: number;
  students: StudentAcademicItem[];
}

export interface SupportPlan {
  id: string;
  student_id: string;
  student_name: string;
  department: string;
  gpa: number;
  attendance_rate: number;
  risk_level: string;
  summary: string;
  action_items: string[];
  recommended_resources: string[];
  created_at: string;
}

export interface CampusResource {
  id: string;
  name: string;
  resource_type: "classroom" | "lab" | "equipment" | string;
  capacity: number;
  department: string;
  location: string;
  amenities: string;
}

export interface ResourceBooking {
  id: string;
  resource_id: string;
  resource_name: string;
  resource_type: string;
  booked_by: string;
  booker_name: string;
  start_time: string;
  end_time: string;
  purpose: string;
  status: string;
}

export interface AlternativeSlotSuggestion {
  resource_id: string;
  resource_name: string;
  start_time: string;
  end_time: string;
  reason: string;
}

export interface BookingConflictDetail {
  detail: string;
  conflicting_booking: ResourceBooking;
  suggested_next_slot: AlternativeSlotSuggestion;
  alternative_rooms: AlternativeSlotSuggestion[];
}

export interface ForecastPoint {
  date: string;
  predicted_count: number;
  office_capacity: number;
  utilization_pct: number;
  is_overcrowded: boolean;
  event_hint: string;
}

export interface HistoricalPoint {
  date: string;
  request_count: number;
  office_capacity: number;
  event_type: string;
}

export interface WorkloadForecast {
  department: string;
  available_departments: string[];
  office_capacity: number;
  peak_predicted_count: number;
  overcrowded_days_count: number;
  forecast: ForecastPoint[];
  recent_history: HistoricalPoint[];
  staffing_recommendations: string[];
}

export interface PolicyCitation {
  chunk_id: string;
  doc_title: string;
  section: string;
  content: string;
  relevance_score: number;
}

export interface AskPolicyResult {
  question: string;
  answer: string;
  model_source: string;
  citations: PolicyCitation[];
}

export interface OverdueRequestItem {
  request_id: string;
  student_name: string;
  student_roll_no?: string | null;
  request_type: string;
  current_stage: string;
  sla_deadline: string;
  hours_overdue: number;
  created_at: string;
}

export interface DepartmentBottleneckStat {
  department: string;
  overdue_count: number;
  avg_hours_overdue: number;
}

export interface BottleneckReport {
  generated_at: string;
  total_overdue: number;
  average_hours_overdue: number;
  department_breakdown: DepartmentBottleneckStat[];
  overdue_requests: OverdueRequestItem[];
  executive_summary: string;
  recommendations: string[];
  model_source: string;
}
