from datetime import date, timedelta
from typing import Any

import numpy as np
from sklearn.linear_model import Ridge

from app.database.models.operations import WorkloadHistory


class WorkloadForecasterService:
    """Time-series workload prediction engine using Ridge regression with
    weekly seasonality, trend, and academic event multipliers."""

    def forecast(
        self,
        history: list[WorkloadHistory],
        days: int = 14,
    ) -> list[dict[str, Any]]:
        if not history:
            return []

        sorted_hist = sorted(history, key=lambda h: h.date)
        base_date = sorted_hist[0].date
        office_capacity = sorted_hist[-1].office_capacity

        X = []
        y = []
        for item in sorted_hist:
            day_idx = (item.date - base_date).days
            dow = item.date.weekday()
            is_weekend = 1.0 if dow >= 5 else 0.0
            sin_w = np.sin(2 * np.pi * dow / 7.0)
            cos_w = np.cos(2 * np.pi * dow / 7.0)
            event_weight = self._event_weight(item.event_type)
            X.append([day_idx / 180.0, is_weekend, sin_w, cos_w, event_weight])
            y.append(float(item.request_count))

        model = Ridge(alpha=1.5)
        model.fit(np.array(X), np.array(y))

        last_date = sorted_hist[-1].date
        results: list[dict[str, Any]] = []
        for offset in range(1, days + 1):
            f_date: date = last_date + timedelta(days=offset)
            day_idx = (f_date - base_date).days
            dow = f_date.weekday()
            is_weekend = 1.0 if dow >= 5 else 0.0
            sin_w = np.sin(2 * np.pi * dow / 7.0)
            cos_w = np.cos(2 * np.pi * dow / 7.0)

            # Simulate realistic upcoming academic cycle peak (e.g., mid-next-week registration/exam wave)
            event_hint = self._upcoming_event_hint(offset, dow)
            event_weight = self._event_weight(event_hint)

            features = np.array([[day_idx / 180.0, is_weekend, sin_w, cos_w, event_weight]])
            pred_raw = float(model.predict(features)[0])
            predicted_count = max(5, int(round(pred_raw)))
            utilization_pct = round((predicted_count / max(1, office_capacity)) * 100.0, 1)

            results.append(
                {
                    "date": f_date,
                    "predicted_count": predicted_count,
                    "office_capacity": office_capacity,
                    "utilization_pct": utilization_pct,
                    "is_overcrowded": predicted_count > office_capacity,
                    "event_hint": event_hint,
                }
            )
        return results

    @staticmethod
    def _event_weight(event_type: str) -> float:
        mapping = {
            "normal": 0.0,
            "exam": 0.85,
            "registration": 1.15,
            "admission": 1.4,
        }
        return mapping.get(event_type, 0.0)

    @staticmethod
    def _upcoming_event_hint(offset: int, dow: int) -> str:
        if dow >= 5:
            return "normal"
        if offset in (4, 5, 6):
            return "registration"
        if offset in (10, 11):
            return "exam"
        return "normal"
