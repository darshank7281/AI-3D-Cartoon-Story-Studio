import os, json, re, time, threading, subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
BASE = Path(__file__).parent
OUTPUT = BASE / "outputs"
OUTPUT.mkdir(exist_ok=True)
JOBS = {}
POOL = ThreadPoolExecutor(max_workers=1)

app = FastAPI(title="AI 3D Cartoon Story Studio")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

class GenerateRequest(BaseModel):
    story_idea: str = Field(min_length=3, max_length=500)
    title: str = "मेरी 3D कार्टून कहानी"
    model: str = "veo-3.1-fast-generate-001"
    test_mode: bool = True
    max_clips: int = Field(default=3, ge=1, le=75)

def get_client():
    project = os.getenv("GCP_PROJECT_ID")
    location = os.getenv("GCP_LOCATION", "us-central1")
    if not project:
        raise RuntimeError("GCP_PROJECT_ID missing. Add it as a Replit Secret.")
    # Replit-friendly auth: store the service-account JSON as a private Secret.
    service_account_json = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
    if service_account_json:
        from google.oauth2 import service_account
        info = json.loads(service_account_json)
        credentials = service_account.Credentials.from_service_account_info(
            info,
            scopes=["https://www.googleapis.com/auth/cloud-platform"]
        )
        return genai.Client(
            vertexai=True, project=project, location=location,
            credentials=credentials
        )
    # Local development fallback: Application Default Credentials.
    return genai.Client(vertexai=True, project=project, location=location)

def build_story(client, idea, title, clip_count):
    prompt = f"""
तुम बच्चों के लिए अनुभवी हिंदी 3D एनिमेशन कहानी लेखक और फिल्म निर्देशक हो।
कहानी का विचार: {idea}
शीर्षक: {title}
लक्ष्य: 10 मिनट की family-friendly कहानी। इस प्रोजेक्ट में अभी {clip_count} वीडियो क्लिप बनेंगी।
एक JSON object लौटाओ, Markdown नहीं:
{{
 "title":"हिंदी शीर्षक",
 "logline":"एक वाक्य",
 "characters":[{{"name":"नाम","visual":"स्थायी रूप-रंग, कपड़े, रंग, उम्र जैसी काल्पनिक विशेषताएं","voice":"आवाज का वर्णन"}}],
 "scenes":[
  {{"scene":1,"duration_seconds":8,"narration_hi":"हिंदी narrator dialogue","character_dialogue_hi":"हिंदी संवाद या खाली string","video_prompt_en":"English cinematic 3D family animation prompt. Describe action, camera, lighting, setting, character appearance. Include the exact spoken Hindi line in Devanagari only if character_dialogue_hi is non-empty. Avoid subtitles, text, logos. 16:9."}}
 ]
}}
ठीक {clip_count} scenes बनाओ। सभी scenes में character design और location consistent रखो।
हर scene का video_prompt_en अंग्रेज़ी में हो क्योंकि Veo prompt input English लेता है।
बच्चों के लिए सुरक्षित, सकारात्मक, रोमांचक कहानी बनाओ। शुरुआत के पहले scene में strong visual hook हो।
"""
    response = client.models.generate_content(
        model=os.getenv("GEMINI_TEXT_MODEL", "gemini-2.5-flash"),
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json")
    )
    raw = response.text or ""
    raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M)
    data = json.loads(raw)
    scenes = data.get("scenes", [])
    if len(scenes) != clip_count:
        raise RuntimeError(f"Gemini returned {len(scenes)} scenes; expected {clip_count}. Try again.")
    return data

def make_video(client, job_id, req):
    job = JOBS[job_id]
    try:
        job["status"] = "planning"
        job["message"] = "Gemini कहानी और scene prompts तैयार कर रहा है…"
        count = req.max_clips if req.test_mode else 75
        story = build_story(client, req.story_idea, req.title, count)
        job["story"] = story
        job["progress"] = 5
        job["message"] = "Story तैयार। अब Veo clips बना रहा है…"
        jobdir = OUTPUT / job_id
        jobdir.mkdir(exist_ok=True)
        (jobdir / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8")
        concat_file = jobdir / "clips.txt"
        clip_paths = []
        for idx, scene in enumerate(story["scenes"], 1):
            job["status"] = "rendering"
            job["current_scene"] = idx
            job["message"] = f"Veo clip {idx}/{count} generate कर रहा है…"
            prompt = scene["video_prompt_en"]
            operation = client.models.generate_videos(
                model=req.model,
                prompt=prompt,
                config=types.GenerateVideosConfig(
                    aspect_ratio="16:9",
                    duration_seconds=8,
                    number_of_videos=1
                )
            )
            while not operation.done:
                time.sleep(10)
                operation = client.operations.get(operation)
            if not operation.response or not operation.response.generated_videos:
                raise RuntimeError(f"Veo ने scene {idx} के लिए video return नहीं किया।")
            generated = operation.response.generated_videos[0]
            client.files.download(file=generated.video)
            clip_path = jobdir / f"scene_{idx:03d}.mp4"
            generated.video.save(str(clip_path))
            clip_paths.append(clip_path)
            job["progress"] = 5 + int(85 * idx / count)
            with concat_file.open("a", encoding="utf-8") as f:
                f.write(f"file '{clip_path.as_posix()}'\n")
        job["message"] = "सभी clips बन गईं। FFmpeg से जोड़ रहा है…"
        final_path = jobdir / "final_story.mp4"
        cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
               "-c:a", "aac", "-movflags", "+faststart", str(final_path)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError("FFmpeg error: " + result.stderr[-1200:])
        job.update(status="completed", progress=100, message="वीडियो तैयार है!", video_url=f"/download/{job_id}")
    except Exception as e:
        job.update(status="failed", message=str(e), error=str(e))

@app.get("/")
def home():
    return FileResponse(BASE / "static" / "index.html")

@app.post("/api/generate")
def generate(req: GenerateRequest):
    try:
        client = get_client()
    except Exception as e:
        raise HTTPException(400, str(e))
    job_id = str(int(time.time() * 1000))
    JOBS[job_id] = {"status":"queued", "progress":0, "message":"काम queue में है", "current_scene":0}
    POOL.submit(make_video, client, job_id, req)
    return {"job_id":job_id, "test_mode":req.test_mode}

@app.get("/api/status/{job_id}")
def status(job_id: str):
    if job_id not in JOBS:
        raise HTTPException(404, "Job not found")
    j = JOBS[job_id]
    return {k:v for k,v in j.items() if k not in ("story", "error")}

@app.get("/api/story/{job_id}")
def story(job_id: str):
    if job_id not in JOBS or "story" not in JOBS[job_id]:
        raise HTTPException(404, "Story not ready")
    return JOBS[job_id]["story"]

@app.get("/download/{job_id}")
def download(job_id: str):
    path = OUTPUT / job_id / "final_story.mp4"
    if not path.exists():
        raise HTTPException(404, "Video not ready")
    return FileResponse(path, media_type="video/mp4", filename="3d_cartoon_story.mp4")
