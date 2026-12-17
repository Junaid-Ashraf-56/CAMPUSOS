import math
import random
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models.academics import AcademicRecord
from app.database.models.knowledge import PolicyChunk, PolicyDocument
from app.database.models.operations import WorkloadHistory
from app.database.models.resources import CampusResource, ResourceBooking
from app.database.models.users import User
from app.database.models.workflows import ApprovalStep, AuditLog, Certificate, ServiceRequest
from app.services.llm import LLMService
from app.services.pdf_generator import PDFGeneratorService
from app.utils.hashing import generate_certificate_hash


def seed_all(db: Session) -> dict[str, int]:
    """Idempotently seeds demo data for CampusOS."""
    existing_user = db.scalar(select(User).limit(1))
    if existing_user is not None:
        return {"skipped": 1}

    now = datetime.now(timezone.utc)
    llm = LLMService()
    pdf_service = PDFGeneratorService()

    # 1. Users (4 primary role personas + 9 additional students for 10 academic records)
    student_primary = User(
        id="user-student-01",
        name="Aisha Khan",
        email="aisha.khan@campusos.edu",
        role="student",
        department="Computer Science",
        student_roll_no="CS-2023-041",
        fee_cleared=True,
        disciplinary_clear=True,
    )
    faculty_coord = User(
        id="user-faculty-01",
        name="Dr. Tariq Mehmood",
        email="tariq.mehmood@campusos.edu",
        role="faculty",
        department="Computer Science",
        fee_cleared=True,
        disciplinary_clear=True,
    )
    registrar_staff = User(
        id="user-registrar-01",
        name="Ms. Nadia Siddiqui",
        email="nadia.siddiqui@campusos.edu",
        role="staff",
        department="Registrar",
        fee_cleared=True,
        disciplinary_clear=True,
    )
    admin_user = User(
        id="user-admin-01",
        name="Prof. Kamran Qureshi",
        email="kamran.qureshi@campusos.edu",
        role="admin",
        department="Administration",
        fee_cleared=True,
        disciplinary_clear=True,
    )

    extra_students_data = [
        ("user-student-02", "Bilal Ahmed", "bilal.ahmed@campusos.edu", "Computer Science", "CS-2023-018", True, True),
        ("user-student-03", "Zara Malik", "zara.malik@campusos.edu", "Data Science", "DS-2024-009", True, True),
        ("user-student-04", "Hamza Raza", "hamza.raza@campusos.edu", "Electrical Engineering", "EE-2022-054", False, True),
        ("user-student-05", "Fatima Noor", "fatima.noor@campusos.edu", "Business Analytics", "BA-2023-072", True, True),
        ("user-student-06", "Usman Farooq", "usman.farooq@campusos.edu", "Computer Science", "CS-2024-103", True, True),
        ("user-student-07", "Sana Javed", "sana.javed@campusos.edu", "Software Engineering", "SE-2023-029", True, True),
        ("user-student-08", "Omar Siddiq", "omar.siddiq@campusos.edu", "Electrical Engineering", "EE-2023-061", True, False),
        ("user-student-09", "Hira Tariq", "hira.tariq@campusos.edu", "Data Science", "DS-2023-015", True, True),
        ("user-student-10", "Danish Ali", "danish.ali@campusos.edu", "Computer Science", "CS-2022-088", True, True),
    ]
    extra_students = [
        User(
            id=uid,
            name=name,
            email=email,
            role="student",
            department=dept,
            student_roll_no=roll,
            fee_cleared=fee,
            disciplinary_clear=disc,
        )
        for uid, name, email, dept, roll, fee, disc in extra_students_data
    ]

    db.add_all([student_primary, faculty_coord, registrar_staff, admin_user, *extra_students])
    db.flush()

    # 2. Academic Records (10 records: 3 High-Risk, 3 Medium-Risk, 4 Low-Risk)
    academic_rows = [
        (student_primary.id, "Fall 2026", 3.82, 94.0, 92, "low"),
        ("user-student-02", "Fall 2026", 1.95, 61.5, 58, "high"),
        ("user-student-03", "Fall 2026", 3.45, 89.0, 48, "low"),
        ("user-student-04", "Fall 2026", 2.12, 64.0, 84, "high"),
        ("user-student-05", "Fall 2026", 2.68, 74.0, 72, "medium"),
        ("user-student-06", "Fall 2026", 2.08, 68.5, 42, "high"),
        ("user-student-07", "Fall 2026", 3.61, 91.5, 78, "low"),
        ("user-student-08", "Fall 2026", 2.55, 73.5, 66, "medium"),
        ("user-student-09", "Fall 2026", 3.91, 96.0, 81, "low"),
        ("user-student-10", "Fall 2026", 2.74, 76.0, 102, "medium"),
    ]
    db.add_all(
        [
            AcademicRecord(
                student_id=sid,
                semester=sem,
                gpa=gpa,
                attendance_rate=att,
                credits_completed=credits,
                risk_level=risk,
            )
            for sid, sem, gpa, att, credits, risk in academic_rows
        ]
    )

    # 3. Sample Service Requests, Approval Steps, Audit Logs & 1 Pre-Issued Verifiable Certificate
    # 3a. Approved Character Certificate for Aisha Khan (ready for live /verify/cert-demo-001)
    issued_time = now - timedelta(days=2)
    approved_req = ServiceRequest(
        id="req-demo-approved-01",
        student_id=student_primary.id,
        request_type="character_certificate",
        purpose="Graduate Fellowship Application — Global Tech Scholars",
        status="approved",
        current_stage="Completed",
        sla_deadline=issued_time + timedelta(hours=48),
        created_at=issued_time - timedelta(hours=18),
        updated_at=issued_time,
    )
    db.add(approved_req)
    db.flush()

    db.add_all(
        [
            ApprovalStep(
                request_id=approved_req.id,
                step_order=1,
                department="Department Coordinator",
                approver_id=faculty_coord.id,
                status="approved",
                remarks="Academic conduct and departmental standing verified.",
                decided_at=issued_time - timedelta(hours=10),
            ),
            ApprovalStep(
                request_id=approved_req.id,
                step_order=2,
                department="Registrar",
                approver_id=registrar_staff.id,
                status="approved",
                remarks="Final clearance confirmed. Verifiable digital certificate issued.",
                decided_at=issued_time,
            ),
        ]
    )
    db.add_all(
        [
            AuditLog(
                request_id=approved_req.id,
                actor_id=student_primary.id,
                action="REQUEST_SUBMITTED",
                metadata_json={"eligibility_passed": True, "fee_cleared": True, "disciplinary_clear": True},
                timestamp=issued_time - timedelta(hours=18),
            ),
            AuditLog(
                request_id=approved_req.id,
                actor_id=faculty_coord.id,
                action="STAGE_APPROVED",
                metadata_json={"stage": "Department Coordinator", "remarks": "Academic conduct verified."},
                timestamp=issued_time - timedelta(hours=10),
            ),
            AuditLog(
                request_id=approved_req.id,
                actor_id=registrar_staff.id,
                action="CERTIFICATE_ISSUED",
                metadata_json={"stage": "Registrar", "certificate_id": "cert-demo-001"},
                timestamp=issued_time,
            ),
        ]
    )

    cert_hash = generate_certificate_hash(
        cert_id="cert-demo-001",
        request_id=approved_req.id,
        student_id=student_primary.id,
        student_name=student_primary.name,
        request_type=approved_req.request_type,
        issued_at=issued_time,
    )
    pdf_path = pdf_service.generate_certificate_pdf(
        cert_id="cert-demo-001",
        student_name=student_primary.name,
        student_roll_no=student_primary.student_roll_no or "CS-2023-041",
        department=student_primary.department,
        request_type=approved_req.request_type,
        verification_hash=cert_hash,
        issued_at=issued_time,
        approver_chain=["Department Coordinator (Dr. Tariq Mehmood)", "Registrar (Ms. Nadia Siddiqui)"],
    )
    db.add(
        Certificate(
            id="cert-demo-001",
            request_id=approved_req.id,
            verification_hash=cert_hash,
            pdf_path=pdf_path,
            issued_at=issued_time,
        )
    )

    # 3b. Active pending request (within SLA)
    pending_req = ServiceRequest(
        id="req-demo-pending-01",
        student_id="user-student-03",
        request_type="transcript",
        purpose="Summer Research Internship Verification",
        status="pending",
        current_stage="Department Coordinator",
        sla_deadline=now + timedelta(hours=30),
        created_at=now - timedelta(hours=18),
        updated_at=now - timedelta(hours=18),
    )
    db.add(pending_req)
    db.flush()
    db.add_all(
        [
            ApprovalStep(request_id=pending_req.id, step_order=1, department="Department Coordinator", status="pending"),
            ApprovalStep(request_id=pending_req.id, step_order=2, department="Registrar", status="pending"),
            AuditLog(
                request_id=pending_req.id,
                actor_id="user-student-03",
                action="REQUEST_SUBMITTED",
                metadata_json={"eligibility_passed": True},
                timestamp=now - timedelta(hours=18),
            ),
        ]
    )

    # 3c. Two overdue requests (for the Bottleneck Monitor!)
    overdue_1 = ServiceRequest(
        id="req-demo-overdue-01",
        student_id="user-student-05",
        request_type="character_certificate",
        purpose="Visa Documentation for Exchange Semester",
        status="pending",
        current_stage="Registrar",
        sla_deadline=now - timedelta(hours=29),
        created_at=now - timedelta(hours=77),
        updated_at=now - timedelta(hours=54),
    )
    overdue_2 = ServiceRequest(
        id="req-demo-overdue-02",
        student_id="user-student-07",
        request_type="transcript",
        purpose="National Merit Scholarship Renewal",
        status="pending",
        current_stage="Registrar",
        sla_deadline=now - timedelta(hours=14),
        created_at=now - timedelta(hours=62),
        updated_at=now - timedelta(hours=40),
    )
    overdue_3 = ServiceRequest(
        id="req-demo-overdue-03",
        student_id="user-student-09",
        request_type="leave",
        purpose="Medical Leave Approval — Week 10",
        status="pending",
        current_stage="Department Coordinator",
        sla_deadline=now - timedelta(hours=9),
        created_at=now - timedelta(hours=57),
        updated_at=now - timedelta(hours=57),
    )
    db.add_all([overdue_1, overdue_2, overdue_3])
    db.flush()

    for req, stage1_done in [(overdue_1, True), (overdue_2, True), (overdue_3, False)]:
        db.add_all(
            [
                ApprovalStep(
                    request_id=req.id,
                    step_order=1,
                    department="Department Coordinator",
                    approver_id=faculty_coord.id if stage1_done else None,
                    status="approved" if stage1_done else "pending",
                    remarks="Cleared by department." if stage1_done else None,
                    decided_at=(req.created_at + timedelta(hours=12)) if stage1_done else None,
                ),
                ApprovalStep(
                    request_id=req.id,
                    step_order=2,
                    department="Registrar",
                    status="pending",
                ),
                AuditLog(
                    request_id=req.id,
                    actor_id=req.student_id,
                    action="REQUEST_SUBMITTED",
                    metadata_json={"eligibility_passed": True},
                    timestamp=req.created_at,
                ),
            ]
        )

    # 4. Campus Resources (5 assets) & Sample Bookings
    resources = [
        CampusResource(
            id="res-lab-ai",
            name="AI & Robotics Lab 302",
            resource_type="lab",
            capacity=40,
            department="Computer Science",
            location="Innovation Wing, Floor 3",
            amenities="40 GPU Workstations, Smart Board, Dual Projectors",
        ),
        CampusResource(
            id="res-room-a101",
            name="Smart Lecture Hall A-101",
            resource_type="classroom",
            capacity=80,
            department="Computer Science",
            location="Academic Block A, Floor 1",
            amenities="4K Display, Lecture Capture Camera, Wireless Mic",
        ),
        CampusResource(
            id="res-room-a102",
            name="Seminar Classroom A-102",
            resource_type="classroom",
            capacity=60,
            department="Data Science",
            location="Academic Block A, Floor 1",
            amenities="Interactive Whiteboard, Video Conferencing",
        ),
        CampusResource(
            id="res-lab-sys",
            name="Systems Engineering Lab B-204",
            resource_type="lab",
            capacity=35,
            department="Electrical Engineering",
            location="Engineering Block B, Floor 2",
            amenities="Oscilloscopes, FPGA Kits, IoT Testbeds",
        ),
        CampusResource(
            id="res-eq-proj",
            name="4K Laser Projector Kit #01",
            resource_type="equipment",
            capacity=1,
            department="Media Services",
            location="AV Desk, Central Library",
            amenities="4K Laser Projector, HDMI/USB-C Hub, Portable Screen",
        ),
    ]
    db.add_all(resources)
    db.flush()

    tomorrow_base = (now + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
    db.add_all(
        [
            ResourceBooking(
                resource_id="res-lab-ai",
                booked_by=faculty_coord.id,
                start_time=tomorrow_base,
                end_time=tomorrow_base + timedelta(hours=2),
                purpose="CS-401 Deep Learning Practical Session",
                status="confirmed",
            ),
            ResourceBooking(
                resource_id="res-room-a101",
                booked_by=faculty_coord.id,
                start_time=tomorrow_base + timedelta(hours=1),
                end_time=tomorrow_base + timedelta(hours=3),
                purpose="Algorithms & Complexity Mid-Term Review",
                status="confirmed",
            ),
            ResourceBooking(
                resource_id="res-eq-proj",
                booked_by=admin_user.id,
                start_time=tomorrow_base + timedelta(hours=4),
                end_time=tomorrow_base + timedelta(hours=6),
                purpose="Dean's Hackathon Orientation Briefing",
                status="confirmed",
            ),
        ]
    )

    # 5. 180 Days of Realistic Workload History across 3 Departments
    rng = random.Random(42)
    today = date.today()
    dept_configs = [
        ("Registrar", 75, 48),
        ("Financial Aid", 55, 34),
        ("Computer Science", 45, 26),
    ]
    history_rows: list[WorkloadHistory] = []
    for dept, capacity, baseline in dept_configs:
        for d_offset in range(180, 0, -1):
            rec_date = today - timedelta(days=d_offset)
            dow = rec_date.weekday()
            is_weekend = dow >= 5

            # Realistic academic calendar spikes
            if 155 <= d_offset <= 170:
                event_type = "admission"
                mult = 1.85
            elif 110 <= d_offset <= 122 or 20 <= d_offset <= 28:
                event_type = "registration"
                mult = 1.65
            elif 60 <= d_offset <= 70 or 5 <= d_offset <= 10:
                event_type = "exam"
                mult = 1.45
            else:
                event_type = "normal"
                mult = 1.0

            weekday_factor = 0.28 if is_weekend else (1.0 + 0.12 * math.sin(2 * math.pi * dow / 5))
            noise = rng.randint(-6, 7)
            count = max(4, int(round(baseline * mult * weekday_factor + noise)))
            history_rows.append(
                WorkloadHistory(
                    date=rec_date,
                    department=dept,
                    event_type=event_type,
                    request_count=count,
                    office_capacity=capacity,
                )
            )
    db.add_all(history_rows)

    # 6. 10 University Policy Chunks (embedded for pgvector RAG)
    policies_spec = [
        (
            "Student Credentials & Character Certificate Policy",
            "Administrative Workflows",
            [
                (
                    "Section 2.1 — Eligibility Criteria",
                    "To receive an official Character Certificate, a student must have 100% Tuition Fee Clearance verified by the Finance Office and zero unresolved disciplinary holds on record with the Student Conduct Committee.",
                ),
                (
                    "Section 2.2 — Approval Pipeline & SLA",
                    "All Character Certificate and Transcript requests follow a two-stage digital workflow: first reviewed by the Department Coordinator and then finalized by the Office of the Registrar within a strict 48-hour SLA deadline.",
                ),
                (
                    "Section 2.3 — Cryptographic Verification",
                    "Every approved certificate is stamped with a unique SHA-256 verification hash and scannable QR code linked to the public CampusOS verification portal, eliminating physical stamps and forgery risk.",
                ),
            ],
        ),
        (
            "Academic Attendance & Examination Regulations",
            "Academic Policy",
            [
                (
                    "Section 4.1 — Minimum Attendance Threshold",
                    "Students must maintain a minimum 75% attendance rate in every registered course to remain eligible for final semester examinations. Students falling below 75% are automatically flagged as at-risk by CampusOS.",
                ),
                (
                    "Section 4.2 — Medical & Emergency Leave",
                    "Medical leave up to 10% of scheduled classes may be condoned upon submission of a verified hospital certificate through the Digital Leave Request portal within 5 working days of return.",
                ),
            ],
        ),
        (
            "Grading Scale & Academic Probation Policy",
            "Academic Policy",
            [
                (
                    "Section 5.1 — Good Standing & Probation",
                    "Undergraduate students must maintain a cumulative GPA of at least 2.50 out of 4.00 to remain in good academic standing. Students with GPA below 2.50 are placed on Academic Support Watch and assigned an AI-assisted intervention plan.",
                ),
                (
                    "Section 5.2 — Dean's Honor Roll",
                    "Full-time students achieving a semester GPA of 3.75 or higher with at least 15 completed credit hours and no disciplinary warnings are inducted into the Dean's Honor Roll.",
                ),
            ],
        ),
        (
            "Tuition, Fee Clearance & Refund Policy",
            "Finance Policy",
            [
                (
                    "Section 6.1 — Course Drop Refund Schedule",
                    "Students dropping courses within the first 7 calendar days of the semester receive a 100% tuition refund. Drops between days 8 and 14 qualify for a 50% refund; no tuition refunds are issued after day 14.",
                ),
                (
                    "Section 6.2 — Fee Holds on Services",
                    "An outstanding tuition or library balance exceeding $50 places an automatic Fee Hold on official transcripts and character certificates until payment is settled in the Finance Portal.",
                ),
            ],
        ),
        (
            "Campus Room, Lab & Equipment Booking Policy",
            "Resource Management",
            [
                (
                    "Section 7.1 — Conflict-Free Scheduling & Priority",
                    "Faculty and authorized staff may reserve classrooms, specialized labs, and AV equipment up to 30 days in advance. CampusOS enforces strict zero-overlap booking rules and automatically suggests the next available slot or equivalent free room when conflicts occur.",
                ),
            ],
        ),
    ]

    chunk_count = 0
    for title, category, sections in policies_spec:
        doc = PolicyDocument(title=title, category=category, version="2026.1")
        db.add(doc)
        db.flush()
        for section, content in sections:
            embedding = llm.embed_text(f"{title} {section} {content}")
            db.add(
                PolicyChunk(
                    document_id=doc.id,
                    doc_title=title,
                    section=section,
                    content=content,
                    embedding=embedding,
                )
            )
            chunk_count += 1

    db.commit()
    return {
        "users": 13,
        "academic_records": len(academic_rows),
        "requests": 5,
        "resources": len(resources),
        "workload_history": len(history_rows),
        "policy_chunks": chunk_count,
    }
