import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    try:
        file_path = os.path.abspath(os.path.join(working_directory, directory))
        header = (
            "Result for current directory:"
            if directory == "."
            else f"Result for '{directory}' directory:"
        )
        files = [header]
        if not is_within_working_dir(working_directory, file_path):
            files.append('    Error: Cannot list "{}" as it is outside the permitted working directory'.format(directory))
            return "\n".join(files)
        if not os.path.isdir(file_path):
            files.append('    Error: "{}" is not a directory'.format(directory))
            return "\n".join(files)
        for file in sorted(os.listdir(file_path)):
            path = os.path.join(file_path, file)
            size = os.path.getsize(path)
            is_dir = os.path.isdir(path)
            files.append(' - {}: file_size={} bytes, is_dir={}'.format(str(file), size, is_dir))
        return "\n".join(files)
    except Exception as e:
        return 'Error: ' + str(e)


def is_within_working_dir(working_directory, path):
    # Get absolute paths for both
    base_dir = os.path.abspath(working_directory)
    abs_path = os.path.abspath(path)

    # Compare the common prefix
    return os.path.commonpath([abs_path, base_dir]) == base_dir

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)