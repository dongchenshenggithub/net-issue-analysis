import subprocess

def grep_errors(file_path, pattern="ERROR|CRITICAL|Exception"):
    """Standard L2 log scrubbing"""
    cmd = f"grep -E '{pattern}' {file_path}"
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout
