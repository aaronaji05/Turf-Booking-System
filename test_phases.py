"""
test_phases.py - Verification & Automated Test Suite for All 4 Phases
====================================================================
Tests:
- Phase 1: Linear Data Structures (Linked List, Stack, Queue)
- Phase 2: Hierarchical Data Structures (BST, Traversals, BST Search/Delete)
- Phase 3: Searching & Sorting Operations (Linear, Binary Search, Merge Sort, Quick Sort)
- Phase 4: Basic Algorithmic Problem Solving (Greedy Interval Scheduling, Edge Cases)
"""

import unittest
from linear_ds import BookingLinkedList, UndoStack, WaitlistQueue, Booking
from tree_ds import BookingBST, BinaryTree, BinaryTreeNode
from sorting_searching import (
    linear_search_bookings,
    binary_search_booking_by_id,
    merge_sort,
    quick_sort,
    get_sorting_complexity_comparison
)
from greedy_optimizer import (
    SlotRequest,
    greedy_interval_scheduling,
    greedy_multi_turf_scheduler
)


class TestPhase1LinearDS(unittest.TestCase):
    """Verifies Phase 1: Linked List, Stack, Queue implementations."""

    def setUp(self):
        self.ll = BookingLinkedList()
        self.stack = UndoStack()
        self.queue = WaitlistQueue()

    def test_linked_list_insert_and_collision(self):
        # Insert first booking
        ok1 = self.ll.insert_booking(1, "Player A", "9999911111", "Turf-A", "2026-10-05", 10, 2, 1400.0)
        self.assertTrue(ok1)
        self.assertTrue(self.ll.id_exists(1))

        # Insert overlapping booking -> should be rejected by collision detector
        ok2 = self.ll.insert_booking(2, "Player B", "9999922222", "Turf-A", "2026-10-05", 11, 1, 700.0)
        self.assertFalse(ok2)

        # Insert non-overlapping booking -> should succeed
        ok3 = self.ll.insert_booking(3, "Player C", "9999933333", "Turf-A", "2026-10-05", 12, 1, 700.0)
        self.assertTrue(ok3)

    def test_linked_list_delete(self):
        self.ll.insert_booking(1, "Player A", "9999911111", "Turf-A", "2026-10-05", 8, 1, 700.0)
        self.assertTrue(self.ll.id_exists(1))

        deleted = self.ll.delete_booking(1)
        self.assertTrue(deleted)
        self.assertFalse(self.ll.id_exists(1))

    def test_stack_lifo(self):
        self.stack.push(101)
        self.stack.push(102)
        self.assertEqual(self.stack.pop(), 102)
        self.assertEqual(self.stack.pop(), 101)
        self.assertIsNone(self.stack.pop())

    def test_queue_fifo(self):
        self.queue.enqueue("User 1", "Turf-A", "2026-10-05", 1, 18, "999")
        self.queue.enqueue("User 2", "Turf-A", "2026-10-05", 2, 20, "888")

        node1 = self.queue.dequeue()
        self.assertIsNotNone(node1)
        self.assertEqual(node1.customer_name, "User 1")

        node2 = self.queue.dequeue()
        self.assertIsNotNone(node2)
        self.assertEqual(node2.customer_name, "User 2")


class TestPhase2HierarchicalDS(unittest.TestCase):
    """Verifies Phase 2: Binary Search Tree, Traversals, and Deletion."""

    def setUp(self):
        self.bst = BookingBST()
        # Insert IDs: 50, 30, 70, 20, 40, 60, 80
        for b_id in [50, 30, 70, 20, 40, 60, 80]:
            self.bst.insert(b_id)

    def test_bst_search(self):
        self.assertTrue(self.bst.search(50))
        self.assertTrue(self.bst.search(20))
        self.assertTrue(self.bst.search(80))
        self.assertFalse(self.bst.search(999))

    def test_bst_traversals(self):
        # In-order traversal of BST must produce strictly sorted values
        inorder = self.bst.inorder()
        self.assertEqual(inorder, [20, 30, 40, 50, 60, 70, 80])

        preorder = self.bst.preorder()
        self.assertEqual(preorder, [50, 30, 20, 40, 70, 60, 80])

        postorder = self.bst.postorder()
        self.assertEqual(postorder, [20, 40, 30, 60, 80, 70, 50])

    def test_bst_delete_two_children(self):
        # Delete root node 50 (has two children)
        deleted = self.bst.delete(50)
        self.assertTrue(deleted)
        self.assertFalse(self.bst.search(50))
        self.assertEqual(self.bst.inorder(), [20, 30, 40, 60, 70, 80])

    def test_binary_tree_level_order(self):
        # Dual Tree Phase 2: Level-order Binary Tree
        bt = BinaryTree()
        for val in [101, 102, 103, 104, 105]:
            bt.insert_level_order(val)
        self.assertEqual(bt.level_order(), [101, 102, 103, 104, 105])


class TestPhase3SearchingAndSorting(unittest.TestCase):
    """Verifies Phase 3: Searching, Sorting algorithms, and Conceptual Comparison."""

    def setUp(self):
        self.sample_bookings = [
            {"booking_id": 103, "customer_name": "Priya Nair", "turf_name": "Turf-B", "date": "2026-10-05", "start_hour": 8, "duration": 2, "price": 1400.0},
            {"booking_id": 101, "customer_name": "Rohan Sharma", "turf_name": "Turf-A", "date": "2026-10-05", "start_hour": 7, "duration": 2, "price": 700.0},
            {"booking_id": 104, "customer_name": "Vikram Singh", "turf_name": "Turf-C", "date": "2026-10-05", "start_hour": 18, "duration": 2, "price": 2800.0},
            {"booking_id": 102, "customer_name": "Amit Patel", "turf_name": "Turf-A", "date": "2026-10-05", "start_hour": 10, "duration": 1, "price": 700.0}
        ]

    def test_linear_search(self):
        # Search by customer name
        res = linear_search_bookings(self.sample_bookings, "Priya")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["customer_name"], "Priya Nair")

        # Search by turf
        res_turf = linear_search_bookings(self.sample_bookings, "Turf-A")
        self.assertEqual(len(res_turf), 2)

        # Search by ID
        res_id = linear_search_bookings(self.sample_bookings, "104")
        self.assertEqual(len(res_id), 1)

    def test_merge_sort_by_price(self):
        # Ascending sort by price
        sorted_asc = merge_sort(self.sample_bookings, key="price", reverse=False)
        prices = [b["price"] for b in sorted_asc]
        self.assertEqual(prices, [700.0, 700.0, 1400.0, 2800.0])

        # Descending sort by price
        sorted_desc = merge_sort(self.sample_bookings, key="price", reverse=True)
        prices_desc = [b["price"] for b in sorted_desc]
        self.assertEqual(prices_desc, [2800.0, 1400.0, 700.0, 700.0])

    def test_merge_sort_by_time(self):
        sorted_by_time = merge_sort(self.sample_bookings, key="start_hour", reverse=False)
        hours = [b["start_hour"] for b in sorted_by_time]
        self.assertEqual(hours, [7, 8, 10, 18])

    def test_quick_sort(self):
        sorted_by_id = quick_sort(self.sample_bookings, key="booking_id", reverse=False)
        ids = [b["booking_id"] for b in sorted_by_id]
        self.assertEqual(ids, [101, 102, 103, 104])

    def test_binary_search_by_id(self):
        # Pre-sort by booking_id
        sorted_list = merge_sort(self.sample_bookings, key="booking_id", reverse=False)
        found = binary_search_booking_by_id(sorted_list, 103)
        self.assertIsNotNone(found)
        self.assertEqual(found["customer_name"], "Priya Nair")

        not_found = binary_search_booking_by_id(sorted_list, 999)
        self.assertIsNone(not_found)

    def test_conceptual_complexity_comparison(self):
        comp = get_sorting_complexity_comparison()
        self.assertIn("algorithms", comp)
        self.assertEqual(len(comp["algorithms"]), 4)
        algo_names = [a["name"] for a in comp["algorithms"]]
        self.assertIn("Merge Sort", algo_names)
        self.assertIn("Quick Sort", algo_names)


class TestPhase4GreedyOptimizer(unittest.TestCase):
    """Verifies Phase 4: Greedy Interval Scheduling and Multi-Pitch Optimizer."""

    def test_greedy_interval_scheduling_basic(self):
        # Competing requests on Turf-A on 2026-10-05:
        # Req 1: 06:00 - 08:00 (finish: 8)
        # Req 2: 07:00 - 09:00 (finish: 9) -> overlaps with Req 1 (start 7 < finish 8) -> MUST BE REJECTED
        # Req 3: 08:00 - 09:00 (finish: 9) -> compatible (start 8 >= finish 8) -> MUST BE ACCEPTED
        # Req 4: 09:00 - 11:00 (finish: 11) -> compatible -> MUST BE ACCEPTED
        requests = [
            {"request_id": 1, "customer_name": "Req 1", "turf": "Turf-A", "date": "2026-10-05", "start_hour": 6, "duration": 2, "price": 1400.0},
            {"request_id": 2, "customer_name": "Req 2", "turf": "Turf-A", "date": "2026-10-05", "start_hour": 7, "duration": 2, "price": 1400.0},
            {"request_id": 3, "customer_name": "Req 3", "turf": "Turf-A", "date": "2026-10-05", "start_hour": 8, "duration": 1, "price": 700.0},
            {"request_id": 4, "customer_name": "Req 4", "turf": "Turf-A", "date": "2026-10-05", "start_hour": 9, "duration": 2, "price": 1400.0},
        ]

        result = greedy_interval_scheduling(requests, turf_name="Turf-A", date_str="2026-10-05")

        accepted_ids = [item["request_id"] for item in result.accepted_bookings]
        rejected_ids = [item["request_id"] for item in result.rejected_requests]

        self.assertEqual(accepted_ids, [1, 3, 4])
        self.assertEqual(rejected_ids, [2])
        self.assertEqual(result.total_revenue, 1400.0 + 700.0 + 1400.0)
        self.assertEqual(result.total_hours_booked, 5)
        self.assertTrue(result.utilization_rate_pct > 0)

    def test_greedy_edge_cases(self):
        # Edge Case 1: Empty list
        empty_res = greedy_interval_scheduling([])
        self.assertEqual(len(empty_res.accepted_bookings), 0)
        self.assertEqual(empty_res.total_revenue, 0.0)

        # Edge Case 2: All identical/overlapping requests
        all_overlapping = [
            {"request_id": 10, "customer_name": "Overlap 1", "turf": "Turf-A", "date": "2026-10-05", "start_hour": 18, "duration": 2, "price": 1400.0},
            {"request_id": 11, "customer_name": "Overlap 2", "turf": "Turf-A", "date": "2026-10-05", "start_hour": 18, "duration": 2, "price": 1400.0},
            {"request_id": 12, "customer_name": "Overlap 3", "turf": "Turf-A", "date": "2026-10-05", "start_hour": 19, "duration": 2, "price": 1400.0},
        ]
        res = greedy_interval_scheduling(all_overlapping)
        self.assertEqual(len(res.accepted_bookings), 1)
        self.assertEqual(len(res.rejected_requests), 2)

        # Edge Case 3: Out of operating bounds (start before 6 or end after 23)
        out_of_bounds = [
            {"request_id": 99, "customer_name": "Early Bird", "turf": "Turf-A", "date": "2026-10-05", "start_hour": 4, "duration": 2, "price": 1400.0},
            {"request_id": 100, "customer_name": "Midnight Match", "turf": "Turf-A", "date": "2026-10-05", "start_hour": 22, "duration": 3, "price": 2100.0}
        ]
        res_oob = greedy_interval_scheduling(out_of_bounds)
        self.assertEqual(len(res_oob.accepted_bookings), 0)
        self.assertEqual(len(res_oob.rejected_requests), 2)

    def test_multi_turf_scheduler(self):
        # Two requests competing for the exact same slot 18:00 - 20:00
        # Multi-turf scheduler should allocate one to Turf-A and the second to Turf-B!
        requests = [
            {"request_id": 1, "customer_name": "Team Alpha", "turf": "Turf-A", "date": "2026-10-05", "start_hour": 18, "duration": 2, "price": 1400.0},
            {"request_id": 2, "customer_name": "Team Beta", "turf": "Turf-A", "date": "2026-10-05", "start_hour": 18, "duration": 2, "price": 1400.0},
        ]

        multi_res = greedy_multi_turf_scheduler(requests, available_turfs=["Turf-A", "Turf-B"])
        self.assertEqual(multi_res["total_accepted"], 2)
        self.assertEqual(len(multi_res["turf_allocations"]["Turf-A"]), 1)
        self.assertEqual(len(multi_res["turf_allocations"]["Turf-B"]), 1)
        self.assertEqual(multi_res["total_unallocated"], 0)


class TestFlaskWorkflowIntegration(unittest.TestCase):
    """Verifies that Phase 3 and Phase 4 routes and active workflows work seamlessly in Flask."""

    def setUp(self):
        from app import app
        self.app = app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_sorting_comparison_api(self):
        # Phase 3 Conceptual Comparison API endpoint
        response = self.client.get("/api/sorting-comparison")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn("algorithms", data)
        self.assertEqual(len(data["algorithms"]), 4)

    def test_greedy_optimizer_api(self):
        # Phase 4 Greedy Optimizer API endpoint
        response = self.client.get("/api/optimize-schedule?turf=Turf-A&date=2026-10-05")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn("accepted_bookings", data)
        self.assertIn("rejected_requests", data)
        self.assertIn("utilization_rate_pct", data)

    def test_my_bookings_workflow_with_search_and_sort(self):
        # Authenticate admin session (global visibility)
        with self.client.session_transaction() as sess:
            sess["user"] = "admin"
            sess["email"] = "admin@turfbook.com"
            sess["is_admin"] = True

        # Test search query across global bookings
        res_search = self.client.get("/my-bookings?search=Rohan")
        self.assertEqual(res_search.status_code, 200)
        self.assertIn(b"Rohan", res_search.data)

        # Test sort by price descending
        res_sort = self.client.get("/my-bookings?sort=price_desc")
        self.assertEqual(res_sort.status_code, 200)
        self.assertTrue(b"Optimized Sort" in res_sort.data or b"Merge Sort" in res_sort.data)

    def test_regular_user_scoped_bookings(self):
        # Brand-new regular user gets an empty booking list
        with self.client.session_transaction() as sess:
            sess["user"] = "BrandNewUser"
            sess["email"] = "brandnew@example.com"
            sess["is_admin"] = False

        res_empty = self.client.get("/my-bookings")
        self.assertEqual(res_empty.status_code, 200)
        self.assertIn(b"No Bookings Yet", res_empty.data)

        # Regular user with bookings only sees their own
        with self.client.session_transaction() as sess:
            sess["user"] = "Rohan Sharma"
            sess["email"] = "rohan@gmail.com"
            sess["is_admin"] = False

        res_rohan = self.client.get("/my-bookings")
        self.assertEqual(res_rohan.status_code, 200)
        self.assertIn(b"Rohan Sharma", res_rohan.data)
        self.assertNotIn(b"Vikram Singh", res_rohan.data)

    def test_unauthorized_user_blocked_from_optimizer(self):
        # Regular users attempting to access /optimizer directly via URL must be blocked
        with self.client.session_transaction() as sess:
            sess["user"] = "Rohan Sharma"
            sess["email"] = "rohan@gmail.com"
            sess["is_admin"] = False

        res_blocked = self.client.get("/optimizer")
        self.assertEqual(res_blocked.status_code, 302)
        self.assertIn("/dashboard", res_blocked.headers.get("Location", ""))

    def test_optimizer_page_and_commit(self):
        # Authenticate admin session
        with self.client.session_transaction() as sess:
            sess["user"] = "admin"
            sess["email"] = "admin@turfbook.com"
            sess["is_admin"] = True

        # Visit optimizer view
        res_opt = self.client.get("/optimizer?turf=Turf-A&date=2026-10-05")
        self.assertEqual(res_opt.status_code, 200)
        self.assertTrue(b"Smart Schedule Optimizer" in res_opt.data or b"Greedy Schedule Optimizer" in res_opt.data)

    def test_booking_creation_persistence_and_reload(self):
        import json
        from app import bookings, reload_bookings_from_disk
        from sample_data import SAMPLE_DATA_FILE

        # Back up existing sample_data.json content
        with open(SAMPLE_DATA_FILE, "r", encoding="utf-8") as f:
            backup_data = json.load(f)

        try:
            # Login as a test player
            with self.client.session_transaction() as sess:
                sess["user"] = "PersistenceTester"
                sess["email"] = "tester@example.com"
                sess["is_admin"] = False

            # Create a new booking on an open date
            res_post = self.client.post("/booking", data={
                "name": "PersistenceTester",
                "phone": "9988776655",
                "turf": "B",
                "date": "2026-11-20",
                "time": "14:00",
                "duration": "1"
            }, follow_redirects=True)
            self.assertEqual(res_post.status_code, 200)

            # 1. Verify written permanently to sample_data.json on disk
            with open(SAMPLE_DATA_FILE, "r", encoding="utf-8") as f:
                disk_data = json.load(f)
            names_on_disk = [b["customer_name"] for b in disk_data["confirmed_bookings"]]
            self.assertIn("PersistenceTester", names_on_disk)

            # 2. Simulate server restart: force clear in-memory state and reload from disk
            reload_bookings_from_disk(force=True)

            # 3. Verify the booking survives and exists in active Linked List
            found = False
            curr = bookings.head
            while curr:
                if curr.customer_name == "PersistenceTester":
                    found = True
                    break
                curr = curr.next
            self.assertTrue(found)

            # 4. Verify displayed in scoped /my-bookings view
            res_view = self.client.get("/my-bookings")
            self.assertIn(b"PersistenceTester", res_view.data)

        finally:
            # Restore backup to keep sample_data.json pristine
            with open(SAMPLE_DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(backup_data, f, indent=2)
            reload_bookings_from_disk(force=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)

