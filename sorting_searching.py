"""
sorting_searching.py - Phase 3: Searching and Sorting Operations
================================================================
Implements:
1. Linear Search (O(n)) and Binary Search (O(log n)) for bookings.
2. Custom Merge Sort (O(n log n) stable) and Quick Sort (O(n log n) in-place).
3. Conceptual efficiency comparison block contrasting O(n log n) vs O(n^2) algorithms.
"""

from typing import List, Any, Optional, Dict, Union


# ==============================================================================
# HELPER: UNIFIED ATTRIBUTE/KEY EXTRACTOR
# ==============================================================================

def _extract_val(item: Any, key: str) -> Any:
    """
    Safely extracts value whether item is a Booking object or a dictionary.
    Supports key aliases:
      - 'price' -> item.price or item['price']
      - 'time' / 'start_hour' -> item.start_hour or item['start_hour']
      - 'id' / 'booking_id' -> item.booking_id or item['booking_id']
      - 'duration' -> item.duration_hours or item['duration']
      - 'date' -> item.date_str or item['date']
    """
    if isinstance(item, dict):
        if key in ("id", "booking_id"):
            return item.get("booking_id", item.get("id", 0))
        if key in ("time", "start_hour"):
            return item.get("start_hour", 0)
        if key in ("date", "date_str"):
            return item.get("date", item.get("date_str", ""))
        if key in ("duration", "duration_hours"):
            return item.get("duration", item.get("duration_hours", 0))
        return item.get(key, 0)
    else:
        # Object attribute extraction
        if key in ("id", "booking_id"):
            return getattr(item, "booking_id", getattr(item, "id", 0))
        if key in ("time", "start_hour"):
            return getattr(item, "start_hour", 0)
        if key in ("date", "date_str"):
            return getattr(item, "date_str", getattr(item, "date", ""))
        if key in ("duration", "duration_hours"):
            return getattr(item, "duration_hours", getattr(item, "duration", 0))
        return getattr(item, key, 0)


# ==============================================================================
# 1. SEARCHING ALGORITHMS
# ==============================================================================

def linear_search_bookings(bookings: List[Any], query: str) -> List[Any]:
    """
    Linear Search: O(n) Time Complexity | O(1) Auxiliary Space
    ----------------------------------------------------------
    Iterates sequentially through the collection and returns all bookings
    whose customer name, turf name, date, phone, or booking ID match the query.
    
    Academic Note:
    Linear search is optimal for unsorted or small datasets where the overhead
    of maintaining an index or sorting does not justify binary search.
    """
    if not query or not query.strip():
        return list(bookings)

    clean_query = query.strip().lower()
    results = []

    for item in bookings:
        b_id = str(_extract_val(item, "booking_id"))
        cust = str(_extract_val(item, "customer_name")).lower()
        turf = str(_extract_val(item, "turf_name")).lower()
        date = str(_extract_val(item, "date")).lower()
        phone = str(_extract_val(item, "phone_number")).lower()

        if (
            clean_query in cust
            or clean_query in turf
            or clean_query in date
            or clean_query in phone
            or clean_query == b_id
            or f"#{clean_query}" == b_id
        ):
            results.append(item)

    return results


def binary_search_booking_by_id(sorted_bookings: List[Any], target_id: int) -> Optional[Any]:
    """
    Binary Search: O(log n) Time Complexity | O(1) Auxiliary Space
    --------------------------------------------------------------
    Searches for a specific booking by its unique booking_id using the
    divide-and-conquer binary search technique.
    
    PREREQUISITE:
    The input list must be pre-sorted by booking_id in ascending order.
    
    Complexity Analysis:
    - Best Case:    O(1)     (Target is found at the middle index)
    - Average Case: O(log n) (Search space halved at each iteration)
    - Worst Case:   O(log n) (Target at extreme or not present)
    """
    if not sorted_bookings or target_id is None:
        return None

    low = 0
    high = len(sorted_bookings) - 1

    while low <= high:
        mid = (low + high) // 2
        mid_val = _extract_val(sorted_bookings[mid], "booking_id")

        if mid_val == target_id:
            return sorted_bookings[mid]
        elif mid_val < target_id:
            low = mid + 1
        else:
            high = mid - 1

    return None


# ==============================================================================
# 2. SORTING ALGORITHMS
# ==============================================================================

def merge_sort(items: List[Any], key: str = "price", reverse: bool = False) -> List[Any]:
    """
    Merge Sort: O(n log n) Guaranteed Time | O(n) Auxiliary Space
    -------------------------------------------------------------
    A classical Divide-and-Conquer sorting algorithm.
    1. Divide:  Recursively split the list into two equal sublists.
    2. Conquer: Sort both halves recursively.
    3. Combine: Merge the two sorted halves in linear O(n) time.
    
    Key Features:
    - Stable: Preserves relative order of equal keys (vital for multi-column sorting).
    - Predictable: Never degrades to O(n^2), unlike QuickSort.
    """
    if items is None:
        return []
    if len(items) <= 1:
        return list(items)

    mid = len(items) // 2
    left_half = merge_sort(items[:mid], key=key, reverse=reverse)
    right_half = merge_sort(items[mid:], key=key, reverse=reverse)

    return _merge(left_half, right_half, key=key, reverse=reverse)


def _merge(left: List[Any], right: List[Any], key: str, reverse: bool) -> List[Any]:
    merged = []
    i = j = 0

    while i < len(left) and j < len(right):
        val_left = _extract_val(left[i], key)
        val_right = _extract_val(right[j], key)

        # Comparison based on direction
        if not reverse:
            condition = val_left <= val_right
        else:
            condition = val_left >= val_right

        if condition:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    # Append remaining items
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def quick_sort(items: List[Any], key: str = "price", reverse: bool = False) -> List[Any]:
    """
    Quick Sort: O(n log n) Average Time | O(log n) Stack Space
    ----------------------------------------------------------
    A partition-based Divide-and-Conquer sorting algorithm.
    1. Pivot Selection: Selects middle element as pivot to mitigate worst-case sorted inputs.
    2. Partition: Partitions elements into smaller, equal, and greater buckets.
    3. Recursion: Recursively sorts partitions and concatenates.
    
    Complexity:
    - Best / Average: O(n log n)
    - Worst:          O(n^2) (mitigated via middle-element pivot)
    """
    if items is None:
        return []
    if len(items) <= 1:
        return list(items)

    pivot_item = items[len(items) // 2]
    pivot_val = _extract_val(pivot_item, key)

    less = []
    equal = []
    greater = []

    for item in items:
        val = _extract_val(item, key)
        if val < pivot_val:
            less.append(item)
        elif val > pivot_val:
            greater.append(item)
        else:
            equal.append(item)

    if not reverse:
        return quick_sort(less, key=key, reverse=False) + equal + quick_sort(greater, key=key, reverse=False)
    else:
        return quick_sort(greater, key=key, reverse=True) + equal + quick_sort(less, key=key, reverse=True)


# ==============================================================================
# 3. CONCEPTUAL EFFICIENCY COMPARISON (ACADEMIC VIVA BLOCK)
# ==============================================================================

def get_sorting_complexity_comparison() -> Dict[str, Any]:
    """
    Returns a conceptual performance and complexity comparison block
    documenting O(n log n) vs O(n^2) algorithms for academic review.
    """
    return {
        "summary": "Conceptual Comparison of O(n log n) vs O(n^2) Sorting Algorithms",
        "algorithms": [
            {
                "name": "Merge Sort",
                "paradigm": "Divide & Conquer",
                "best_time": "O(n log n)",
                "average_time": "O(n log n)",
                "worst_time": "O(n log n)",
                "space_complexity": "O(n)",
                "stability": "Yes (Stable)",
                "strengths": "Guaranteed O(n log n) bound; highly stable; ideal for financial/reservation records."
            },
            {
                "name": "Quick Sort",
                "paradigm": "Divide & Conquer (Partitioning)",
                "best_time": "O(n log n)",
                "average_time": "O(n log n)",
                "worst_time": "O(n^2) [rare with good pivot]",
                "space_complexity": "O(log n)",
                "stability": "No (Unstable)",
                "strengths": "Fastest in-memory sort in practice due to exceptional CPU cache locality."
            },
            {
                "name": "Insertion Sort",
                "paradigm": "Incremental / Adaptive",
                "best_time": "O(n) [already sorted]",
                "average_time": "O(n^2)",
                "worst_time": "O(n^2)",
                "space_complexity": "O(1)",
                "stability": "Yes (Stable)",
                "strengths": "Extremely fast for tiny collections (n < 15) or nearly-sorted data."
            },
            {
                "name": "Bubble Sort",
                "paradigm": "Comparison & Swap",
                "best_time": "O(n) [optimized flag]",
                "average_time": "O(n^2)",
                "worst_time": "O(n^2)",
                "space_complexity": "O(1)",
                "stability": "Yes (Stable)",
                "strengths": "Simple to implement; educational baseline for algorithmic analysis."
            }
        ],
        "viva_insight": (
            "Why Merge Sort for TurfBook? In reservation systems, bookings frequently have identical prices "
            "or start hours. Merge Sort is a STABLE sort that guarantees O(n log n) performance even in "
            "adversarial inputs, preserving prior ordering (e.g., booking ID or creation timestamp)."
        )
    }
