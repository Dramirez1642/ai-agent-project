import os
import argparse
import sys
import copy
import types
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.write_file import schema_write_file, write_file
from functions.run_python_file import schema_run_python_file, run_python_file

def call_function(function_call_part, functions_map, verbose=False):
    """This will take in function_call_part and utilize the names and args
       items of the function_call_part to call the given function with the 
       specified arguemnts."""
    args_dict = copy.deepcopy(function_call_part.args)
    args_dict["working_directory"] = "./calculator"
    if verbose:
        print('Calling function: {}({})'.format(function_call_part.name, args_dict))
    else:
        print(' - Calling function: {}'.format(function_call_part.name))

    fn = functions_map.get(function_call_part.name)
    if not fn:
        return types.Content(
    role="tool",
    parts=[
        types.Part.from_function_response(
            name=function_call_part.name,
            response={"error": f"Unknown function: {function_call_part.name}"},
        )
    ],
)
    else:
        result = fn(**args_dict)
        return types.Content(
    role="tool",
    parts=[
        types.Part.from_function_response(
            name=function_call_part.name,
            response={"result": result},
        )
    ],
)
    

def main():
    # Parsing of input arguemnts
    parser = argparse.ArgumentParser()
    parser.add_argument("prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    # Declaration of function map and schemas
    functions_map = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "write_file": write_file,
    "run_python_file": run_python_file
}
    available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file
        ]
    )
    # System prompt to let the ai know what it should follow
    system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

    print("Hello from ai-agent-project!")
    if not args.prompt:
        print("No prompt provided!")
        sys.exit(1)
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=args.prompt)])]

    i = 0
    while i < 20:
        i = i + 1
        try:
            response = client.models.generate_content(
                model='gemini-2.0-flash-001',
                contents=messages,
                config=types.GenerateContentConfig(tools=[available_functions],
                                                system_instruction=system_prompt)
                )
            for candidate in response.candidates:
                messages.append(candidate.content)
            if response.function_calls:
                for func in response.function_calls:
                    function_call_result = call_function(func, functions_map, args.verbose)
                    if not function_call_result.parts[0].function_response.response:
                        raise Exception("No response as a part of the function call.")
                    if function_call_result.parts[0].function_response.response and args.verbose:
                        print('-> {}'.format(function_call_result.parts[0].function_response.response))
                    message = types.Content(
                        role="user",
                        parts=[types.Part.from_function_response(
                            name=function_call_result.parts[0].function_response.name,
                            response=function_call_result.parts[0].function_response.response
                        )]
                    )
                    messages.append(message)
            elif response.text:
                print(response.text)
                break
            
            if args.verbose:
                print("User prompt: {}".format(args.prompt))
                print("Prompt tokens: {}".format(response.usage_metadata.prompt_token_count))
                print("Response tokens: {}".format(response.usage_metadata.candidates_token_count))

        except errors.ClientError as e:
            print(type(e))            # <class 'google.genai.errors.ClientError'>
            print(e)                  # Human-readable summary
            print(e.message)          # Detailed message from the API
            print(e.code)             # HTTP status code (e.g., 400, 401, 404)
            print(e.status)           # Status string (e.g., "INVALID_ARGUMENT")
            print(e.details)          # Extra structured details, if present


if __name__ == "__main__":
    main()


