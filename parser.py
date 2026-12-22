import shlex  # Built-in module that splits command strings just like a real Unix shell (handles quotes cleanly)


def parse_command(raw_line: str) -> dict:
    """
    Takes a raw user command string (e.g., 'ls -l | grep .py > out.txt &')
    and breaks it into structured pieces the executor can understand.
    """
    # Strip leading/trailing spaces and newlines
    line = raw_line.strip()

    # If the user just pressed Enter on an empty line, return None
    if not line:
        return None

    # Check if the command should run in the background (ends with '&')
    background = False
    if line.endswith("&"):
        background = True
        # Remove the trailing '&' and any spaces before it
        line = line[:-1].strip()

    # Split the line on '|' to separate pipeline stages (e.g., ['ls -l', 'grep .py > out.txt'])
    raw_stages = line.split("|")
    pipeline = []

    for stage in raw_stages:
        # shlex.split handles quoted strings like: echo "hello world" -> ['echo', 'hello world']
        tokens = shlex.split(stage)

        cmd_args = []        # The actual command and its flags/arguments
        input_file = None    # File path if '<' is used
        output_file = None   # File path if '>' or '>>' is used
        append_mode = False  # True for '>>', False for '>'

        i = 0
        while i < len(tokens):
            token = tokens[i]

            if token == ">" and i + 1 < len(tokens):
                # Output redirection (overwrite mode)
                output_file = tokens[i + 1]
                append_mode = False
                i += 2  # Skip both '>' and the filename
            elif token == ">>" and i + 1 < len(tokens):
                # Output redirection (append mode)
                output_file = tokens[i + 1]
                append_mode = True
                i += 2
            elif token == "<" and i + 1 < len(tokens):
                # Input redirection
                input_file = tokens[i + 1]
                i += 2
            else:
                # Normal command name or argument
                cmd_args.append(token)
                i += 1

        # Only add non-empty stages to the pipeline list
        if cmd_args:
            pipeline.append({
                "args": cmd_args,
                "input_file": input_file,
                "output_file": output_file,
                "append": append_mode,
            })

    return {
        "pipeline": pipeline,
        "background": background,
    }
