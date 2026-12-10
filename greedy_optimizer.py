"""
greedy_optimizer.py - Phase 4: Basic Algorithmic Problem Solving
================================================================
Algorithm: Greedy Interval Scheduling (Optimal Turf Slot Allocation)
Problem:   Activity Selection / Multi-Booking Collision Optimization

Mathematical Formulation:
-------------------------
Given a set S = {a_1, a_2, ..., a_n} of n competing match booking requests,
each with start time s_i and duration d_i (finish time f_i = s_i + d_i):
Find a maximum-size subset of mutually compatible (non-overlapping) requests.
Two requests a_i and a_j are compatible if:
  s_i >= f_j  OR  s_j >= f_i

Greedy Choice Property:
-----------------------
Select the request a_k with the EARLIEST FINISH TIME (f_k).
This greedy, locally optimal decision leaves the maximum remaining time
unoccupied for subsequent compatible match bookings.
Time Complexity:  O(n log n) [due to sorting by finish time] + O(n) greedy scan = O(n log n).
Space Complexity: O(n) to store schedule partitions and audit logs.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field


# Operating window: 06:00 to 23:00 (17 available pitch hours)
OPERATING_START_HOUR = 6
OPERATING_END_HOUR = 23
TOTAL_DAILY_OPERATING_HOURS = OPERATING_END_HOUR - OPERATING_START_HOUR  # 17 hours


@dataclass
class SlotRequest:
    """Represents a candidate booking request competing for turf allocation."""
    request_id: int
    customer_name: str
    phone: str
    turf_name: str
    date_str: str
    start_hour: int
    duration_hours: int
    price: float
    end_hour: int = field(init=False)

    def __post_init__(self):
        self.end_hour = self.start_hour + self.duration_hours

    def get_time_display(self) -> str:
        s_p = "AM" if self.start_hour < 12 else "PM"
        s_h = self.start_hour % 12 or 12
        e_p = "AM" if self.end_hour < 12 else "PM"
        e_h = self.end_hour % 12 or 12
        return f"{s_h:02d}:00 {s_p} - {e_h:02d}:00 {e_p}"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "request_id": self.request_id,
            "customer_name": self.customer_name,
            "phone": self.phone,
            "turf_name": self.turf_name,
            "date": self.date_str,
            "start_hour": self.start_hour,
            "duration": self.duration_hours,
            "end_hour": self.end_hour,
            "time": self.get_time_display(),
            "price": self.price,
        }


@dataclass
class OptimizationResult:
    """Holds the outputs of the Greedy Interval Scheduling optimization."""
    algorithm_name: str
    turf_name: str
    date_str: str
    accepted_bookings: List[Dict[str, Any]]
    rejected_requests: List[Dict[str, Any]]
    total_revenue: float
    total_hours_booked: int
    utilization_rate_pct: float
    decision_log: List[str]
    total_requests_processed: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "algorithm_name": self.algorithm_name,
            "turf_name": self.turf_name,
            "date": self.date_str,
            "accepted_bookings": self.accepted_bookings,
            "rejected_requests": self.rejected_requests,
            "total_revenue": self.total_revenue,
            "total_hours_booked": self.total_hours_booked,
            "utilization_rate_pct": self.utilization_rate_pct,
            "decision_log": self.decision_log,
            "total_requests_processed": self.total_requests_processed,
            "summary": (
                f"Smart schedule optimization allocated {len(self.accepted_bookings)} conflict-free bookings "
                f"out of {self.total_requests_processed} requests, generating Rs. {self.total_revenue:.2f} "
                f"at {self.utilization_rate_pct:.1f}% pitch capacity."
            )
        }


def _coerce_to_request(item: Any, default_turf: str = "Turf-A", default_date: str = "2026-10-05") -> Optional[SlotRequest]:
    """Coerces dicts or SlotRequest objects into validated SlotRequest instances."""
    if isinstance(item, SlotRequest):
        return item
    if isinstance(item, dict):
        req_id = item.get("request_id", item.get("booking_id", item.get("id", 1)))
        cust = item.get("customer_name", item.get("name", "Player"))
        phone = item.get("phone", item.get("phone_number", "9876543210"))
        turf = item.get("turf_name", item.get("turf", default_turf))
        date_str = item.get("date_str", item.get("date", default_date))
        start_hr = int(item.get("start_hour", item.get("time", 6)))
        duration = int(item.get("duration_hours", item.get("duration", 1)))
        price = float(item.get("price", 700.0 * duration))
        return SlotRequest(
            request_id=req_id,
            customer_name=cust,
            phone=phone,
            turf_name=turf,
            date_str=date_str,
            start_hour=start_hr,
            duration_hours=duration,
            price=price
        )
    return None


def greedy_interval_scheduling(
    requests: List[Any],
    turf_name: Optional[str] = None,
    date_str: Optional[str] = None
) -> OptimizationResult:
    """
    Greedy Interval Scheduling Algorithm (Earliest Finish Time First).
    ==================================================================
    Step 1: Filter requests matching the specific turf and date (if specified).
    Step 2: Discard requests outside operating window [06:00, 23:00].
    Step 3: Sort candidate requests by finish time in ascending order:
            Primary key:   end_hour (f_i)
            Secondary key: start_hour (s_i)
            Tertiary key:  -price (higher revenue on exact tie)
    Step 4: Greedily accept candidate if its start_hour >= finish time of
            the previously accepted request.
            Otherwise, reject and log collision.
    """
    decision_log = []
    accepted = []
    rejected = []

    valid_candidates: List[SlotRequest] = []
    for r in (requests or []):
        req_obj = _coerce_to_request(r)
        if not req_obj:
            continue

        # Optional turf/date filter
        if turf_name and req_obj.turf_name.upper() != turf_name.upper():
            continue
        if date_str and req_obj.date_str != date_str:
            continue

        # Check operating bounds
        if req_obj.start_hour < OPERATING_START_HOUR or req_obj.end_hour > OPERATING_END_HOUR:
            rejection_info = req_obj.to_dict()
            rejection_info["rejection_reason"] = (
                f"Outside operating hours ({req_obj.get_time_display()}). "
                f"Facility open {OPERATING_START_HOUR:02d}:00 - {OPERATING_END_HOUR:02d}:00."
            )
            rejected.append(rejection_info)
            decision_log.append(f"[OUT-OF-BOUNDS] Request #{req_obj.request_id} ({req_obj.customer_name}): {rejection_info['rejection_reason']}")
            continue

        valid_candidates.append(req_obj)

    effective_turf = turf_name or (valid_candidates[0].turf_name if valid_candidates else "Turf-A")
    effective_date = date_str or (valid_candidates[0].date_str if valid_candidates else "2026-10-05")

    # Step 3: Greedy Sort (Earliest Finish Time First)
    valid_candidates.sort(key=lambda req: (req.end_hour, req.start_hour, -req.price))

    decision_log.append(
        f"Indexed {len(valid_candidates)} candidate match requests for priority slot allocation."
    )

    # Step 4: Greedy scan
    last_finish_hour = -1

    for req in valid_candidates:
        if req.start_hour >= last_finish_hour:
            # Compatible with previously scheduled interval
            accepted.append(req.to_dict())
            decision_log.append(
                f"[ACCEPTED] Request #{req.request_id} ({req.customer_name}) "
                f"scheduled for {req.get_time_display()} (Finishes: {req.end_hour:02d}:00, Price: Rs. {req.price:.2f})."
            )
            last_finish_hour = req.end_hour
        else:
            # Overlap detected
            rejection_info = req.to_dict()
            rejection_info["rejection_reason"] = (
                f"Collides with scheduled slot ending at {last_finish_hour:02d}:00 "
                f"(Requested start: {req.start_hour:02d}:00)."
            )
            rejected.append(rejection_info)
            decision_log.append(
                f"[REJECTED / WAITLIST] Request #{req.request_id} ({req.customer_name}): "
                f"Collision at {req.get_time_display()} (Conflict with prior finish {last_finish_hour:02d}:00)."
            )

    total_revenue = sum(item["price"] for item in accepted)
    total_hours = sum(item["duration"] for item in accepted)
    utilization_pct = round((total_hours / TOTAL_DAILY_OPERATING_HOURS) * 100, 2)

    return OptimizationResult(
        algorithm_name="Smart Slot Allocator (Automated Conflict Resolution)",
        turf_name=effective_turf,
        date_str=effective_date,
        accepted_bookings=accepted,
        rejected_requests=rejected,
        total_revenue=total_revenue,
        total_hours_booked=total_hours,
        utilization_rate_pct=utilization_pct,
        decision_log=decision_log,
        total_requests_processed=len(valid_candidates) + len(rejected)
    )


def greedy_multi_turf_scheduler(
    requests: List[Any],
    available_turfs: Optional[List[str]] = None,
    date_str: Optional[str] = None
) -> Dict[str, Any]:
    """
    Multi-Pitch Greedy Scheduler:
    Distributes requests across multiple turfs (Turf-A, Turf-B, Turf-C) to maximize
    overall facility capacity and revenue.
    """
    if available_turfs is None:
        available_turfs = ["Turf-A", "Turf-B", "Turf-C"]

    all_coerced = [_coerce_to_request(r) for r in (requests or [])]
    valid_requests = [r for r in all_coerced if r is not None]

    if date_str:
        valid_requests = [r for r in valid_requests if r.date_str == date_str]

    # Sort globally by finish time
    valid_requests.sort(key=lambda r: (r.end_hour, r.start_hour, -r.price))

    # Maintain last occupied finish hour for each turf
    turf_last_finish = {t: -1 for t in available_turfs}
    turf_allocations: Dict[str, List[Dict[str, Any]]] = {t: [] for t in available_turfs}
    unallocated: List[Dict[str, Any]] = []
    log: List[str] = []

    for req in valid_requests:
        # First try preferred turf if available
        preferred = req.turf_name
        allocated = False

        candidate_turfs = [preferred] + [t for t in available_turfs if t != preferred]
        for t in candidate_turfs:
            if t in turf_last_finish and req.start_hour >= turf_last_finish[t]:
                allocated_dict = req.to_dict()
                allocated_dict["allocated_turf"] = t
                turf_allocations[t].append(allocated_dict)
                turf_last_finish[t] = req.end_hour
                log.append(f"Request #{req.request_id} ({req.customer_name}) assigned to {t} ({req.get_time_display()}).")
                allocated = True
                break

        if not allocated:
            rej = req.to_dict()
            rej["rejection_reason"] = "All available pitches occupied during requested slot window."
            unallocated.append(rej)
            log.append(f"Request #{req.request_id} ({req.customer_name}) could not be accommodated on any pitch.")

    total_accepted = sum(len(lst) for lst in turf_allocations.values())
    total_revenue = sum(
        sum(item["price"] for item in lst)
        for lst in turf_allocations.values()
    )

    return {
        "turf_allocations": turf_allocations,
        "unallocated_requests": unallocated,
        "total_accepted": total_accepted,
        "total_unallocated": len(unallocated),
        "total_revenue": total_revenue,
        "decision_log": log
    }
