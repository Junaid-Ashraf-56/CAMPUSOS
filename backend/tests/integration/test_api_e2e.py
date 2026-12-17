from datetime import datetime, timedelta, timezone


def test_health_and_personas(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    personas = client.get("/api/auth/personas")
    assert personas.status_code == 200
    assert len(personas.json()) >= 4


def test_workflow_submit_approve_and_verify(client):
    # Submit a Character Certificate request
    submit = client.post(
        "/api/workflows/requests",
        json={
            "student_id": "user-student-01",
            "request_type": "character_certificate",
            "purpose": "Hackathon E2E Verification Test",
        },
    )
    assert submit.status_code == 201
    req = submit.json()
    assert req["status"] == "pending"
    assert req["current_stage"] == "Department Coordinator"
    req_id = req["id"]

    # Stage 1 approval (Department Coordinator)
    step1 = client.post(
        f"/api/workflows/requests/{req_id}/decision",
        json={
            "approver_id": "user-faculty-01",
            "decision": "approved",
            "remarks": "Verified by Department Coordinator",
        },
    )
    assert step1.status_code == 200
    assert step1.json()["current_stage"] == "Registrar"

    # Stage 2 approval (Registrar) -> triggers verifiable PDF certificate
    step2 = client.post(
        f"/api/workflows/requests/{req_id}/decision",
        json={
            "approver_id": "user-registrar-01",
            "decision": "approved",
            "remarks": "Final approval granted",
        },
    )
    assert step2.status_code == 200
    final_data = step2.json()
    assert final_data["status"] == "approved"
    assert final_data["certificate"] is not None
    cert_id = final_data["certificate"]["id"]

    # Verify certificate publicly
    verify = client.get(f"/api/workflows/verify/{cert_id}")
    assert verify.status_code == 200
    v_data = verify.json()
    assert v_data["verified"] is True
    assert v_data["hash_matches"] is True
    assert len(v_data["audit_logs"]) >= 3

    # Download PDF
    pdf = client.get(f"/api/workflows/certificates/{cert_id}/download")
    assert pdf.status_code == 200
    assert pdf.headers["content-type"] == "application/pdf"
    assert pdf.content.startswith(b"%PDF")


def test_academics_and_support_plan(client):
    res = client.get("/api/academics/at-risk")
    assert res.status_code == 200
    data = res.json()
    assert data["total_students"] >= 10
    assert data["high_risk_count"] >= 3

    high_risk_student_id = data["students"][0]["student_id"]
    plan = client.post(f"/api/academics/support-plan/{high_risk_student_id}")
    assert plan.status_code == 200
    p_data = plan.json()
    assert len(p_data["action_items"]) >= 3


def test_resource_booking_conflict_and_resolution(client):
    bookings = client.get("/api/resources/bookings").json()
    assert len(bookings) >= 1
    existing = bookings[0]

    # Trigger conflict by booking the exact same resource and window
    conflict = client.post(
        "/api/resources/bookings",
        json={
            "resource_id": existing["resource_id"],
            "booked_by": "user-faculty-01",
            "start_time": existing["start_time"],
            "end_time": existing["end_time"],
            "purpose": "Conflicting Seminar Test",
        },
    )
    assert conflict.status_code == 409
    detail = conflict.json()["detail"]
    assert "suggested_next_slot" in detail

    # Accept the suggested conflict-free alternative slot returned by the API
    suggested = detail["suggested_next_slot"]
    ok = client.post(
        "/api/resources/bookings",
        json={
            "resource_id": suggested["resource_id"],
            "booked_by": "user-faculty-01",
            "start_time": suggested["start_time"],
            "end_time": suggested["end_time"],
            "purpose": "Conflict-Free Suggested Slot Session",
        },
    )
    assert ok.status_code == 201


def test_operations_forecast_and_intelligence(client):
    fc = client.get("/api/operations/forecast?department=Registrar&days=14")
    assert fc.status_code == 200
    fc_data = fc.json()
    assert len(fc_data["forecast"]) == 14
    assert len(fc_data["staffing_recommendations"]) >= 1

    ask = client.post(
        "/api/intelligence/ask",
        json={"question": "What is the minimum attendance required for final exams?"},
    )
    assert ask.status_code == 200
    ask_data = ask.json()
    assert len(ask_data["citations"]) >= 1
    assert "75%" in ask_data["answer"] or "75%" in ask_data["citations"][0]["content"]

    bn = client.get("/api/intelligence/bottlenecks")
    assert bn.status_code == 200
    bn_data = bn.json()
    assert bn_data["total_overdue"] >= 1
    assert len(bn_data["executive_summary"]) > 20
