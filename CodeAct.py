import sys
import io
import traceback
import duckdb

class CodeActPythonTool:
    def __init__(self, db_connection: duckdb.DuckDBPyConnection):
        """
        Initializes the execution environment with a persistent state engine.
        We pass the active DuckDB connection so the agent can run queries.
        """
        self.db_con = db_connection
        
        # This dictionary acts as the global/local namespace inside the execution environment.
        # We inject 'con' so the agent can always reference it as a variable.
        self.execution_namespace = {
            "con": self.db_con,
            "duckdb": duckdb
        }

    def execute(self, code_string: str) -> str:
        """
        Executes a block of Python code written by the agent and captures stdout/stderr.
        """
        # Clean up code string formatting if the LLM wraps it in markdown blocks
        if code_string.startswith("```python"):
            code_string = code_string.split("```python")[1].split("```")[0]
        elif code_string.startswith("```"):
            code_string = code_string.split("```")[1].split("```")[0]

        # Redirect standard output streams to capture prints and logs
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        original_stdout = sys.stdout
        original_stderr = sys.stderr

        sys.stdout = stdout_capture
        sys.stderr = stderr_capture

        try:
            # Execute the code block within our structured namespace
            # exec() runs multi-line statements natively
            exec(code_string, self.execution_namespace)
            
            # Restore streams
            sys.stdout = original_stdout
            sys.stderr = original_stderr
            
            # Return captured outputs
            output = stdout_capture.getvalue()
            return output if output.strip() else "Code executed successfully with no printed output."

        except Exception as e:
            # Restore streams in case of failure
            sys.stdout = original_stdout
            sys.stderr = original_stderr
            
            # Capture the exact traceback so the LLM agent can self-correct its bugs
            error_msg = traceback.format_exc()
            return f"Execution Error:\n{error_msg}"