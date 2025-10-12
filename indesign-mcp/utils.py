import subprocess
import os
from typing import Any, Dict


async def execute_extendscript(script: str) -> Dict[str, Any]:
    """Execute ExtendScript in InDesign and return the result."""
    try:
        script_path = "/tmp/indesign_script.jsx"
        with open(script_path, "w") as f:
            f.write(script)

        indesign_apps = [
            "Adobe InDesign 2025",
            "Adobe InDesign 2024",
            "Adobe InDesign 2023",
            "Adobe InDesign CC 2024",
            "Adobe InDesign CC 2023",
            "Adobe InDesign",
        ]

        result = None
        for app_name in indesign_apps:
            try:
                cmd = [
                    "osascript",
                    "-e",
                    f'tell application "{app_name}" to do script alias POSIX file "{script_path}" language javascript',
                ]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    break
            except subprocess.TimeoutExpired:
                continue
            except Exception:
                continue

        os.unlink(script_path)

        if result and result.returncode == 0:
            return {"success": True, "result": result.stdout.strip()}
        else:
            error_msg = result.stderr.strip() if result else "Could not find InDesign application"
            return {"success": False, "error": error_msg}

    except subprocess.TimeoutExpired:
        return {"success": False, "error": "Script execution timed out"}
    except Exception as e:
        return {"success": False, "error": str(e)}


