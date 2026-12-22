import os
import sys


def execute_single(args: list[str], background: bool = False):
    """
    Runs a single external command using POSIX fork() -> execvp() -> waitpid().
    """
    # Clone the current shell process into a parent (shell) and a child
    pid = os.fork()

    if pid == 0:
        # ---- CHILD PROCESS ----
        # Replace this cloned Python process with the requested program (e.g., 'ls')
        try:
            os.execvp(args[0], args)
        except FileNotFoundError:
            print(f"vgs: command not found: {args[0]}", file=sys.stderr)
            # Use os._exit() in the child so it doesn't flush parent buffers or run parent cleanup
            os._exit(127)
        except PermissionError:
            print(f"vgs: permission denied: {args[0]}", file=sys.stderr)
            os._exit(126)
    else:
        # ---- PARENT PROCESS (your shell) ----
        if background:
            # Don't wait! Print the background job PID and give the prompt back immediately
            print(f"[bg] started pid {pid}")
        else:
            # Wait until the child finishes before showing the next prompt
            try:
                os.waitpid(pid, 0)
            except KeyboardInterrupt:
                # If the user presses Ctrl+C while the child is running, keep the shell alive
                print()
