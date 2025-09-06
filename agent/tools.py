import pathlib
import subprocess
from typing import Tuple
from langchain_core.tools import tool

# Root directory where all generated project files will be stored.
PROJECT_ROOT = pathlib.Path.cwd() / "generated_project"


def safe_path_for_project(path: str) -> pathlib.Path:
    """
    Ensures that all file operations stay within the PROJECT_ROOT directory.
    Prevents accidental or malicious attempts to access files outside
    the project workspace (security sandboxing).

    Args:
        path (str): Relative path requested by the agent.

    Returns:
        pathlib.Path: A safe absolute path inside PROJECT_ROOT.

    Raises:
        ValueError: If the resolved path points outside PROJECT_ROOT.
    """
    p = (PROJECT_ROOT / path).resolve()
    if PROJECT_ROOT.resolve() not in p.parents and PROJECT_ROOT.resolve() != p.parent and PROJECT_ROOT.resolve() != p:
        raise ValueError("Attempt to write outside project root")
    return p


@tool
def write_file(path: str, content: str) -> str:
    """
    Writes given content into a file inside the project root.
    - Automatically creates parent directories if they don’t exist.
    - Overwrites file content if the file already exists.

    Args:
        path (str): File path relative to project root.
        content (str): Text content to be written.

    Returns:
        str: Confirmation message with the file’s absolute path.
    """
    p = safe_path_for_project(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    return f"WROTE:{p}"


@tool
def read_file(path: str) -> str:
    """
    Reads and returns the content of a file inside the project root.

    Args:
        path (str): File path relative to project root.

    Returns:
        str: File contents if file exists, else empty string.
    """
    p = safe_path_for_project(path)
    if not p.exists():
        return ""
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


@tool
def get_current_directory() -> str:
    """
    Returns the absolute path of the current project root directory.
    Useful for orienting the agent within the sandboxed workspace.

    Returns:
        str: Path to PROJECT_ROOT.
    """
    return str(PROJECT_ROOT)


@tool
def list_files(directory: str = ".") -> str:
    """
    Lists all files inside a given directory (within project root).
    - Recursively lists files in subdirectories.

    Args:
        directory (str): Relative path to the directory (default: root).

    Returns:
        str: Newline-separated list of file paths (relative to root).
             If no files exist, returns "No files found."
    """
    p = safe_path_for_project(directory)
    if not p.is_dir():
        return f"ERROR: {p} is not a directory"
    files = [str(f.relative_to(PROJECT_ROOT)) for f in p.glob("**/*") if f.is_file()]
    return "\n".join(files) if files else "No files found."


@tool
def run_cmd(cmd: str, cwd: str = None, timeout: int = 30) -> Tuple[int, str, str]:
    """
    Executes a shell command inside the project workspace.

    Args:
        cmd (str): The shell command to run.
        cwd (str, optional): Directory (relative to project root) to run command in.
        timeout (int, optional): Max time (in seconds) before process is killed.

    Returns:
        Tuple[int, str, str]:
            - returncode: exit code of the process.
            - stdout: standard output from command.
            - stderr: standard error output from command.
    """
    cwd_dir = safe_path_for_project(cwd) if cwd else PROJECT_ROOT
    res = subprocess.run(
        cmd,
        shell=True,
        cwd=str(cwd_dir),
        capture_output=True,
        text=True,
        timeout=timeout
    )
    return res.returncode, res.stdout, res.stderr


def init_project_root():
    """
    Ensures the project root directory exists.
    If it does not exist, creates it (including parent directories).

    Returns:
        str: Path to PROJECT_ROOT as a string.
    """
    PROJECT_ROOT.mkdir(parents=True, exist_ok=True)
    return str(PROJECT_ROOT)
