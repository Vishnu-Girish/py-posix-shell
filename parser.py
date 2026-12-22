import shlex  # Built-in module that splits command strings just like a real Unix shell (handles quotes cleanly)


def parse_command(raw_line: str) -> dict:
    """
    Takes a raw user command string (e.g., 'ls -l | grep .py > out.txt &')
    and breaks it into structured pieces the executor can understand.
    """
    # Strip leading/trailing spaces and newlines from the user's input
    line = raw_line.strip()

    # If the user just pressed Enter on an empty line, return None so the shell ignores it
    if not line:
        return None

    # Check if the command should run in the background (ends with '&')
    background = False
    if line.endswith("&"):
        background = True
        # Remove the trailing '&' and any extra spaces before it
        line = line[:-1].strip()

    # Split the line on '|' to separate pipeline stages (e.g., ['ls -l', 'grep .py > out.txt'])
    raw_stages = line.split("|")
    pipeline = []

    for stage in raw_stages:
        # Wrap shlex.split in try/except so unclosed quotes (e.g., echo "hello)
        # print a clean error instead of crashing the shell with a ValueError traceback
        try:
            # shlex.split handles quoted strings like: echo "hello world" -> ['echo', 'hello world']
            tokens = shlex.split(stage)
        except ValueError as e:
            print(f"vgs: parse error: {e}")
            return None

        cmd_args = []        # Stores the actual command name and its flags/arguments
        input_file = None    # Stores the file path if '<' redirection is used
        output_file = None   # Stores the file path if '>' or '>>' redirection is used
        append_mode = False  # True for '>>' (append), False for '>' (overwrite)

        i = 0
        # Loop through all tokens in this pipeline stage using an index so we can skip filenames
        while i < len(tokens):
            token = tokens[i]

            if token == ">" and i + 1 < len(tokens):
                # Output redirection (overwrite mode): next token is the target filename
                output_file = tokens[i + 1]
                append_mode = False
                i += 2  # Skip both the '>' operator and the filename
            elif token == ">>" and i + 1 < len(tokens):
                # Output redirection (append mode): next token is the target filename
                output_file = tokens[i + 1]
                append_mode = True
                i += 2  # Skip both the '>>' operator and the filename
            elif token == "<" and i + 1 < len(tokens):
                # Input redirection: next token is the source filename
                input_file = tokens[i + 1]
                i += 2  # Skip both the '<' operator and the filename
            else:
                # Normal command name, flag, or argument
                cmd_args.append(token)
                i += 1

        # Only add stages that actually have a command (ignores trailing/empty pipes like 'ls |')
        if cmd_args:
            pipeline.append({
                "args": cmd_args,
                "input_file": input_file,
                "output_file": output_file,
                "append": append_mode,
            })

    # If the user only typed symbols like '|' with no valid commands, return None
    if not pipeline:
        return None

    return {
        "pipeline": pipeline,
        "background": background,
    }
