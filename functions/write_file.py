import os
from google.genai import types

def write_file(working_directory, file_path, content):
    try:
        path = os.path.abspath(os.path.join(working_directory, file_path))
        print(path)
        if not is_within_working_dir(working_directory, path):
            return 'Error: Cannot write to "{}" as it is outside the permitted working directory'.format(file_path)
        if not os.path.exists(os.path.dirname(path)):
            os.makedirs(os.path.dirname(path))
        with open(path, "w") as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        return 'Successfully wrote to "{}" ({} characters written)'.format(file_path, len(content))
    except Exception as e:
        return "Error: " + str(e)
    pass


def is_within_working_dir(working_directory, path):
    # Get absolute paths for both
    base_dir = os.path.abspath(working_directory)
    abs_path = os.path.abspath(path)

    # Compare the common prefix
    return os.path.commonpath([abs_path, base_dir]) == base_dir

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Overwrites/create a specified test file by name with the provided content.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file in which to write to.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to write into the text file as a string."
            )
        },
    ),
)