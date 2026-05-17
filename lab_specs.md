# VNIT Nagpur Training & Placement (TnP) Infrastructure Specifications

## 1. Facility Inventory & Capacities

### Seminar Halls (4 Units)
* **Capacity:** 120 seats per hall (Total: 480 seats)
* **Primary Function:** Pre-Placement Talks (PPTs), presentations, and company-student or institute-student interactions.
* **Secondary Function:** Outlined in the operational overflow rules below.

### Test Centres (4 Units)
* **Capacity:** 120 systems/seats per centre (Total: 480 systems)
* **Primary Function:** Dedicated hosting for Online Assessments (OAs) and technical coding tests.

### GD Rooms (8 Units)
* **Capacity:** Designed for standard panel sizes.
* **Primary Function:** Group Discussions (GD) and multi-panel Technical/HR interview rounds.

---

## 2. Operational & Allocation Rules (Agent Constraints)

### Rule A: Online Assessment (OA) Overflow Logic
* If the total number of students attempting an OA simultaneously is less than or equal to 480, allocate them strictly across the **4 Test Centres**.
* **Overflow Exception:** In the event that all 4 Test Centres are completely full (or occupied by another drive), the **4 Seminar Halls** can be dynamically repurposed to host Online Assessments. 

### Rule B: Concurrency Limit
* The TnP cell infrastructure can support a maximum of **2 distinct companies** running their recruitment processes (PPTs, OAs, or Interviews) simultaneously. The planner agent must never allocate overlapping resources to a third company at any given hour.

### Rule C: Interview & GD Constraints
* The 8 GD rooms must be divided intelligently among active companies. If 2 companies are operating concurrently, the maximum available panels/rooms per company cannot exceed an even split (typically up to 4 rooms per company) unless one company completes its rounds early.