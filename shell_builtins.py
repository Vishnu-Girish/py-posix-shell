import os
import sys


def handle_builtin(args: list[str]) -> bool:
    """
    Runs built-in commands directly in the parent shell process.
    Returns True if the command was a built-in (and handled),
    or False if it's an external program (like 'ls' or 'grep').
    """
    # If no command tokens were passed, treat as handled so nothing executes
    if not args:
        return True

    # The first token is always the command name (e.g., 'cd', 'info', 'exit')
    cmd = args[0]

    # 1. exit: quit the shell process cleanly
    if cmd == "exit":
        print("lol bye")
        sys.exit(0)

    # 2. pwd: print the current working directory
    if cmd == "pwd":
        print(os.getcwd())
        return True

    # 3. cd: change the parent shell's working directory
    # Must run in the parent process because a forked child's directory change dies with the child
    if cmd == "cd":
        # If the user types just 'cd' with no argument, default to their home directory
        target = args[1] if len(args) > 1 else os.path.expanduser("~")
        try:
            os.chdir(target)
        except FileNotFoundError:
            print(f"vgs: cd: {target}: No such file or directory")
        except NotADirectoryError:
            print(f"vgs: cd: {target}: Not a directory")
        except PermissionError:
            print(f"vgs: cd: {target}: Permission denied")
        return True

    # 4. export: view or set environment variables (e.g., export MY_VAR=123)
    if cmd == "export":
        if len(args) < 2:
            # No arguments provided: print all current environment variables
            for k, v in os.environ.items():
                print(f"{k}={v}")
        else:
            # Loop through each KEY=VALUE pair passed after 'export'
            for item in args[1:]:
                if "=" in item:
                    # Split only on the first '=' so values containing '=' stay intact
                    key, val = item.split("=", 1)
                    os.environ[key] = val
                else:
                    print(f"vgs: export: invalid format '{item}' (use KEY=VALUE)")
        return True

    # 5. info: custom command displaying a short description of shellchenko
    if cmd == "info":
        print("shellchenko (vgs) v0.1")
        print("Author:   Vishnu Girish")
        print(
            "This is a POSIX-compliant Unix shell that I built from scratch in Python, "
            "using low level syscalls. Its name, Shellchenko, is a spin off of the name "
            "Andriy Mykolayovych Shevchenko. Shevchenko is a Ukrainian former football "
            "manager and player. Shevchenko is considered one of the greatest strikers of "
            "all time, having played for prestigious clubs like Chelsea, Dynamo Kyiv and "
            "AC Milan. He is the all-time top scorer for the Ukraine national team with "
            "48 goals. He remains the only Ukrainian player to win the Ballon d'Or after "
            "Ukraine got its independence."
        )
        print("Builtins: cd, pwd, export, info, exit")
        return True

    # Not a built-in command; return False so executor.py can fork/exec it
    return False
