import os
import duckdb

class TnPDatabaseManager:
    def __init__(self, db_path: str = "tnp_placement_2027.db"):
        """Initializes a connection to the persistent DuckDB file."""
        self.db_path = db_path
        # Connect will create the file if it doesn't exist
        self.con = duckdb.connect(database=self.db_path)
        print(f"Connected to DuckDB database at: {os.path.abspath(self.db_path)}")

    def build_schema(self):
        """Creates the relational schema with constraints and nested array types."""
        print("Building database schemas...")
        
        # We wrap the DDL executions in a single transaction
        self.con.execute("BEGIN TRANSACTION;")
        try:
            # 1. Infrastructure Table
            self.con.execute("""
                CREATE TABLE IF NOT EXISTS venues (
                    venue_id VARCHAR PRIMARY KEY,
                    venue_type VARCHAR CHECK (venue_type IN ('Seminar Hall', 'Test Centre', 'GD Room')),
                    capacity INTEGER NOT NULL
                );
            """)

            # 2. Academic Calendar Table
            self.con.execute("""
                CREATE TABLE IF NOT EXISTS academic_calendar (
                    calendar_date DATE PRIMARY KEY,
                    event_description VARCHAR,
                    is_operational_day BOOLEAN DEFAULT TRUE,
                    is_weekend BOOLEAN DEFAULT FALSE
                );
            """)

            # 3. Coordinators Table (Using VARCHAR[] for native array tracking)
            self.con.execute("""
                CREATE TABLE IF NOT EXISTS coordinators (
                    coordinator_id VARCHAR PRIMARY KEY,
                    name VARCHAR NOT NULL,
                    free_slots VARCHAR[] NOT NULL 
                );
            """)

            # 4. Company Drives Table
            self.con.execute("""
                CREATE TABLE IF NOT EXISTS company_drives (
                    company_name VARCHAR PRIMARY KEY,
                    eligible_branches VARCHAR[] NOT NULL,
                    registered_students INTEGER NOT NULL,
                    process_type VARCHAR CHECK (process_type IN ('Full', 'Only GD', 'Only Interview')),
                    allows_weekend_drive BOOLEAN DEFAULT FALSE
                );
            """)

            # 5. Master Schedule Mapping
            self.con.execute("""
                CREATE TABLE IF NOT EXISTS placement_schedule (
                    schedule_id INTEGER PRIMARY KEY,
                    company_name VARCHAR,
                    drive_date DATE,
                    slot_time VARCHAR CHECK (slot_time IN ('Morning', 'Afternoon', 'Full Day'))
                );
            """)
            self.con.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_drive ON placement_schedule(company_name, drive_date);")

            # 6. Venue Allocation Table
            self.con.execute("""
                CREATE TABLE IF NOT EXISTS schedule_venues (
                    schedule_id INTEGER,
                    venue_id VARCHAR,
                    allocated_purpose VARCHAR CHECK (allocated_purpose IN ('PPT', 'OA', 'GD', 'Interview')),
                    PRIMARY KEY (schedule_id, venue_id)
                );
            """)

            # 7. Coordinator Allocation Table
            self.con.execute("""
                CREATE TABLE IF NOT EXISTS schedule_coordinators (
                    schedule_id INTEGER,
                    coordinator_id VARCHAR,
                    is_poc BOOLEAN DEFAULT FALSE,
                    PRIMARY KEY (schedule_id, coordinator_id)
                );
            """)

            self.con.execute("COMMIT;")
            print("Schema construction successfully completed.")
        except Exception as e:
            self.con.execute("ROLLBACK;")
            print(f"Error building schema, rolling back changes: {str(e)}")
            raise e

    def seed_data(self):
        """Populates baseline structural parameters into the database."""
        print("Seeding baseline operational data...")
        
        # Seed Infrastructure safely using UPSERT semantics (ON CONFLICT DO NOTHING)
        venues_data = [
            ('SH-01', 'Seminar Hall', 150), ('SH-02', 'Seminar Hall', 150),
            ('TC-01', 'Test Centre', 120),  ('TC-02', 'Test Centre', 120),
            ('GD-01', 'GD Room', 15),       ('GD-02', 'GD Room', 15)
        ]
        for v_id, v_type, cap in venues_data:
            self.con.execute("""
                INSERT INTO venues (venue_id, venue_type, capacity) 
                VALUES (?, ?, ?) ON CONFLICT DO NOTHING
            """, [v_id, v_type, cap])

        # Seed specific blackout/weekend configurations for 2026
        calendar_data = [
            ('2026-08-15', 'Independence Day', False, False),
            ('2026-10-02', 'Gandhi Jayanti', False, False),
            ('2026-05-23', 'Regular Weekend Track', True, True)
        ]
        for c_date, desc, op, wknd in calendar_data:
            self.con.execute("""
                INSERT INTO academic_calendar (calendar_date, event_description, is_operational_day, is_weekend) 
                VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING
            """, [c_date, desc, op, wknd])

        # Seed sample coordinators with custom availability schedules
        self.con.execute("""
            INSERT INTO coordinators (coordinator_id, name, free_slots) VALUES 
            ('C001', 'Arjun Sharma', ['Mon_Morning', 'Tue_Afternoon', 'Sat_Morning']),
            ('C002', 'Neha Patil', ['Mon_Morning', 'Wed_Morning', 'Sat_Morning'])
            ON CONFLICT DO NOTHING;
        """)
        print("Data seeding successfully completed.")

    def verify_tables(self):
        """Runs a validation check to confirm everything is live."""
        print("\n--- Current Tables Status ---")
        tables = self.con.execute("SHOW TABLES;").fetchall()
        for row in tables:
            count = self.con.execute(f"SELECT COUNT(*) FROM {row[0]};").fetchone()[0]
            print(f"Table: {row[0]:<22} | Row Count: {count}")
            
    def close(self):
        """Safely closes the connection stream."""
        self.con.close()
        print("Database connection successfully closed.")

# Execution entry point
if __name__ == "__main__":
    # Instantiate the manager
    manager = TnPDatabaseManager()
    
    # Run setup operations
    manager.build_schema()
    manager.seed_data()
    manager.verify_tables()
    
    # Clean closure
    manager.close()