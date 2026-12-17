import hashlib
import math
import re
from typing import Any

from config.settings import get_settings

EMBEDDING_DIM = 768

_STOPWORDS = {
    "the", "a", "an", "and", "or", "for", "to", "of", "in", "on", "at", "by",
    "is", "are", "was", "were", "be", "been", "with", "from", "as", "that",
    "this", "it", "can", "i", "my", "we", "our", "you", "your", "do", "does",
    "what", "how", "when", "where", "who", "if", "will", "should", "must",
}


class LLMService:
    """Reusable Gemini API client for text generation and 768-dim embeddings,
    with a deterministic grounded fallback when GEMINI_API_KEY is unset."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._client: Any = None
        if self.settings.gemini_api_key:
            try:
                from google import genai

                self._client = genai.Client(api_key=self.settings.gemini_api_key)
            except Exception:
                self._client = None

    @property
    def is_live_gemini(self) -> bool:
        return self._client is not None

    def embed_text(self, text: str) -> list[float]:
        if self._client is not None:
            try:
                response = self._client.models.embed_content(
                    model=self.settings.gemini_embed_model,
                    contents=text,
                    config={"output_dimensionality": EMBEDDING_DIM},
                )
                values = list(response.embeddings[0].values)
                if len(values) == EMBEDDING_DIM:
                    return values
            except Exception:
                pass
        return self._local_semantic_embedding(text)

    def _local_semantic_embedding(self, text: str) -> list[float]:
        """Deterministic 768-dim bag-of-tokens + bigram hashed embedding for local pgvector search."""
        vec = [0.0] * EMBEDDING_DIM
        tokens = [
            t for t in re.findall(r"[a-z0-9]+", text.lower())
            if len(t) > 1 and t not in _STOPWORDS
        ]
        if not tokens:
            tokens = ["policy"]

        # Unigrams (higher weight) + bigrams (contextual match) + stem prefixes
        features: list[tuple[str, float]] = []
        for tok in tokens:
            features.append((tok, 2.0))
            if len(tok) >= 5:
                features.append((tok[:5], 1.2))
        for i in range(len(tokens) - 1):
            features.append((f"{tokens[i]}_{tokens[i + 1]}", 2.5))

        for feat, weight in features:
            digest = hashlib.sha256(feat.encode("utf-8")).digest()
            idx1 = int.from_bytes(digest[0:2], "big") % EMBEDDING_DIM
            idx2 = int.from_bytes(digest[2:4], "big") % EMBEDDING_DIM
            sign1 = 1.0 if digest[4] % 2 == 0 else -1.0
            sign2 = 1.0 if digest[5] % 2 == 0 else -1.0
            vec[idx1] += sign1 * weight
            vec[idx2] += sign2 * (weight * 0.5)

        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def generate_text(self, prompt: str, system_instruction: str | None = None) -> str | None:
        if self._client is None:
            return None
        try:
            config = {}
            if system_instruction:
                config["system_instruction"] = system_instruction
            response = self._client.models.generate_content(
                model=self.settings.gemini_chat_model,
                contents=prompt,
                config=config if config else None,
            )
            return (response.text or "").strip() or None
        except Exception:
            return None

    def answer_policy_question(
        self, question: str, retrieved_chunks: list[dict[str, Any]]
    ) -> tuple[str, str]:
        context_lines = []
        for idx, chunk in enumerate(retrieved_chunks, start=1):
            context_lines.append(
                f"[{idx}] {chunk['doc_title']} — {chunk['section']}:\n{chunk['content']}"
            )
        context_block = "\n\n".join(context_lines)

        prompt = (
            f"Answer the university policy question using ONLY the verified policy excerpts below. "
            f"Cite sources inline using [1], [2], etc. Be concise, accurate, and actionable.\n\n"
            f"Policy Excerpts:\n{context_block}\n\n"
            f"Question: {question}"
        )
        live = self.generate_text(
            prompt,
            system_instruction=(
                "You are the CampusOS Official Policy Assistant. Ground every answer in the "
                "provided institutional policy excerpts and include inline citation markers."
            ),
        )
        if live:
            return live, "gemini"

        if not retrieved_chunks:
            return (
                "I could not find a verified university policy excerpt matching your question. "
                "Please contact the Office of the Registrar for formal clarification.",
                "grounded-fallback",
            )

        primary = retrieved_chunks[0]
        bullets = [
            f"- **{c['doc_title']} ({c['section']})** [{i}]: {c['content']}"
            for i, c in enumerate(retrieved_chunks, start=1)
        ]
        answer = (
            f"Based on official university policy (**{primary['doc_title']}**, {primary['section']}) [1]:\n\n"
            f"{primary['content']}\n\n"
            f"**Relevant Policy References:**\n" + "\n".join(bullets)
        )
        return answer, "grounded-fallback"

    def generate_support_plan(
        self,
        student_name: str,
        department: str,
        semester: str,
        gpa: float,
        attendance_rate: float,
        risk_level: str,
    ) -> dict[str, Any]:
        prompt = (
            f"Create a concise academic intervention plan for student {student_name} "
            f"({department}, {semester}) with GPA {gpa:.2f}/4.00, attendance {attendance_rate:.1f}%, "
            f"and risk level '{risk_level}'. Return a short executive summary, 4 concrete action items, "
            f"and 3 campus support resources."
        )
        live = self.generate_text(
            prompt,
            system_instruction="You are an academic success advisor at a modern university.",
        )

        action_items = []
        if attendance_rate < 75.0:
            action_items.append(
                f"Schedule mandatory bi-weekly attendance check-ins to raise attendance from {attendance_rate:.1f}% above the 75% exam eligibility threshold."
            )
        if gpa < 2.5:
            action_items.append(
                f"Enroll in targeted peer-tutoring for core {department} courses to lift GPA from {gpa:.2f} toward 2.75+ this semester."
            )
        action_items.extend(
            [
                "Establish a structured 10-hour/week study block with faculty office hours every Tuesday and Thursday.",
                "Complete a mid-semester progress review with the Department Academic Advisor within 14 days.",
            ]
        )

        resources = [
            f"{department} Peer Tutoring & Study Lab (Mon–Fri, 2:00 PM – 6:00 PM)",
            "Center for Academic Excellence — Exam Strategy & Time Management Workshop",
            "Student Wellness & Counseling Services (Confidential Academic Stress Support)",
        ]

        summary = live or (
            f"{student_name} ({department}, {semester}) is currently flagged as **{risk_level.upper()} RISK** "
            f"with a GPA of {gpa:.2f} and {attendance_rate:.1f}% attendance. Immediate structured intervention "
            f"combining attendance monitoring, faculty office hours, and targeted tutoring is recommended "
            f"to safeguard exam eligibility and restore academic standing."
        )
        return {
            "summary": summary,
            "action_items": action_items[:4],
            "recommended_resources": resources,
        }

    def generate_staffing_recommendations(
        self,
        department: str,
        office_capacity: int,
        overcrowded_days: list[dict[str, Any]],
        peak_count: int,
    ) -> list[str]:
        prompt = (
            f"The {department} office has a daily capacity of {office_capacity} requests. "
            f"In the next 14 days, {len(overcrowded_days)} days are forecasted to exceed capacity "
            f"(peak {peak_count} requests/day). Provide 3 concise, actionable staffing and scheduling recommendations."
        )
        live = self.generate_text(
            prompt,
            system_instruction="You are a university operations planner optimizing campus service offices.",
        )
        if live:
            lines = [
                re.sub(r"^[\-\*\d\.\)\s]+", "", ln).strip()
                for ln in live.splitlines()
                if ln.strip()
            ]
            cleaned = [ln for ln in lines if len(ln) > 15][:4]
            if cleaned:
                return cleaned

        if not overcrowded_days:
            return [
                f"Current {department} staffing levels are sufficient for the next 14 days (peak {peak_count} vs capacity {office_capacity}).",
                "Maintain standard 48-hour SLA processing queues and cross-train 1 backup clerk for unexpected spikes.",
                "Encourage students to use self-service digital certificate portals to keep walk-in volume below 75% capacity.",
            ]

        peak_dates = ", ".join(d["date"] for d in overcrowded_days[:3])
        extra_staff = max(1, math.ceil((peak_count - office_capacity) / 25))
        return [
            f"Deploy {extra_staff} temporary cross-trained staff member(s) to {department} on peak overflow dates ({peak_dates}) to absorb up to {peak_count} daily requests.",
            "Enable staggered online appointment slots and auto-approve pre-verified Character Certificate eligibility checks to cut manual review time by 40%.",
            f"Extend {department} digital queue processing hours by 2 hours/day during peak spikes to prevent SLA deadline breaches.",
        ]

    def generate_bottleneck_report(
        self,
        overdue_items: list[dict[str, Any]],
        dept_counts: dict[str, int],
    ) -> dict[str, Any]:
        prompt = (
            f"Write an executive university bottleneck summary. There are {len(overdue_items)} overdue "
            f"requests past SLA across departments: {dept_counts}. Provide a concise executive summary "
            f"and 3 concrete recommendations to eliminate approval delays."
        )
        live = self.generate_text(
            prompt,
            system_instruction="You are the Chief Operations AI Analyst for CampusOS.",
        )

        if not overdue_items:
            return {
                "executive_summary": live
                or "All departmental approval queues are operating within SLA targets. Zero overdue requests detected across CampusOS.",
                "recommendations": [
                    "Maintain automated eligibility pre-checks to keep turnaround times under 24 hours.",
                    "Review upcoming 14-day workload forecasts to stay ahead of registration and exam surges.",
                ],
                "model_source": "gemini" if live else "grounded-fallback",
            }

        worst_dept = max(dept_counts.items(), key=lambda kv: kv[1])[0]
        avg_delay = round(
            sum(item["hours_overdue"] for item in overdue_items) / len(overdue_items), 1
        )
        summary = live or (
            f"CampusOS detected **{len(overdue_items)} overdue approval request(s)** breaching their 48-hour SLA "
            f"(average delay: **{avg_delay} hours**). The primary bottleneck is currently concentrated in the "
            f"**{worst_dept}** queue ({dept_counts[worst_dept]} overdue item(s)), creating downstream delays "
            f"for verifiable certificate issuance."
        )
        recommendations = [
            f"Trigger immediate SLA escalation alerts to the {worst_dept} approver queue and reassign pending items older than 24 hours.",
            "Batch-approve pre-verified Character Certificate requests where Fee Clearance and Disciplinary Clearance are already green.",
            "Activate temporary delegate approvers during peak academic weeks to maintain a 95%+ on-time SLA compliance rate.",
        ]
        return {
            "executive_summary": summary,
            "recommendations": recommendations,
            "model_source": "gemini" if live else "grounded-fallback",
        }
