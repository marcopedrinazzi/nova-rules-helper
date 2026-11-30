#!/usr/bin/env python3
import sys
import subprocess
import importlib.util
import shutil

def check_package(package_name):
    """Check if a Python package is installed."""
    spec = importlib.util.find_spec(package_name)
    return spec is not None

def check_decision_support():
    """Check the NOVA version and Decision components required by the runner."""
    try:
        from packaging.version import Version
        from nova import __version__
    except ImportError as error:
        print(f"[MISSING] Cannot check NOVA version: {error}")
        return False

    if Version(__version__) < Version("0.4.1"):
        print(f"[OUTDATED] NOVA {__version__} (requires 0.4.1 or later)")
        return False

    try:
        from nova.core.decision_parser import has_typed_llm
        from nova.core.decision import NovaEvaluationError
        from nova.evaluators.decision.config import DecisionConfig
    except ImportError as error:
        print(f"[MISSING] NOVA decision model support: {error}")
        return False
    print(f"[OK] NOVA {__version__} supports typed questions under llm:")
    return True

def check_command(command_name):
    """Check if a shell command exists."""
    try:
        subprocess.run([command_name, "--version"], capture_output=True, check=False)
        return True
    except FileNotFoundError:
        return False

def run_checks():
    """Verify core dependencies for Nova Rules validation and testing."""
    # python packages
    required_pkgs = ["nova", "colorama", "yaml", "sentence_transformers", "transformers"]
    # shell commands
    required_cmds = ["yamllint"]
    
    missing = []
    
    print("--- Environment Check ---")
    for pkg in required_pkgs:
        if check_package(pkg):
            print(f"[OK] {pkg} (Python package)")
        else:
            print(f"[MISSING] {pkg} (Python package)")
            missing.append(pkg)
            
    if not check_decision_support():
        missing.append("Nova decision model checks under llm:")

    for cmd in required_cmds:
        if check_command(cmd):
            print(f"[OK] {cmd} (Command line tool)")
        else:
            print(f"[MISSING] {cmd} (Command line tool)")
            missing.append(cmd)
            
    if missing:
        print("\nInstall or upgrade the required dependencies:")
        if shutil.which("uv"):
            print(f'uv pip install --python "{sys.executable}" --upgrade -r requirements.txt')
        else:
            print(f'"{sys.executable}" -m pip install --upgrade -r requirements.txt')
        return False
        
    print("\nAll core dependencies found.")
    return True

if __name__ == "__main__":
    if not run_checks():
        sys.exit(1)
