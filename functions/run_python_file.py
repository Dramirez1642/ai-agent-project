import os
import subprocess
import sys
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    path = os.path.realpath(os.path.join(working_directory, file_path))
    if not is_within_working_dir(working_directory, path):
        return 'Error: Cannot execute "{}" as it is outside the permitted working directory'.format(file_path)
    if not os.path.exists(path):
        return 'Error: File "{}" not found.'.format(file_path)
    if not path.endswith(".py"):
        return 'Error: "{}" is not a Python file.'.format(file_path)
    cmd = [sys.executable, file_path] + (args or [])
    try:
        completed_process = subprocess.run(cmd, capture_output=True, cwd=working_directory, text=True, timeout=30)
        output = []
        output.append('STDOUT: {}'.format(completed_process.stdout))
        output.append('STDERR: {}'.format(completed_process.stderr))
        if completed_process.returncode != 0:
            output.append('Process exited with code {}'.format(completed_process.returncode))
        if not completed_process.stderr and not completed_process.stdout:
            return 'No output produced.'
        return "\n".join(output)
    except Exception as e:
        return 'Error: executing python file: {}'.format(e)
    pass


def is_within_working_dir(working_directory, path):
    # Get absolute paths for both
    base_dir = os.path.realpath(working_directory)
    abs_path = os.path.realpath(path)

    # Compare the common prefix
    return os.path.commonpath([abs_path, base_dir]) == base_dir

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a given python file using the provided arguments list.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file in which run."
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING
                    ),
                description="The arguments for the specified python file. If not provided, set to an empty list."
            )
        },
    ),
)