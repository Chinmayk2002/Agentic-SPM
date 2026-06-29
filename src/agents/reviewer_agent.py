"""Reviewer/Executor sandbox agent.

Compiles code, applies patches, and executes test suites inside a Dockerized
sandbox or isolated local subprocess fallback.
"""

import os
import subprocess
import tempfile
import docker
from typing import Dict, Any, Optional
from src.agents.model_client import load_config


class ReviewerAgent:
    """Agent running compilation and test executions in an isolated sandbox environment."""

    def __init__(self, config_path: str = "configs/config.yaml") -> None:
        self.config = load_config(config_path)
        sandbox_config = self.config.get("sandbox", {})
        self.docker_image = sandbox_config.get("docker_image", "python:3.11-slim")
        self.timeout = sandbox_config.get("timeout_seconds", 120)
        
        # Initialize docker client
        try:
            self.docker_client = docker.from_env()
            # Test docker availability
            self.docker_client.ping()
            self.use_docker = True
        except Exception:
            self.use_docker = False
            # Fall back to local subprocess isolation inside workspace

    def run_validation(self, code: str, test_code: str, test_cmd: str = "pytest") -> Dict[str, Any]:
        """Runs test script on target code inside a sandbox, returning execution outputs."""
        # Create temp folder inside workspace (Windows workspace safety)
        workspace_temp = os.path.join(os.getcwd(), "temp_sandbox")
        os.makedirs(workspace_temp, exist_ok=True)
        
        fd_c, code_file = tempfile.mkstemp(suffix=".py", dir=workspace_temp)
        fd_t, test_file = tempfile.mkstemp(suffix=".py", dir=workspace_temp)
        
        try:
            with os.fdopen(fd_c, "w", encoding="utf-8") as f:
                f.write(code)
            with os.fdopen(fd_t, "w", encoding="utf-8") as f:
                f.write(test_code)

            if self.use_docker:
                return self._run_in_docker(code_file, test_file, test_cmd)
            else:
                return self._run_locally(code_file, test_file, test_cmd)
        finally:
            # Clean up files
            try:
                os.remove(code_file)
                os.remove(test_file)
                if os.path.exists(workspace_temp) and not os.listdir(workspace_temp):
                    os.rmdir(workspace_temp)
            except Exception:
                pass

    def _run_locally(self, code_file: str, test_file: str, test_cmd: str) -> Dict[str, Any]:
        """Runs the validation command inside a local isolated subprocess using .venv python."""
        # Use workspace python interpreter for safety
        python_bin = os.path.join(os.getcwd(), ".venv", "Scripts", "python.exe")
        if not os.path.exists(python_bin):
            python_bin = "python"

        # Construct target execution arguments depending on pytest/python
        if test_cmd == "pytest":
            cmd = [python_bin, "-m", "pytest", test_file]
        else:
            cmd = [python_bin, test_file]

        try:
            res = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            return {
                "success": res.returncode == 0,
                "exit_code": res.returncode,
                "stdout": res.stdout,
                "stderr": res.stderr,
                "sandbox_type": "local_subprocess"
            }
        except subprocess.TimeoutExpired as e:
            return {
                "success": False,
                "exit_code": -1,
                "stdout": e.stdout if e.stdout else "",
                "stderr": f"Execution Timed Out after {self.timeout}s: {e.stderr}",
                "sandbox_type": "local_subprocess"
            }
        except Exception as e:
            return {
                "success": False,
                "exit_code": -1,
                "stdout": "",
                "stderr": f"Local Subprocess Failure: {e}",
                "sandbox_type": "local_subprocess"
            }

    def _run_in_docker(self, code_file: str, test_file: str, test_cmd: str) -> Dict[str, Any]:
        """Runs validation command inside a Docker sandbox container mount."""
        code_basename = os.path.basename(code_file)
        test_basename = os.path.basename(test_file)
        
        # Volumes to mount (mapping the host path to container path /app)
        binds = {
            os.path.dirname(code_file): {
                "bind": "/app",
                "mode": "rw"
            }
        }
        
        # Container execution commands
        if test_cmd == "pytest":
            command = f"pytest /app/{test_basename}"
        else:
            command = f"python /app/{test_basename}"

        try:
            container = self.docker_client.containers.run(
                image=self.docker_image,
                command=command,
                volumes=binds,
                working_dir="/app",
                detach=True,
                network_mode="none",  # Security isolation
                mem_limit=self.config.get("sandbox", {}).get("memory_limit", "4g")
            )
            
            # Wait for container completion with timeout
            result = container.wait(timeout=self.timeout)
            logs = container.logs(stdout=True, stderr=True).decode("utf-8")
            exit_code = result.get("StatusCode", -1)
            
            container.remove()
            
            return {
                "success": exit_code == 0,
                "exit_code": exit_code,
                "stdout": logs,
                "stderr": "",
                "sandbox_type": "docker"
            }
        except Exception as e:
            # Fall back to local execution if docker launch fails
            return self._run_locally(code_file, test_file, test_cmd)
