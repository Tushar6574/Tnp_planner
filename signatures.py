import dspy


class TnPPlacementTimelineSignature(dspy.Signature):
    """Generate a highly optimized, conflict-free hourly operational timeline for campus placement drives at VNIT Nagpur.

    You must evaluate capacity constraints (4 Seminar Halls, 4 Test Centres, 8 GD rooms) and use the
    provided Python tools to determine room allocations, handle OA overflows, compute precise interview blocks,
    and assign coordinators.

    You also have access to a Python execution tool with a live DuckDB connection (`con`) into the
    tnp_placement_2027 database. Use it to query venue inventories, check the academic calendar,
    inspect coordinator availability, or validate concurrency by running SQL via `con.execute()`.

    Formatting Guidelines:
    1. The 'hourly_schedule' must be a clean Markdown table with columns: Time, Activity, and Resource Allocated.
    2. Start the day strictly at 09:00 AM.
    3. Include a standard 30-minute buffer after the OA for shortlisting results before scheduling interviews.
    4. Use the assign_coordinators tool to allocate coordinators and designate one as POC.
    """
    company_name = dspy.InputField(desc="Name of the recruiting company hosting the drive.")
    eligible_students_count = dspy.InputField(desc="Total number of registered students appearing for the Online Assessment.")
    interview_panels_available = dspy.InputField(desc="Number of interview panels provided by the company.")
    drive_date = dspy.InputField(desc="Proposed date for the drive in YYYY-MM-DD format.")
    lab_infrastructure_context = dspy.InputField(desc="Retrieved data text containing TnP room inventory, rules, and limits.")

    allocation_rationale = dspy.OutputField(desc="Inner monologue/reasoning detailing which tools were invoked and how capacity constraints were calculated.")
    hourly_schedule = dspy.OutputField(desc="A sequential, non-overlapping Markdown timetable mapping PPT, OA, evaluation breaks, and interview groups.")
    coordinator_assignments = dspy.OutputField(desc="Coordinator allocation listing assigned coordinators with POC designation and their available slots.")


class PythonExecutionSignature(dspy.Signature):
    """Execute arbitrary Python code and capture its stdout output.

    The execution environment has `duckdb` imported and a live DuckDB connection
    available as `con`, pointing to the tnp_placement_2027 database. Use this to
    run SQL queries, inspect schema, check venue availability, or compute derived values.
    """
    code_string = dspy.InputField(desc="Valid Python code to execute. Use print() to output results.")
    output = dspy.OutputField(desc="Captured stdout from the executed code, or an error traceback if execution failed.")


class ResourceAllocationSignature(dspy.Signature):
    """Determine the number of Test Centres and Seminar Halls required for an Online Assessment based on student count.

    Uses the 4 Test Centre + 4 Seminar Hall model (120 seats each). Overflow from Test Centres spills into Seminar Halls.
    """
    student_count = dspy.InputField(desc="Total number of students appearing for the Online Assessment.")
    test_centres_needed = dspy.OutputField(desc="Number of Test Centres allocated (max 4).")
    seminar_halls_needed = dspy.OutputField(desc="Number of Seminar Halls allocated (max 4) when overflow is needed.")
    total_capacity = dspy.OutputField(desc="Total seating capacity provided by the allocated rooms.")


class InterviewDurationSignature(dspy.Signature):
    """Calculate the minimum sequential time blocks required to interview a pool of candidates across parallel panels.

    Assumes 30 min per interview slot and panels run concurrently.
    """
    candidate_count = dspy.InputField(desc="Number of shortlisted candidates to interview.")
    panel_count = dspy.InputField(desc="Number of interview panels running in parallel (max 4).")
    slot_duration_mins = dspy.InputField(desc="Minutes allocated per individual interview (default 30).")
    total_hours = dspy.OutputField(desc="Total duration in hours (rounded to 2 decimal places).")
    cycles_needed = dspy.OutputField(desc="Number of sequential interview cycles required.")


class ConcurrencyValidationSignature(dspy.Signature):
    """Validate whether a proposed multi-company schedule respects VNIT TnP operational boundaries.

    Max 2 companies concurrently, max 8 GD rooms / interview panels total.
    """
    active_companies = dspy.InputField(desc="Number of companies running drives simultaneously.")
    total_panels_requested = dspy.InputField(desc="Cumulative number of interview/GD panels across all active companies.")
    is_feasible = dspy.OutputField(desc="True if the configuration is within limits, False otherwise.")
    constraint_violations = dspy.OutputField(desc="List of any constraints that would be violated.")


class CalendarValidationSignature(dspy.Signature):
    """Check whether a proposed drive date is valid against the VNIT academic calendar.

    Flags holidays, weekends, and non-operational days.
    """
    proposed_date = dspy.InputField(desc="The date being considered for the placement drive.")
    academic_calendar_context = dspy.InputField(desc="Academic calendar data with holidays, weekends, and operational flags.")
    is_valid = dspy.OutputField(desc="True if the date is available for scheduling.")
    conflict_reason = dspy.OutputField(desc="Description of any calendar conflict if the date is invalid.")


class VenueAvailabilitySignature(dspy.Signature):
    """Check whether a specific venue is free for a given purpose on a given date.

    Queries the schedule_venues table to detect double-booking.
    """
    venue_id = dspy.InputField(desc="Identifier of the venue to check (e.g. TC-01, SH-02, GD-01).")
    drive_date = dspy.InputField(desc="Target date for the booking.")
    slot_time = dspy.InputField(desc="Time slot: 'Morning', 'Afternoon', or 'Full Day'.")
    is_available = dspy.OutputField(desc="True if the venue has no conflicting allocation.")
    current_purpose = dspy.OutputField(desc="What the venue is currently allocated for, if booked.")


class CoordinatorAssignmentSignature(dspy.Signature):
    """Assign a coordinator to a placement drive based on availability and workload.

    Checks the coordinator's free_slots array and ensures no double-booking.
    """
    coordinator_id = dspy.InputField(desc="Coordinator identifier (e.g. C001, C002).")
    drive_date = dspy.InputField(desc="Date of the drive requiring coordination.")
    slot_time = dspy.InputField(desc="Time slot: 'Morning', 'Afternoon', or 'Full Day'.")
    is_available = dspy.OutputField(desc="True if the coordinator is free for this slot.")
    coordinator_name = dspy.OutputField(desc="Display name of the coordinator.")
    matched_slot = dspy.OutputField(desc="The specific free slot that matches the request.")


class DriveFeasibilitySignature(dspy.Signature):
    """Aggregate feasibility check for scheduling a new company drive.

    Combines calendar validation, venue availability, coordinator availability,
    and concurrency limits into a single go/no-go decision.
    """
    company_name = dspy.InputField(desc="Name of the company requesting the drive.")
    proposed_date = dspy.InputField(desc="Target date for the drive.")
    required_venues = dspy.InputField(desc="List of venue types needed (e.g. ['Test Centre', 'Seminar Hall']).")
    required_panels = dspy.InputField(desc="Number of interview panels required.")
    is_feasible = dspy.OutputField(desc="Overall go/no-go decision.")
    feasibility_report = dspy.OutputField(desc="Detailed breakdown of each check: calendar, venues, coordinators, concurrency.")
    recommended_slot = dspy.OutputField(desc="Best slot ('Morning', 'Afternoon', 'Full Day') if feasible.")
