# will implement soon
import os
import subprocess

def run(artifact_path: str) -> dict:
    bat_path = os.path.join(artifact_path, "run.bat")
    
    try:
        result = subprocess.run(
            [bat_path],
            cwd=artifact_path,
            capture_output=True,
            check=False,
            text=True
        )
        
        if(result.returncode == 0):
            status = "SUCCESS"
        else:
            status = "FAILURE"
            
        return {
            "status": status,
            "code": result.returncode,
            "output": result.stdout.strip() or result.stderr.strip()
        }
    except Exception as e:
        return {
            "status": "failed",
            "code": -1,
            "output": str(e)
        }