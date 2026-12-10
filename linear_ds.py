# linear_ds.py - Phase 1 Complete Data Structures

import re
from datetime import datetime


# =============================================================
# OPERATING HOURS
# =============================================================

OPERATING_HOURS = list(range(6, 23))


# =============================================================
# TIME FUNCTIONS
# =============================================================

def parse_12hr_time(time_input: str) -> int:
    """
    Parses flexible 12-hour time formats.

    Examples:
    6 PM
    6pm
    06:00 PM
    6:00pm
    10 AM
    12 PM

    Returns hour in 24-hour format or -1 if invalid.
    """

    if not time_input:
        return -1

    clean = time_input.strip().upper().replace(" ", "")

    match = re.match(
        r"^(\d{1,2})(?::(\d{2}))?(AM|PM)$",
        clean
    )

    if not match:
        return -1

    hour = int(match.group(1))
    minute = int(match.group(2)) if match.group(2) else 0
    period = match.group(3)

    if minute != 0:
        return -1

    if hour < 1 or hour > 12:
        return -1

    if period == "AM":
        hour_24 = 0 if hour == 12 else hour
    else:
        hour_24 = 12 if hour == 12 else hour + 12

    if hour_24 < 6 or hour_24 > 22:
        return -1

    return hour_24


def format_hour_to_12hr(hr: int) -> str:

    period = "AM" if hr < 12 else "PM"

    formatted = hr % 12

    if formatted == 0:
        formatted = 12

    return f"{formatted:02d}:00 {period}"


# =============================================================
# 1. BOOKING NODE
# =============================================================

class Booking:
    """
    Represents one turf reservation node.
    """

    def __init__(
        self,
        booking_id: int,
        customer_name: str,
        phone_number: str,
        turf_name: str,
        date_str: str,
        start_hour: int,
        duration_hours: int,
        price: float
    ):

        self.booking_id = booking_id

        self.customer_name = customer_name

        self.phone_number = phone_number

        self.turf_name = turf_name

        self.date_str = date_str

        self.start_hour = start_hour

        self.duration_hours = duration_hours

        self.end_hour = start_hour + duration_hours

        self.price = price

        self.next = None


    def get_time_slot_display(self) -> str:

        return (
            f"{format_hour_to_12hr(self.start_hour)}"
            f" - "
            f"{format_hour_to_12hr(self.end_hour)}"
        )


# =============================================================
# 2. LINKED LIST
# =============================================================

class BookingLinkedList:
    """
    Linked List for active bookings with conflict detection.
    """

    def __init__(self):

        self.head = None


    def id_exists(self, booking_id: int) -> bool:

        curr = self.head

        while curr:

            if curr.booking_id == booking_id:

                return True

            curr = curr.next

        return False


    def get_booking(self, booking_id: int):
        """
        Retrieves a booking node by its booking ID.
        """
        curr = self.head

        while curr:

            if curr.booking_id == booking_id:

                return curr

            curr = curr.next

        return None



    def get_next_booking_id(self) -> int:
        """
        Automatically generates the next available Booking ID.
        """

        if not self.head:

            return 1

        max_id = 0

        curr = self.head

        while curr:

            if curr.booking_id > max_id:

                max_id = curr.booking_id

            curr = curr.next

        return max_id + 1


    def check_overlap(
        self,
        turf_name: str,
        date_str: str,
        start_hour: int,
        duration_hours: int
    ) -> bool:

        end_hour = start_hour + duration_hours

        curr = self.head

        while curr:

            if (
                curr.turf_name == turf_name
                and
                curr.date_str == date_str
            ):

                if (
                    start_hour < curr.end_hour
                    and
                    end_hour > curr.start_hour
                ):

                    return True

            curr = curr.next

        return False


    def find_available_slots(
        self,
        turf_name: str,
        date_str: str,
        duration_hours: int
    ) -> list:

        available_starts = []

        for hr in OPERATING_HOURS:

            if hr + duration_hours <= 23:

                if not self.check_overlap(
                    turf_name,
                    date_str,
                    hr,
                    duration_hours
                ):

                    available_starts.append(hr)

        return available_starts


    def insert_booking(
        self,
        booking_id: int,
        customer_name: str,
        phone_number: str,
        turf_name: str,
        date_str: str,
        start_hour: int,
        duration_hours: int,
        price: float
    ) -> bool:

        if self.id_exists(booking_id):

            print(
                f"\n [ERROR] Booking ID #{booking_id} "
                f"already exists in the system!"
            )

            return False


        if self.check_overlap(
            turf_name,
            date_str,
            start_hour,
            duration_hours
        ):

            print(
                f"\n [ERROR] Cannot insert: "
                f"Slot collision detected for "
                f"{turf_name} on {date_str}!"
            )

            return False


        new_booking = Booking(
            booking_id,
            customer_name,
            phone_number,
            turf_name,
            date_str,
            start_hour,
            duration_hours,
            price
        )


        new_booking.next = self.head

        self.head = new_booking


        print(
            f"\n -> [SUCCESS] Booking #{booking_id} "
            f"CONFIRMED for {customer_name}!"
        )

        print(
            f"    Date: {date_str}"
            f" | Turf: {turf_name}"
            f" | Slot: {new_booking.get_time_slot_display()}"
            f" | Total: Rs. {price:.2f}"
        )

        return True


    def delete_booking(self, booking_id: int) -> bool:

        curr = self.head

        prev = None

        while curr:

            if curr.booking_id == booking_id:

                if prev:

                    prev.next = curr.next

                else:

                    self.head = curr.next

                print(
                    f"\n -> [DELETED] Booking #{booking_id} "
                    f"for {curr.customer_name} removed."
                )

                return True

            prev = curr

            curr = curr.next

        print(
            f"\n -> [ERROR] Booking #{booking_id} not found."
        )

        return False


    def display_bookings(self):

        if not self.head:

            print(
                "\n  [No Active Bookings in Database]"
            )

            return


        print("\n" + "=" * 105)

        print(
            f"{'ID':<6} | "
            f"{'Customer':<15} | "
            f"{'Phone':<15} | "
            f"{'Turf':<8} | "
            f"{'Date':<12} | "
            f"{'Time Slot':<23} | "
            f"{'Price':<10}"
        )

        print("=" * 105)


        curr = self.head

        while curr:

            print(
                f"#{curr.booking_id:<5} | "
                f"{curr.customer_name:<15} | "
                f"{curr.phone_number:<15} | "
                f"{curr.turf_name:<8} | "
                f"{curr.date_str:<12} | "
                f"{curr.get_time_slot_display():<23} | "
                f"Rs. {curr.price:<8.2f}"
            )

            curr = curr.next


        print("=" * 105)


# =============================================================
# 3. STACK - UNDO OPERATIONS
# =============================================================

class StackNode:

    def __init__(self, booking_id: int):

        self.booking_id = booking_id

        self.next = None


class UndoStack:

    def __init__(self):

        self.top = None


    def push(self, booking_id: int):

        new_node = StackNode(booking_id)

        new_node.next = self.top

        self.top = new_node


    def pop(self) -> int:

        if not self.top:

            return None

        val = self.top.booking_id

        self.top = self.top.next

        return val


# =============================================================
# 4. QUEUE - WAITLIST
# =============================================================

class QueueNode:

    def __init__(
        self,
        customer_name: str,
        turf_name: str,
        date_str: str,
        duration_hours: int,
        start_hour: int,
        phone_number: str = ""
    ):

        self.customer_name = customer_name

        self.turf_name = turf_name

        self.date_str = date_str

        self.duration_hours = duration_hours

        self.start_hour = start_hour

        self.phone_number = phone_number

        self.next = None


class WaitlistQueue:

    def __init__(self):

        self.front = None

        self.rear = None


    def enqueue(
        self,
        customer_name: str,
        turf_name: str,
        date_str: str,
        duration_hours: int,
        start_hour: int,
        phone_number: str = ""
    ):

        new_node = QueueNode(
            customer_name,
            turf_name,
            date_str,
            duration_hours,
            start_hour,
            phone_number
        )


        if not self.rear:

            self.front = self.rear = new_node

        else:

            self.rear.next = new_node

            self.rear = new_node


        print(
            f"\n -> [WAITLIST] {customer_name} "
            f"queued for {turf_name} on {date_str} "
            f"({duration_hours} hr(s)) starting at "
            f"{format_hour_to_12hr(start_hour)}."
        )


    def dequeue(self) -> QueueNode:

        if not self.front:

            print(
                "\n -> [WAITLIST] Queue is currently empty."
            )

            return None


        temp = self.front

        self.front = self.front.next


        if not self.front:

            self.rear = None


        temp.next = None

        return temp


    def extract_first_eligible(
        self,
        turf_name: str,
        date_str: str,
        avail_start_hr: int,
        avail_end_hr: int,
        bookings_ll
    ) -> QueueNode:
        """
        Traverses the queue in FIFO order to find and remove the first eligible
        customer whose requested turf, date, and time slot fit into the newly
        available slot and do not conflict with any active booking.
        Preserves the relative order of all remaining waitlist entries.
        """
        curr = self.front
        prev = None

        while curr:
            curr_end_hr = curr.start_hour + curr.duration_hours

            # 1. Match turf and date
            if curr.turf_name == turf_name and curr.date_str == date_str:
                # 2. Fits within the newly available slot window
                if curr.start_hour >= avail_start_hr and curr_end_hr <= avail_end_hr:
                    # 3. Does not conflict with another active booking
                    if not bookings_ll.check_overlap(curr.turf_name, curr.date_str, curr.start_hour, curr.duration_hours):
                        # Unlink curr from queue
                        if prev:
                            prev.next = curr.next
                            if curr == self.rear:
                                self.rear = prev
                        else:
                            self.front = curr.next
                            if not self.front:
                                self.rear = None
                            elif curr == self.rear:
                                self.rear = None

                        curr.next = None
                        print(
                            f"\n -> [WAITLIST PROMOTION] {curr.customer_name} "
                            f"selected for {turf_name} on {date_str} "
                            f"({curr.duration_hours} hr(s) from {format_hour_to_12hr(curr.start_hour)})."
                        )
                        return curr

            prev = curr
            curr = curr.next

        return None


    def display_waitlist(self):

        if not self.front:

            print(
                "\n  [Waitlist is Empty]"
            )

            return


        print("\n" + "-" * 50)

        print(
            "                CURRENT WAITLIST"
        )

        print("-" * 50)


        curr = self.front

        idx = 1


        while curr:

            print(
                f" {idx}. "
                f"{curr.customer_name:<12} | "
                f"{curr.turf_name} | "
                f"{curr.date_str} "
                f"({curr.duration_hours} hr) | "
                f"{format_hour_to_12hr(curr.start_hour)}"
            )

            curr = curr.next

            idx += 1


        print("-" * 50)


    def enqueue_front(
        self,
        customer_name: str,
        turf_name: str,
        date_str: str,
        duration_hours: int,
        start_hour: int,
        phone_number: str = ""
    ):

        new_node = QueueNode(
            customer_name,
            turf_name,
            date_str,
            duration_hours,
            start_hour,
            phone_number
        )


        if not self.front:

            self.front = self.rear = new_node

        else:

            new_node.next = self.front

            self.front = new_node


        print(
            f"\n -> [WAITLIST] {customer_name} "
            f"reinserted at front for {turf_name} "
            f"on {date_str} starting "
            f"{format_hour_to_12hr(start_hour)}."
        )



# =============================================================
# 5. STACK-BASED EXPRESSION EVALUATOR
# =============================================================

def evaluate_simple_expression(expression: str) -> float:

    def apply_op(ops, values):

        op = ops.pop()

        right = values.pop()

        left = values.pop()


        if op == '+':

            values.append(left + right)

        elif op == '-':

            values.append(left - right)

        elif op == '*':

            values.append(left * right)

        elif op == '/':

            values.append(
                left / right if right != 0 else 0
            )


    def precedence(op):

        if op in ('+', '-'):

            return 1

        if op in ('*', '/'):

            return 2

        return 0


    values = []

    ops = []

    i = 0

    tokens = expression.replace(" ", "")


    while i < len(tokens):

        if tokens[i] == '(':

            ops.append(tokens[i])

            i += 1


        elif tokens[i].isdigit():

            val = 0

            while (
                i < len(tokens)
                and
                (tokens[i].isdigit() or tokens[i] == '.')
            ):

                if tokens[i] == '.':

                    pass

                val = (
                    val * 10
                    +
                    int(tokens[i])
                )

                i += 1

            values.append(float(val))


        elif tokens[i] == ')':

            while (
                ops
                and
                ops[-1] != '('
            ):

                apply_op(
                    ops,
                    values
                )

            if (
                ops
                and
                ops[-1] == '('
            ):

                ops.pop()

            i += 1


        elif tokens[i] in "+-*/":

            while (
                ops
                and
                precedence(ops[-1])
                >=
                precedence(tokens[i])
            ):

                apply_op(
                    ops,
                    values
                )

            ops.append(tokens[i])

            i += 1


        else:

            i += 1


    while ops:

        apply_op(
            ops,
            values
        )


    return values[-1] if values else 0.0