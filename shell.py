import os
from parser import parse_command
from shell_builtins import handle_builtin
from executor import execute_single
from redirection import execute_pipeline

# ANSI escape codes for terminal colors
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RESET = "\033[0m"


def print_banner():
    """Prints your custom startup message when the shell launches."""
    print(f"{CYAN}========================================{RESET}")
    print(f"{GREEN}   shellchenko v0.1 | Built by Vishnu Girish{RESET}")
    print(f'{YELLOW}   "You miss 100% of the commits you don\'t push." - Andriy Shellchenko{RESET}')
    print(f"{CYAN}   Type 'exit' to quit.{RESET}")
    print(f"{CYAN}========================================{RESET}\n")


def get_prompt() -> str:
    """Builds a colored prompt showing the current folder name."""
    current_dir = os.path.basename(os.getcwd()) or "/"
    return f"{GREEN}vgs{RESET}:{YELLOW}{current_dir}{RESET}$ "


def main():
    print_banner()

    while True:
        try:
            raw_input = input(get_prompt())
        except EOFError:
            print("\nlol bye")
            break
        except KeyboardInterrupt:
            print()
            continue

        parsed = parse_command(raw_input)
        if parsed is None:
            continue

        pipeline = parsed["pipeline"]
        background = parsed["background"]

        # Single command with NO redirection can be a built-in or use execute_single
        if len(pipeline) == 1 and not pipeline[0]["input_file"] and not pipeline[0]["output_file"]:
            cmd_args = pipeline[0]["args"]
            if not handle_builtin(cmd_args):
                execute_single(cmd_args, background=background)
        else:
            # Handles single commands with <, >, >> AND multi-stage pipelines (|)
            execute_pipeline(pipeline, background=background)


if __name__ == "__main__":
    main()
