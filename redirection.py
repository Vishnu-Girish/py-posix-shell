import os
import sys


def apply_redirection(stage: dict):
    """
    Rewires stdin (fd 0) and stdout (fd 1) inside a child process
    before execvp() runs, handling '<', '>', and '>>'.
    """
    # Handle input redirection: command < input.txt
    if stage["input_file"]:
        try:
            # Open the file in read-only mode to get a raw OS file descriptor
            in_fd = os.open(stage["input_file"], os.O_RDONLY)
            # Replace stdin (0) with our file descriptor
            os.dup2(in_fd, 0)
            # Close the extra descriptor since fd 0 now points to the file
            os.close(in_fd)
        except OSError as e:
            print(f"vgs: {stage['input_file']}: {e.strerror}", file=sys.stderr)
            os._exit(1)

    # Handle output redirection: command > out.txt or command >> out.txt
    if stage["output_file"]:
        try:
            # O_WRONLY = write-only, O_CREAT = create if missing
            # O_APPEND = add to end (>>), O_TRUNC = wipe file first (>)
            flags = os.O_WRONLY | os.O_CREAT | (os.O_APPEND if stage["append"] else os.O_TRUNC)
            # 0o644 = standard Unix file permissions (rw-r--r--)
            out_fd = os.open(stage["output_file"], flags, 0o644)
            # Replace stdout (1) with our file descriptor
            os.dup2(out_fd, 1)
            # Close the extra descriptor since fd 1 now points to the file
            os.close(out_fd)
        except OSError as e:
            print(f"vgs: {stage['output_file']}: {e.strerror}", file=sys.stderr)
            os._exit(1)


def execute_pipeline(pipeline: list[dict], background: bool = False):
    """
    Executes 1 or more commands chained with '|' using os.pipe(), os.fork(),
    os.dup2(), and os.execvp().
    """
    num_cmds = len(pipeline)
    prev_read_fd = None  # Stores the read end of the previous stage's pipe
    pids = []            # Keeps track of all spawned child PIDs

    for i, stage in enumerate(pipeline):
        is_last = (i == num_cmds - 1)

        # Create a new pipe only if there is a next command to feed into
        if not is_last:
            read_fd, write_fd = os.pipe()
        else:
            read_fd, write_fd = None, None

        pid = os.fork()

        if pid == 0:
            # ---- CHILD PROCESS ----
            # If this isn't the first command, plug its stdin (0) into the previous pipe's read end
            if prev_read_fd is not None:
                os.dup2(prev_read_fd, 0)
                os.close(prev_read_fd)

            # If this isn't the last command, plug its stdout (1) into the current pipe's write end
            if not is_last:
                os.dup2(write_fd, 1)
                os.close(write_fd)
                os.close(read_fd)  # Child doesn't need the read end of its own outgoing pipe

            # Apply any file redirection (<, >, >>) on top of pipe wiring
            apply_redirection(stage)

            # Replace this child process with the target program
            args = stage["args"]
            try:
                os.execvp(args[0], args)
            except FileNotFoundError:
                print(f"vgs: command not found: {args[0]}", file=sys.stderr)
                os._exit(127)
            except PermissionError:
                print(f"vgs: permission denied: {args[0]}", file=sys.stderr)
                os._exit(126)

        else:
            # ---- PARENT PROCESS (your shell) ----
            pids.append(pid)

            # Close the parent's copy of the previous read end (no longer needed)
            if prev_read_fd is not None:
                os.close(prev_read_fd)

            # Close the parent's copy of the write end so the next command can detect EOF
            if not is_last:
                os.close(write_fd)
                # Save the read end to hand off to the next command in the next loop iteration
                prev_read_fd = read_fd

    if background:
        print(f"[bg] started pipeline pid {pids[-1]}")
    else:
        # Wait for every child process in the pipeline to finish
        for pid in pids:
            try:
                os.waitpid(pid, 0)
            except KeyboardInterrupt:
                print()
