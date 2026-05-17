# tools.py
import math
import datetime
from typing import Dict, Any, List, Tuple

def calculate_oa_resource_allocation(student_count: int) -> Dict[str, Any]:
    """
    Determines the exact allocation of Test Centres and Seminar Halls needed for an Online Assessment (OA).
    Accounts for overflow logic when student count exceeds primary test centre capacities.
    
    Args:
        student_count: Total number of students appearing for the test.
        
    Returns:
        A dictionary containing allocated test_centres, allocated_seminar_halls, and an error flag if capacity is exceeded.
    """
    MAX_TEST_CENTRES = 4
    MAX_SEMINAR_HALLS = 4
    SEAT_CAPACITY_PER_UNIT = 120
    
    total_seats_needed = int(student_count)
    max_possible_capacity = (MAX_TEST_CENTRES + MAX_SEMINAR_HALLS) * SEAT_CAPACITY_PER_UNIT # 960 seats max
    
    if total_seats_needed > max_possible_capacity:
        return {
            "success": False,
            "error": f"Requested capacity {total_seats_needed} exceeds maximum TnP capacity of {max_possible_capacity} seats.",
            "test_centres_needed": 0,
            "seminar_halls_needed": 0
        }
    
    # Calculate total rooms/units needed across the board
    total_units_needed = math.ceil(total_seats_needed / SEAT_CAPACITY_PER_UNIT)
    
    # Prioritize filling Test Centres first
    test_centres_allocated = min(total_units_needed, MAX_TEST_CENTRES)
    
    # Spill remaining needs into Seminar Halls (Overflow Logic)
    remaining_units = total_units_needed - test_centres_allocated
    seminar_halls_allocated = min(remaining_units, MAX_SEMINAR_HALLS)
    
    return {
        "success": True,
        "test_centres_allocated": test_centres_allocated,
        "seminar_halls_allocated": seminar_halls_allocated,
        "total_rooms_used": test_centres_allocated + seminar_halls_allocated,
        "notes": f"Allocated {test_centres_allocated} Test Centres and {seminar_halls_allocated} Seminar Halls."
    }


def calculate_interview_duration_blocks(student_count: int, panel_count: int, slot_duration_mins: int = 30) -> float:
    """
    Calculates the minimum sequential hour blocks required to interview a pool of shortlisted candidates.
    Assumes parallel interview tracks run simultaneously across available panels.
    
    Args:
        student_count: Number of candidates qualified for interviews.
        panel_count: Number of panels the company has brought. Max allowed per company is 4 if concurrent.
        slot_duration_mins: Time allocated per individual interview in minutes (Defaults to 30 mins).
        
    Returns:
        The total duration needed in hours (rounded to 2 decimal places).
    """
    candidates = int(student_count)
    panels = int(panel_count)
    
    if panels <= 0 or candidates <= 0:
        return 0.0
        
    # Total interview slots running concurrently across panels
    total_time_cycles = math.ceil(candidates / panels)
    total_minutes = total_time_cycles * int(slot_duration_mins)
    
    return round(total_minutes / 60, 2)


def validate_concurrency_limits(active_companies: int, total_panels_requested: int) -> bool:
    """
    Validates if a proposed schedule violates the structural operational boundaries of the VNIT TnP section.
    Checks maximum concurrent companies (Max 2) and total GD room availability (Max 8 panels total).
    
    Args:
        active_companies: Number of companies running drives at the exact same time.
        total_panels_requested: Cumulative number of interview/GD panels running across all active companies.
        
    Returns:
        True if the configuration is safe and within limits, False otherwise.
    """
    MAX_COMPANIES = 2
    MAX_GD_ROOMS = 8
    
    if int(active_companies) > MAX_COMPANIES:
        return False
    if int(total_panels_requested) > MAX_GD_ROOMS:
        return False
        
    return True


class CoordinatorAssigner:
    """Assign coordinators to a placement drive based on date/time slot and their free_slots availability."""

    def __init__(self, db_connection):
        self.con = db_connection

    def __call__(self, drive_date: str, slot_time: str = "Full Day") -> str:
        """
        Queries the coordinators table and assigns available coordinators for a given date and slot.
        Designates the first assignee as the POC.

        Args:
            drive_date: Date of the drive in YYYY-MM-DD format (e.g., '2026-05-18').
            slot_time: 'Morning', 'Afternoon', or 'Full Day' (default 'Full Day').

        Returns:
            A formatted string listing assigned coordinators, their available slots, and POC designation.
        """
        dt = datetime.datetime.strptime(drive_date, "%Y-%m-%d")
        day_abbr = dt.strftime("%a")

        rows = self.con.execute(
            "SELECT coordinator_id, name, free_slots FROM coordinators"
        ).fetchall()

        candidates: List[Tuple[str, str, str]] = []

        for cid, name, free_slots in rows:
            if slot_time == "Full Day":
                morn = f"{day_abbr}_Morning" in free_slots
                aftn = f"{day_abbr}_Afternoon" in free_slots
                if morn and aftn:
                    candidates.append((cid, name, "Full Day"))
                elif morn:
                    candidates.append((cid, name, "Morning only"))
                elif aftn:
                    candidates.append((cid, name, "Afternoon only"))
            else:
                target = f"{day_abbr}_{slot_time}"
                if target in free_slots:
                    candidates.append((cid, name, slot_time))

        if not candidates:
            return (
                f"No coordinators available on {day_abbr} ({drive_date}) "
                f"for the '{slot_time}' slot."
            )

        lines = [f"Coordinator Assignments for {drive_date} ({day_abbr}):"]
        for i, (cid, name, slot_desc) in enumerate(candidates):
            poc = " [POC]" if i == 0 else ""
            lines.append(f"  - {name} ({cid}) — {slot_desc}{poc}")

        return "\n".join(lines)