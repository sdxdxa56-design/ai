from fastapi import FastAPI
import subprocess
import traceback
import os

app = FastAPI()

# ⚠️ ضع اسم الـ Codespace الخاص بك هنا
CODESPACE_NAME = "your-codespace-name-here" 
# ⚠️ ضع مسار مستودعك داخل الـ Codespace
REPO_PATH = "/workspaces/your-repo-name" 

@app.get("/")
def read_root():
    return {"message": "Vuln Orchestrator is running"}

@app.post("/scan")
async def start_scan(target: str):
    try:
        # بناء الأمر الذي سيتم تنفيذه داخل Codespace
        command = (
            f"gh codespace ssh --codespace {CODESPACE_NAME} -- "
            f"'cd {REPO_PATH} && python3 scan.py --target {target} --job-id 123'"
        )
        
        # تنفيذ الأمر محلياً في Uppcoder (الذي بدوره يتصل بـ Codespace)
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=600  # مهلة 10 دقائق
        )
        
        return {
            "status_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
    except subprocess.TimeoutExpired:
        return {"error": "Scan timed out after 10 minutes"}
    except Exception as e:
        return {"error": str(e), "trace": traceback.format_exc()}