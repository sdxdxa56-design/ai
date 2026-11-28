import os
import json
import uuid
import httpx
from datetime import datetime
from contextlib import asynccontextmanager
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
import psycopg

# ==========================================
# 1. إعدادات قاعدة البيانات (تأتي من Uppcoder)
# ==========================================
DATABASE_URL = os.environ.get("DATABASE_URL", "")

# ==========================================
# 2. المتغيرات المدمجة (مفتاحك واسم آلتك)
# ==========================================
# مفتاح API الخاص بك
INSTABOX_API_KEY = "ibk_j4ov7tnuse7frmpvtanbwqok6eimbfqofzdsai71fwxwk6pj1q"

# اسم الآلة الذي يظهر في صورتك
INSTABOX_MACHINE_ID = "agent-browser-w2na" 

INSTABOX_API_URL = "https://api.instabox.sh"

# ==========================================
# 3. إعدادات التطبيق وقاعدة البيانات
# ==========================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    if DATABASE_URL:
        try:
            with psycopg.connect(DATABASE_URL) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS jobs (
                        id TEXT PRIMARY KEY,
                        target TEXT NOT NULL,
                        status TEXT NOT NULL,
                        result TEXT,
                        created_at TIMESTAMP NOT NULL
                    )
                """)
            print("✅ Database connected and table created.")
        except Exception as e:
            print(f"❌ Database connection error: {e}")
    yield

app = FastAPI(lifespan=lifespan)

class ScanRequest(BaseModel):
    target: str

# ==========================================
# 4. دالة إرسال المهمة إلى InstaBox
# ==========================================
async def dispatch_to_instabox(job_id: str, target: str):
    if DATABASE_URL:
        with psycopg.connect(DATABASE_URL) as conn:
            conn.execute("UPDATE jobs SET status = 'running' WHERE id = %s", (job_id,))
    
    result = {}
    try:
        async with httpx.AsyncClient(timeout=3600) as client:
            # 1. إيقاظ الآلة
            await client.post(
                f"{INSTABOX_API_URL}/v1/machines/{INSTABOX_MACHINE_ID}/resume",
                headers={"Authorization": f"Bearer {INSTABOX_API_KEY}"}
            )
            
            # 2. تنفيذ السكريبت (لاحظ أن المسار أصبح scan.py مباشرة)
            exec_response = await client.post(
                f"{INSTABOX_API_URL}/v1/machines/{INSTABOX_MACHINE_ID}/exec",
                headers={"Authorization": f"Bearer {INSTABOX_API_KEY}"},
                json={
                    "cmd": f"python3 scan.py --target '{target}' --job-id '{job_id}'",
                    "timeout": 3600
                }
            )
            
            # محاولة قراءة الـ JSON من مخرجات الآلة
            try:
                output_data = exec_response.json()
            except:
                output_data = {"raw_output": exec_response.text}

            result = {
                "status_code": exec_response.status_code,
                "data": output_data
            }
    except Exception as e:
        result = {"error": str(e)}
    
    if DATABASE_URL:
        with psycopg.connect(DATABASE_URL) as conn:
            conn.execute(
                "UPDATE jobs SET status = 'done', result = %s WHERE id = %s",
                (json.dumps(result, ensure_ascii=False), job_id)
            )

# ==========================================
# 5. نقاط النهاية (API)
# ==========================================
@app.get("/")
def read_root():
    return {"message": "Vuln Orchestrator is running perfectly", "status": "ok"}

@app.post("/scan")
async def start_scan(request: ScanRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())[:8]
    if DATABASE_URL:
        with psycopg.connect(DATABASE_URL) as conn:
            conn.execute(
                "INSERT INTO jobs (id, target, status, created_at) VALUES (%s, %s, %s, %s)",
                (job_id, request.target, "queued", datetime.now())
            )
    background_tasks.add_task(dispatch_to_instabox, job_id, request.target)
    return {"job_id": job_id, "status": "queued", "message": "Scan started"}

@app.get("/jobs")
async def list_jobs():
    if not DATABASE_URL:
        return {"error": "Database not configured"}
    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute("SELECT id, target, status, created_at FROM jobs ORDER BY created_at DESC LIMIT 50").fetchall()
    return [{"id": r[0], "target": r[1], "status": r[2], "created_at": r[3]} for r in rows]

@app.get("/job/{job_id}")
async def get_job(job_id: str):
    if not DATABASE_URL:
        return {"error": "Database not configured"}
    with psycopg.connect(DATABASE_URL) as conn:
        row = conn.execute("SELECT * FROM jobs WHERE id = %s", (job_id,)).fetchone()
    if not row:
        return {"error": "Job not found"}
    return {
        "id": row[0], "target": row[1], "status": row[2],
        "result": json.loads(row[3]) if row[3] else None,
        "created_at": row[4]
    }
