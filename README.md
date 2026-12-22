# Shellchenko (`vgs`) — POSIX Shell in Python

> *"You miss 100% of the commits you don't push."* — Andriy Shellchenko

A minimal, zero-dependency POSIX-compliant Unix shell built from scratch in Python using low-level OS syscalls (`fork`, `execvp`, `waitpid`, `pipe`, `dup2`, `open`, `close`). Built as **`[REPO-01]`** (Operating Systems & Concurrency Track) to strip away terminal abstractions and understand process lifecycles from first principles.

Named **Shellchenko** as a nod to Andriy Mykolayovych Shevchenko — Ukrainian football legend, Ballon d'Or winner, and all-time top scorer for Ukraine.

---

## Architecture

```text
                        +--------------------+
                        |   User Input       |
                        | e.g. ls | grep .py |
                        +---------+----------+
                                  |
                                  v
                        +--------------------+
                        |     parser.py      |
                        |  shlex tokenizer,  |
                        |  |, <, >, >>, &    |
                        +---------+----------+
                                  |
                                  v
                  +---------------+---------------+
                  |  Single cmd & no redirection? |
                  +-------+---------------+-------+
                     Yes  |               |  No (pipes / < / > / >>)
                          v               v
             +------------------+  +------------------+
             | shell_builtins.py|  |  redirection.py  |
             | cd, pwd, export, |  |  os.pipe()       |
             | info, exit       |  |  os.dup2()       |
             +--------+---------+  |  os.open()       |
           Not builtin|            +--------+---------+
                      v                     |
             +------------------+           |
             |   executor.py    |<----------+
             |  os.fork()       |
             |  os.execvp()     |
             |  os.waitpid()    |
             +------------------+
```

---

## Features
- **Custom REPL & Prompt:** Colorized ANSI prompt (`vgs:<cwd>$ `) with custom startup banner and exit message (`lol bye`).
- **Built-in Commands:** `cd`, `pwd`, `export`, `info`, `exit` executed directly in the parent shell process.
- **Process Execution:** Runs external Linux binaries via `os.fork()` + `os.execvp()` + `os.waitpid()`.
- **Multi-Stage Pipelines (`|`):** Chains arbitrary commands in memory using `os.pipe()` and `os.dup2()`.
- **I/O Redirection (`<`, `>`, `>>`):** Rewires `stdin` (fd `0`) and `stdout` (fd `1`) to files with overwrite (`O_TRUNC`) and append (`O_APPEND`) modes.
- **Background Jobs (`&`):** Spawns detached child processes without blocking the prompt.
- **Signal Handling:** Catches `SIGINT` (`Ctrl+C`) and `EOFError` (`Ctrl+D`) gracefully so stuck children die without killing the shell.

---

## Quick Start

Requires **Linux / macOS / WSL (Ubuntu)** — POSIX syscalls like `os.fork()` are not supported natively on Windows CMD.

```bash
git clone [https://github.com/Vishnu-Girish/py-posix-shell.git](https://github.com/Vishnu-Girish/py-posix-shell.git)
cd py-posix-shell
python3 shell.py
```

### Example Session
```text
vgs:py-posix-shell$ info
vgs:py-posix-shell$ ls -la | grep .py > pyfiles.txt
vgs:py-posix-shell$ wc -l < pyfiles.txt
vgs:py-posix-shell$ sleep 5 &
vgs:py-posix-shell$ exit
```

---

## Demo

![Shellchenko startup banner and info command](./assets/demo-banner.png)

![Pipelines, redirection, and background jobs](./assets/demo-pipes.png)

---

## Edge Cases Handled
| Input / Scenario | Behavior |
| :--- | :--- |
| `notarealcommand` | Catches `FileNotFoundError` in child and calls `os._exit(127)` so no duplicate shell spawns. |
| `cat < ghost.txt` | Catches `OSError` before `dup2()` and prints error to `stderr` cleanly. |
| `echo "unclosed quote` | Catches `ValueError` in `shlex.split()` and returns a parse error instead of crashing. |
| `ls \|` (trailing pipe) | Ignores empty pipeline stages without crashing. |
| `cd /does/not/exist` | Catches `FileNotFoundError`, `NotADirectoryError`, and `PermissionError` in parent process. |
| `Ctrl+C` during `sleep 10` | Terminates the active child process while keeping the `vgs` prompt alive. |

---

## What I Learned Under the Hood
- **Why `cd` must be a built-in:** A forked child inherits its own copy of the current working directory. Running `cd` inside a child only changes the child's directory before it exits, leaving the parent shell unchanged.
- **Why `os._exit()` beats `sys.exit()` in forked children:** If `execvp()` fails inside a child, `os._exit()` terminates immediately without running parent cleanup handlers or flushing duplicated stdio buffers.
- **Closing unused pipe ends in the parent is mandatory:** If the parent keeps the write end of a pipe open after forking, the downstream reader command hangs forever waiting for EOF.
- **Module shadowing:** Naming a local file `builtins.py` collides with Python's standard library `builtins` module—renamed to `shell_builtins.py`.

---

## Project Structure
```text
py-posix-shell/
├── shell.py           # REPL loop, ANSI prompt, signal handling
├── parser.py          # Command tokenizer (quotes, |, <, >, >>, &)
├── shell_builtins.py  # Parent-process built-ins (cd, pwd, export, info, exit)
├── executor.py        # Single-command fork/execvp/waitpid engine
├── redirection.py     # Multi-stage pipelines & file descriptor dup2() wiring
└── README.md          # Architecture & documentation
```
