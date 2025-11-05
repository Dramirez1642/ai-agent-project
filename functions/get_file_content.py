import os
import functions.config
from google.genai import types

def get_file_content(working_directory, file_path):
    try:
        path = os.path.abspath(os.path.join(working_directory, file_path))
        if not is_within_working_dir(working_directory, path):
            return 'Error: Cannot read "{}" as it is outside the permitted working directory'.format(file_path)
        if not os.path.isfile(path):
            return 'Error: File not found or is not a regular file: "{}"'.format(file_path)
        with open(path, "r") as f:
            content = f.read(functions.config.CHAR_LIMIT)
            next_char = f.read(1)
            if next_char:
                return content + '... File "{}" truncated at {} characters'.format(file_path, functions.config.CHAR_LIMIT)
            return content
    except Exception as e:
        return "Error: " + str(e)

    pass


def is_within_working_dir(working_directory, path):
    # Get absolute paths for both
    base_dir = os.path.abspath(working_directory)
    abs_path = os.path.abspath(path)

    # Compare the common prefix
    return os.path.commonpath([abs_path, base_dir]) == base_dir

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Returns the character content of a file up to 10000 characters.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file in which to get the content of.",
            ),
        },
    ),
)