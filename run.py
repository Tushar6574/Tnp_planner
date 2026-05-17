import os
import duckdb
import dspy
from dotenv import load_dotenv
from planner import DriveTimelinePlanner

load_dotenv()

def main():
    if os.environ.get("DEEPSEEK_API_KEY"):
        print("[INFO] Initializing DeepSeek Chat LM client...")
        lm = dspy.LM('deepseek/deepseek-chat', api_key=os.environ.get("DEEPSEEK_API_KEY"))
    elif os.environ.get("GEMINI_API_KEY"):
        print("[INFO] Initializing Google Gemini 2.0 Flash LM client...")
        lm = dspy.LM('gemini/gemini-2.0-flash', api_key=os.environ.get("GEMINI_API_KEY"))
    elif os.environ.get("OPENAI_API_KEY"):
        print("[INFO] Initializing OpenAI GPT-4o-mini LM client...")
        lm = dspy.LM('openai/gpt-4o-mini', api_key=os.environ.get("OPENAI_API_KEY"))
    else:
        raise ValueError("CRITICAL ERROR: No API key found. Set DEEPSEEK_API_KEY, GEMINI_API_KEY, or OPENAI_API_KEY in .env")

    dspy.configure(lm=lm)

    specs_path = os.path.join("data", "lab_specs.md")
    if not os.path.exists(specs_path):
        raise FileNotFoundError(f"Could not locate the specs data file at: {specs_path}")

    with open(specs_path, "r", encoding="utf-8") as f:
        vnit_tnp_context = f.read()

    db_con = duckdb.connect(database="tnp_placement_2027.db")
    planner = DriveTimelinePlanner(db_connection=db_con)

    # 5. Set up a challenging scenario:
    # 540 students exceeds the primary 4 Test Centres (480 seats total).
    # This forces the agent to use its tools to allocate 4 Test Centres AND 1 Seminar Hall!
    print("\n[INFO] Orchestrating drive schedule for 'Titan Analytics'...")
    
    drive_output = planner(
        company_name="Titan Analytics",
        eligible_students_count="540",
        interview_panels_available="4",
        drive_date="2026-05-18",
        lab_infrastructure_context=vnit_tnp_context
    )

    # 6. Display the beautiful structured output
    print("\n" + "="*40)
    print("        AGENT ALLOCATION RATIONALE")
    print("="*40)
    print(drive_output.allocation_rationale)

    print("\n" + "="*40)
    print("        GENERATED HOURLY SCHEDULE")
    print("="*40)
    print(drive_output.hourly_schedule)

    print("\n" + "="*40)
    print("        COORDINATOR ASSIGNMENTS")
    print("="*40)
    print(drive_output.coordinator_assignments)

if __name__ == "__main__":
    main()