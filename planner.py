import dspy
import duckdb
from signatures import TnPPlacementTimelineSignature
from CodeAct import CodeActPythonTool
from tools import (
    calculate_oa_resource_allocation,
    calculate_interview_duration_blocks,
    validate_concurrency_limits,
    CoordinatorAssigner
)


class DriveTimelinePlanner(dspy.Module):
    def __init__(self, db_connection: duckdb.DuckDBPyConnection = None, db_path: str = "tnp_placement_2027.db"):
        super().__init__()
        if db_connection is None:
            db_connection = duckdb.connect(database=db_path)
        code_act = CodeActPythonTool(db_connection)
        coordinator_assigner = CoordinatorAssigner(db_connection)
        self.agent = dspy.ReAct(
            TnPPlacementTimelineSignature,
            tools=[
                calculate_oa_resource_allocation,
                calculate_interview_duration_blocks,
                validate_concurrency_limits,
                code_act.execute,
                coordinator_assigner,
            ],
            max_iters=8
        )

    def forward(self, company_name, eligible_students_count, interview_panels_available, drive_date, lab_infrastructure_context):
        return self.agent(
            company_name=company_name,
            eligible_students_count=eligible_students_count,
            interview_panels_available=interview_panels_available,
            drive_date=drive_date,
            lab_infrastructure_context=lab_infrastructure_context
        )
