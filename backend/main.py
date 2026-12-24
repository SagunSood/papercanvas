from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from uuid import uuid4, UUID
import time
app = FastAPI(title="PaperCanvas")
root = Path("data")
root.mkdir(exist_ok=True)
@app.post("/api/sessions")
def create():
    sid = str(uuid4())
    (root / sid).mkdir()
    return {"id": sid}
@app.post("/api/sessions/{sid}/capture")
async def capture(sid: UUID, file: UploadFile = File(...)):
    folder = root / str(sid)
    if not folder.is_dir():
        raise HTTPException(404)
    ext = {"image/jpeg": ".jpg", "audio/webm": ".webm", "audio/mp4": ".m4a", "audio/ogg": ".ogg", "audio/wav": ".wav"}.get((file.content_type or "").split(";")[0].strip().lower())
    if not ext:
        raise HTTPException(415, detail=f"Unsupported media type: {file.content_type}")
    data = await file.read(50 * 1024 * 1024 + 1)
    if len(data) > 50 * 1024 * 1024:
        raise HTTPException(413)
    name = f"{time.time_ns()}-{uuid4().hex[:8]}{ext}"
    (folder / name).write_bytes(data)
    return {"file": name}
@app.get("/api/sessions/{sid}")
def session(sid: UUID):
    folder = root / str(sid)
    if not folder.is_dir():
        raise HTTPException(404)
    return {"id": str(sid), "files": sorted(p.name for p in folder.iterdir())}
app.mount("/", StaticFiles(directory="web", html=True), name="web")
