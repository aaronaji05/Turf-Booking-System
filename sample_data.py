"""
sample_data.py - Sample Data Injection & Pre-Seeding Utility
=============================================================
Provides pre-populated realistic datasets for:
1. Active turf bookings (Phase 1 Linked List & Phase 2 BST).
2. Waitlisted reservations (Phase 1 FIFO Queue).
3. Competing match requests designed to test Phase 4 Greedy Interval Scheduling.
"""

import json
import os
from typing import Dict, Any, List


SAMPLE_DATA_FILE = os.path.join(os.path.dirname(__file__), "sample_data.json")


def load_raw_sample_data() -> Dict[str, Any]:
    """Loads sample data dictionary from sample_data.json."""
    if not os.path.exists(SAMPLE_DATA_FILE):
        return {"confirmed_bookings": [], "waitlist_entries": [], "optimizer_scenarios": {}}

    try:
        with open(SAMPLE_DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f" [!] Warning: Could not load sample_data.json ({e})")
        return {"confirmed_bookings": [], "waitlist_entries": [], "optimizer_scenarios": {}}


def seed_sample_data(bookings_ll, booking_bst, undo_stack, waitlist_q, force: bool = False) -> int:
    """
    Seeds initial bookings, BST nodes, undo stack, and waitlist queue
    if the database is currently empty (or if force=True).
    Returns count of seeded bookings.
    """
    if bookings_ll.head is not None and not force:
        # Already has data, avoid duplicating
        return 0

    data = load_raw_sample_data()
    seeded_count = 0

    # 1. Seed Confirmed Bookings
    for item in data.get("confirmed_bookings", []):
        b_id = item["booking_id"]
        # Check if already present
        if bookings_ll.id_exists(b_id):
            continue

        inserted = bookings_ll.insert_booking(
            booking_id=b_id,
            customer_name=item["customer_name"],
            phone_number=item["phone_number"],
            turf_name=item["turf_name"],
            date_str=item["date_str"],
            start_hour=item["start_hour"],
            duration_hours=item["duration_hours"],
            price=item["price"]
        )

        if inserted:
            booking_bst.insert(b_id)
            undo_stack.push(b_id)
            seeded_count += 1

    # 2. Seed Waitlist entries
    for item in data.get("waitlist_entries", []):
        waitlist_q.enqueue(
            customer_name=item["customer_name"],
            turf_name=item["turf_name"],
            date_str=item["date_str"],
            duration_hours=item["duration_hours"],
            start_hour=item["start_hour"],
            phone_number=item["phone_number"]
        )

    if seeded_count > 0:
        print(f" -> [SEED] Pre-populated {seeded_count} sample bookings and waitlist into data structures.")

    return seeded_count


def get_optimizer_sample_requests(turf_name: str = "Turf-A", date_str: str = "2026-10-05") -> List[Dict[str, Any]]:
    """
    Returns candidate match requests specifically configured to test
    and demonstrate Greedy Interval Scheduling with collisions.
    """
    data = load_raw_sample_data()
    key = f"{turf_name}_{date_str}"
    scenarios = data.get("optimizer_scenarios", {})

    if key in scenarios:
        return list(scenarios[key])

    # Fallback default scenario if key doesn't exist
    return list(scenarios.get("Turf-A_2026-10-05", []))


def save_sample_data(bookings_ll, waitlist_q=None, file_path: str = None) -> bool:
    """
    Serializes all confirmed bookings from the Linked List (and optionally waitlist queue)
    and permanently writes them to sample_data.json on disk using json.dump().
    Preserves optimizer scenarios and other metadata.
    """
    target_file = file_path or SAMPLE_DATA_FILE

    # 1. Load existing data structure to preserve optimizer scenarios
    raw_data = load_raw_sample_data()
    if not isinstance(raw_data, dict):
        raw_data = {}

    # 2. Serialize confirmed bookings from Linked List
    confirmed_list = []
    if bookings_ll:
        curr = bookings_ll.head
        while curr:
            confirmed_list.append({
                "booking_id": curr.booking_id,
                "customer_name": curr.customer_name,
                "phone_number": getattr(curr, "phone_number", ""),
                "turf_name": curr.turf_name,
                "date_str": curr.date_str,
                "start_hour": curr.start_hour,
                "duration_hours": curr.duration_hours,
                "price": float(curr.price)
            })
            curr = curr.next

    raw_data["confirmed_bookings"] = confirmed_list

    # 3. Serialize waitlist entries from queue if provided
    if waitlist_q is not None:
        waitlist_list = []
        wl_curr = getattr(waitlist_q, "front", None)
        while wl_curr:
            waitlist_list.append({
                "customer_name": wl_curr.customer_name,
                "phone_number": getattr(wl_curr, "phone_number", ""),
                "turf_name": wl_curr.turf_name,
                "date_str": wl_curr.date_str,
                "start_hour": wl_curr.start_hour,
                "duration_hours": wl_curr.duration_hours
            })
            wl_curr = getattr(wl_curr, "next", None)
        raw_data["waitlist_entries"] = waitlist_list

    # 4. Write permanently to disk
    try:
        with open(target_file, "w", encoding="utf-8") as f:
            json.dump(raw_data, f, indent=2)
        print(f" -> [PERSIST] Successfully saved {len(confirmed_list)} bookings to {target_file}")
        return True
    except Exception as e:
        print(f" [!] Error saving bookings to {target_file}: {e}")
        return False

