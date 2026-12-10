import json
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, session, flash

from linear_ds import (
    BookingLinkedList,
    UndoStack,
    WaitlistQueue,
    evaluate_simple_expression,
    parse_12hr_time,
    format_hour_to_12hr
)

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

from sample_data import (
    seed_sample_data,
    get_optimizer_sample_requests,
    save_sample_data
)


app = Flask(__name__)

# Secret key used to maintain login sessions
app.secret_key = "turf_booking_secret_key_2026"


# =============================================================
# DATA STRUCTURES & PERSISTENT STORAGE
# =============================================================

bookings = BookingLinkedList()
undo_stack = UndoStack()
waitlist = WaitlistQueue()
booking_tree = BookingBST()
general_tree = BinaryTree()


def reload_bookings_from_disk(force: bool = False):
    """
    Loads confirmed bookings and waitlist entries from sample_data.json
    into runtime data structures.
    """
    if force:
        bookings.head = None
        booking_tree.root = None
        general_tree.root = None
        undo_stack.top = None
        waitlist.front = None
        waitlist.rear = None
        waitlist.size = 0

    if bookings.head is None:
        seed_sample_data(bookings, booking_tree, undo_stack, waitlist)
        _curr = bookings.head
        while _curr:
            general_tree.insert_level_order(_curr.booking_id)
            _curr = _curr.next


def save_bookings_to_disk() -> bool:
    """
    Serializes current active bookings and waitlist into dictionaries
    and permanently writes them to sample_data.json on disk.
    """
    return save_sample_data(bookings, waitlist)


# Initial load of persistent records on startup
reload_bookings_from_disk()


@app.before_request
def ensure_records_loaded():
    """Guarantees records survive server restarts and stay synchronized."""
    if bookings.head is None:
        reload_bookings_from_disk()


# =============================================================
# TURF PRICE CALCULATION
# =============================================================

def calculate_turf_price(turf_choice, duration_hours):

    rates = {
        "A": 700.0,
        "B": 700.0,
        "C": 1400.0
    }

    return rates.get(
        turf_choice.upper(),
        0.0
    ) * duration_hours


# =============================================================
# DATE VALIDATION
# =============================================================

def validate_date(date_text):

    try:

        booking_date = datetime.strptime(
            date_text.strip(),
            "%Y-%m-%d"
        ).date()

        if booking_date < datetime.today().date():

            print(
                " [!] You cannot book slots for a past date."
            )

            return False

        return True

    except ValueError:

        print(
            " [!] Invalid Date format! "
            "Use strictly YYYY-MM-DD."
        )

        return False


# =============================================================
# HOME
# =============================================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# =============================================================
# LOGIN & AUTHENTICATION ROUTE
# =============================================================

@app.route("/login-page")
def login_page():
    return redirect(url_for("login"))


@app.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        # Support entering username in the login form's primary field
        if not username and email and "@" not in email:
            username = email

        if not username and not email:
            flash("Username or email is required.", "danger")
            return redirect(url_for("login"))

        # Explicit Admin Credential Check
        is_admin = (
            username.lower() == "admin"
            or email.lower() in ["admin", "admin@turfbook.com"]
        )

        if is_admin:
            if password and password not in ["admin", "123456"]:
                flash("Invalid admin credentials.", "danger")
                return redirect(url_for("login"))

            session.clear()
            session["user"] = "admin"
            session["email"] = "admin@turfbook.com"
            session["is_admin"] = True
            session.permanent = False
            return redirect(url_for("dashboard"))

        # Regular user lookup in users.json
        try:
            with open("users.json", "r") as file:
                data = json.load(file)
        except FileNotFoundError:
            data = {"users": []}

        matched_user = None
        for u in data.get("users", []):
            u_email = u.get("email", "").lower()
            u_name = u.get("name", "").lower()
            if (email and u_email == email.lower()) or (username and u_name == username.lower()):
                matched_user = u
                break

        if matched_user:
            if password and matched_user.get("password", "") != password:
                flash("Invalid email or password.", "danger")
                return redirect(url_for("login"))

            session.clear()
            session["user"] = matched_user.get("name", username or email)
            session["email"] = matched_user.get("email", email)
            # Regular user credentials MUST be flagged as is_admin: False
            session["is_admin"] = False
            session.permanent = False
            return redirect(url_for("dashboard"))

        # Quick login / direct test post support (without password)
        if not password and (username or email):
            uname = username or email
            session.clear()
            session["user"] = uname
            session["email"] = email or f"{uname.lower().replace(' ', '')}@example.com"
            session["is_admin"] = False
            session.permanent = False
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "danger")
        return redirect(url_for("login"))

    return render_template(
        "login.html"
    )


# =============================================================
# REGISTER
# =============================================================

@app.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        try:

            with open(
                "users.json",
                "r"
            ) as file:

                data = json.load(file)

        except FileNotFoundError:

            data = {
                "users": []
            }

        for user in data.get("users", []):

            if (
                user.get("email", "").lower()
                == email.lower()
            ):

                return "Email already registered."

        data["users"].append({
            "name": name,
            "email": email,
            "password": password
        })

        with open(
            "users.json",
            "w"
        ) as file:

            json.dump(
                data,
                file,
                indent=4
            )

        return redirect(
            url_for("login")
        )

    return render_template(
        "register.html"
    )


# =============================================================
# DASHBOARD
# =============================================================

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect(
            url_for("login")
        )

    is_admin = session.get("is_admin", False)

    return render_template(
        "dashboard.html",
        user=session.get("user", ""),
        is_admin=is_admin
    )


# =============================================================
# BOOKING
# =============================================================

@app.route(
    "/booking",
    methods=["GET", "POST"]
)
def booking():

    # User must be logged in
    if "user" not in session:

        return redirect(
            url_for("login")
        )

    # Display booking page
    if request.method == "GET":

        return render_template(
            "booking.html"
        )

    # Process booking
    if request.method == "POST":

        try:

            name = request.form.get(
                "name",
                ""
            ).strip()

            phone_number = request.form.get(
                "phone",
                ""
            ).strip()

            turf_type = request.form.get(
                "turf",
                ""
            ).upper()

            date_str = request.form.get(
                "date",
                ""
            )

            time_str = request.form.get(
                "time",
                ""
            )

            duration = int(
                request.form.get(
                    "duration",
                    "0"
                )
            )


            # -------------------------------------------------
            # VALIDATION
            # -------------------------------------------------

            if not name:

                return "Customer name cannot be empty."

            if not phone_number:

                return "Phone number cannot be empty."

            if not phone_number.isdigit():

                return (
                    "Phone number must contain "
                    "only digits."
                )

            if len(phone_number) < 10:

                return (
                    "Please enter a valid phone number."
                )

            if turf_type not in [
                "A",
                "B",
                "C"
            ]:

                return "Invalid turf type."

            if duration <= 0:

                return (
                    "Duration must be greater than zero."
                )

            if not validate_date(date_str):

                return (
                    "Invalid or past booking date."
                )


            # -------------------------------------------------
            # TIME
            # -------------------------------------------------

            try:

                time_parts = time_str.split(":")

                start_hr = int(
                    time_parts[0]
                )

                if (
                    start_hr < 0
                    or
                    start_hr > 23
                ):

                    return "Invalid start time."

            except Exception:

                return "Invalid start time."


            if start_hr < 6:

                return (
                    "Booking starts from 06:00 AM."
                )

            if start_hr + duration > 23:

                return (
                    "Booking cannot extend "
                    "beyond 11:00 PM."
                )


            # -------------------------------------------------
            # TURF
            # -------------------------------------------------

            turf_name = f"Turf-{turf_type}"


            # -------------------------------------------------
            # CHECK OVERLAP
            # -------------------------------------------------

            if bookings.check_overlap(
                turf_name,
                date_str,
                start_hr,
                duration
            ):

                waitlist.enqueue(
                    name,
                    turf_name,
                    date_str,
                    duration,
                    start_hr,
                    phone_number
                )

                # Persist updated waitlist to disk
                save_bookings_to_disk()

                print(
                    f"[WAITLIST] {name} added to waitlist."
                )

                return redirect(
                    url_for(
                        "web_waitlist"
                    )
                )


            # -------------------------------------------------
            # CREATE BOOKING
            # -------------------------------------------------

            booking_id = (
                bookings.get_next_booking_id()
            )

            price = calculate_turf_price(
                turf_type,
                duration
            )


            success = bookings.insert_booking(
                booking_id,
                name,
                phone_number,
                turf_name,
                date_str,
                start_hr,
                duration,
                price
            )


            if not success:

                return (
                    "Booking could not be created."
                )


            # -------------------------------------------------
            # STACK
            # -------------------------------------------------

            undo_stack.push(
                booking_id
            )


            # BST & General Binary Tree
            # -------------------------------------------------

            booking_tree.insert(
                booking_id
            )
            general_tree.insert_level_order(
                booking_id
            )

            # Persist newly created booking to sample_data.json on disk
            save_bookings_to_disk()

            print(
                f"[SUCCESS] Web Booking #{booking_id} created."
            )

            print(
                f"  Customer: {name}"
            )

            print(
                f"  Phone: {phone_number}"
            )

            print(
                f"  Total Price: Rs. {price:.2f}"
            )


            return redirect(
                url_for("dashboard")
            )


        except ValueError:

            return (
                "Invalid input. "
                "Please check your booking details."
            )


        except Exception as e:

            return (
                f"An error occurred: {e}"
            )


# =============================================================
# SCOPED "MY BOOKINGS" ROUTE (ROLE-BASED FILTERING)
# =============================================================

@app.route("/my-bookings")
def my_bookings():

    if "user" not in session:
        return redirect(
            url_for("login")
        )

    current_user = session.get("user", "")
    is_admin = session.get("is_admin", False)

    # Retrieve all system bookings from Linked List
    all_bookings = []
    current = bookings.head

    while current:
        all_bookings.append({
            "booking_id": current.booking_id,
            "customer_name": current.customer_name,
            "phone_number": current.phone_number,
            "turf_name": current.turf_name,
            "date": current.date_str,
            "time": current.get_time_slot_display(),
            "duration": current.duration_hours,
            "start_hour": current.start_hour,
            "price": current.price
        })
        current = current.next

    # Loophole Fix: Regular users only see their own bookings. New users get an empty list.
    if not is_admin:
        user_bookings = [
            b for b in all_bookings
            if b["customer_name"].strip().lower() == current_user.strip().lower()
        ]
    else:
        user_bookings = list(all_bookings)  # Admin sees all global reservations

    # -------------------------------------------------------------
    # PHASE 3: SEARCHING (Linear Search & Binary Search by ID)
    # -------------------------------------------------------------
    search_query = request.args.get("search", "").strip()
    if search_query:
        if search_query.isdigit() and user_bookings:
            # Demonstrate Binary Search (O(log n)) on ID-sorted list
            sorted_by_id = merge_sort(user_bookings, key="booking_id", reverse=False)
            found = binary_search_booking_by_id(sorted_by_id, int(search_query))
            user_bookings = [found] if found else []
        else:
            # Linear Search (O(n)) across customer, turf, date
            user_bookings = linear_search_bookings(user_bookings, search_query)

    # -------------------------------------------------------------
    # PHASE 3: SORTING TECHNIQUE (Merge Sort O(n log n) & Quick Sort)
    # -------------------------------------------------------------
    sort_option = request.args.get("sort", "id_asc").lower().strip()
    if sort_option == "price_asc":
        user_bookings = merge_sort(user_bookings, key="price", reverse=False)
    elif sort_option == "price_desc":
        user_bookings = merge_sort(user_bookings, key="price", reverse=True)
    elif sort_option == "time_asc":
        user_bookings = merge_sort(user_bookings, key="start_hour", reverse=False)
    elif sort_option == "time_desc":
        user_bookings = merge_sort(user_bookings, key="start_hour", reverse=True)
    elif sort_option == "id_desc":
        user_bookings = merge_sort(user_bookings, key="booking_id", reverse=True)
    elif sort_option == "id":
        user_bookings = quick_sort(user_bookings, key="booking_id", reverse=False)
    else:  # default id_asc
        user_bookings = merge_sort(user_bookings, key="booking_id", reverse=False)

    return render_template(
        "my_bookings.html",
        bookings=user_bookings,
        search_query=search_query,
        current_sort=sort_option,
        is_admin=is_admin
    )


# =============================================================
# CANCEL BOOKING & AUTO WAITLIST PROMOTION
# =============================================================

@app.route(
    "/cancel-booking/<int:booking_id>",
    methods=["POST"]
)
def cancel_booking(booking_id):

    if "user" not in session:
        return redirect(
            url_for("login")
        )

    target_booking = bookings.get_booking(booking_id)

    if not target_booking:
        flash(
            f"Booking #{booking_id} was not found.",
            "error"
        )
        return redirect(
            url_for("my_bookings")
        )

    cancelled_turf = target_booking.turf_name
    cancelled_date = target_booking.date_str
    cancelled_start_hr = target_booking.start_hour
    cancelled_duration = target_booking.duration_hours
    cancelled_end_hr = target_booking.end_hour
    cancelled_customer = target_booking.customer_name

    # 1. Remove from active bookings Linked List
    bookings.delete_booking(booking_id)

    # 2. Remove from BST
    booking_tree.delete(booking_id)

    print(
        f"[CANCEL] Booking #{booking_id} for {cancelled_customer} cancelled."
    )

    # 3. Check FIFO waitlist queue for automatic promotion
    promoted = waitlist.extract_first_eligible(
        cancelled_turf,
        cancelled_date,
        cancelled_start_hr,
        cancelled_end_hr,
        bookings
    )

    if promoted:
        new_booking_id = (
            bookings.get_next_booking_id()
        )

        turf_choice = (
            promoted.turf_name.replace("Turf-", "")
            .strip()
            .upper()
        )

        price = calculate_turf_price(
            turf_choice,
            promoted.duration_hours
        )

        promoted_phone = (
            getattr(promoted, "phone_number", "")
            or "9876543210"
        )

        success = bookings.insert_booking(
            new_booking_id,
            promoted.customer_name,
            promoted_phone,
            promoted.turf_name,
            promoted.date_str,
            promoted.start_hour,
            promoted.duration_hours,
            price
        )

        if success:
            booking_tree.insert(new_booking_id)
            general_tree.insert_level_order(new_booking_id)
            undo_stack.push(new_booking_id)

            print(
                f"[PROMOTION] Waitlist customer {promoted.customer_name} "
                f"promoted to Booking #{new_booking_id} (Total: Rs. {price:.2f})."
            )

            flash(
                "Booking cancelled successfully. The next customer from the waitlist has been automatically promoted.",
                "success"
            )
        else:
            flash(
                f"Booking #{booking_id} cancelled successfully.",
                "success"
            )
    else:
        flash(
            f"Booking #{booking_id} cancelled successfully.",
            "success"
        )

    # Persist updated state to sample_data.json on disk
    save_bookings_to_disk()

    return redirect(
        url_for("my_bookings")
    )



# =============================================================
# WAITLIST
# =============================================================

@app.route("/waitlist")
def web_waitlist():

    if "user" not in session:

        return redirect(
            url_for("login")
        )

    waitlist_data = []

    current = waitlist.front

    position = 1

    while current:

        waitlist_data.append({

            "position":
                position,

            "customer_name":
                current.customer_name,

            "turf_name":
                current.turf_name,

            "date":
                current.date_str,

            "time":
                format_hour_to_12hr(
                    current.start_hour
                ),

            "duration":
                current.duration_hours

        })

        current = current.next

        position += 1


    return render_template(
        "waitlist.html",
        waitlist=waitlist_data
    )


# =============================================================
# LOGOUT
# =============================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("home")
    )


# =============================================================
# PHASE 3: CONCEPTUAL SORTING COMPLEXITY API
# =============================================================

@app.route("/api/sorting-comparison")
def api_sorting_comparison():
    """
    Phase 3: Returns conceptual efficiency comparison between
    O(n log n) (Merge Sort, Quick Sort) vs O(n^2) (Bubble, Insertion)
    for academic review and viva examination.
    """
    return get_sorting_complexity_comparison()


# =============================================================
# PHASE 4: GREEDY INTERVAL SCHEDULER & OPTIMIZER
# =============================================================

@app.route(
    "/optimizer",
    methods=["GET", "POST"]
)
def schedule_optimizer():
    """
    Phase 4: Greedy Interval Scheduling (Optimal Turf Slot Allocation).
    Uses the Greedy Choice Property (Earliest Finish Time First) to
    maximize the number of compatible non-overlapping match bookings.
    Protected Admin Route: Requires is_admin == True.
    """
    if "user" not in session:
        return redirect(url_for("login"))

    # Loophole Fix: Block regular users from accessing admin optimizer via URL
    if not session.get("is_admin", False):
        flash("Access Denied: Administrator privileges required.", "danger")
        return redirect(url_for("dashboard"))

    selected_turf = request.form.get("turf", request.args.get("turf", "Turf-A")).strip()
    selected_date = request.form.get("date", request.args.get("date", "2026-10-05")).strip()

    # Load candidate competing requests
    candidate_requests = get_optimizer_sample_requests(selected_turf, selected_date)

    # Execute Greedy Algorithm
    opt_result = greedy_interval_scheduling(
        candidate_requests,
        turf_name=selected_turf,
        date_str=selected_date
    )

    # Multi-turf distribution overview
    multi_turf_result = greedy_multi_turf_scheduler(
        candidate_requests,
        available_turfs=["Turf-A", "Turf-B", "Turf-C"],
        date_str=selected_date
    )

    action = request.form.get("action")
    if request.method == "POST" and action == "commit":
        committed_count = 0
        for item in opt_result.accepted_bookings:
            # Prevent double-booking
            if not bookings.check_overlap(item["turf_name"], item["date"], item["start_hour"], item["duration"]):
                b_id = bookings.get_next_booking_id()
                ok = bookings.insert_booking(
                    b_id,
                    item["customer_name"],
                    item["phone"],
                    item["turf_name"],
                    item["date"],
                    item["start_hour"],
                    item["duration"],
                    item["price"]
                )
                if ok:
                    booking_tree.insert(b_id)
                    general_tree.insert_level_order(b_id)
                    undo_stack.push(b_id)
                    committed_count += 1

        if committed_count > 0:
            save_bookings_to_disk()

        flash(
            f"Smart Schedule Optimizer: Successfully scheduled and committed {committed_count} conflict-free match bookings!",
            "success"
        )
        return redirect(url_for("my_bookings"))

    return render_template(
        "optimizer.html",
        result=opt_result.to_dict(),
        multi_turf=multi_turf_result,
        candidate_requests=candidate_requests,
        selected_turf=selected_turf,
        selected_date=selected_date
    )


# Alias for route reference
optimizer_view = schedule_optimizer


@app.route("/api/optimize-schedule")
def api_optimize_schedule():
    """
    Phase 4: API endpoint returning greedy optimization results as JSON.
    """
    turf = request.args.get("turf", "Turf-A")
    date_str = request.args.get("date", "2026-10-05")
    candidate_requests = get_optimizer_sample_requests(turf, date_str)
    result = greedy_interval_scheduling(candidate_requests, turf_name=turf, date_str=date_str)
    return result.to_dict()


# =============================================================
# RUN APPLICATION
# =============================================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )