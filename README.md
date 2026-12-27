# AI 3D Cartoon Story Studio

Hindi-first local app:
- Gemini on Vertex AI creates a Hindi story, character bible, narration/dialogue and scene prompts.
- Veo 3.1 on Vertex AI creates 8-second 16:9 video clips.
- FFmpeg joins clips into one MP4.
- Test mode creates 3 clips. Full mode creates 75 clips (10 minutes).

## Important: API access
This project uses **Vertex AI**, not a Gemini API key. Gemini Developer API Veo preview endpoints were retired; the current Veo 3.1 `-001` models are documented on Google Cloud Vertex AI / Gemini platform. A Google AI Plus consumer subscription does not automatically include Vertex AI API usage or credits.

## Requirements
- Python 3.10+
- FFmpeg installed and available as `ffmpeg` in PATH
- Google Cloud project with billing enabled
- Vertex AI API enabled for that project
- Access/quota for Veo 3.1 in `us-central1`
- Google Cloud CLI (`gcloud`) installed

## Setup (Windows)
1. Install Python 3.10+, FFmpeg and Google Cloud CLI.
2. Extract this ZIP.
3. Open Command Prompt in the extracted folder.
4. Authenticate:
   ```bat
   gcloud auth application-default login
   ```
5. Create/select a Google Cloud project, enable Vertex AI API, and make sure billing is enabled.
6. Copy `.env.example` to `.env`; set `GCP_PROJECT_ID` to your project ID. Keep `GCP_LOCATION=us-central1` for the documented Veo 3.1 endpoint.
7. Install and run:
   ```bat
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn app:app --host 127.0.0.1 --port 8000
   ```
8. Open http://127.0.0.1:8000

## Setup (macOS/Linux)
```bash
gcloud auth application-default login
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your Google Cloud project ID
uvicorn app:app --host 127.0.0.1 --port 8000
```

## Safe first run
Leave **test run** checked. It creates 3 clips (24 seconds total). Confirm the MP4 and story JSON work before unchecking test mode.

## Full 10-minute mode
Uncheck test mode. The app creates 75 x 8-second clips = 600 seconds, then concatenates them. This can take a long time and consume significant paid API quota. Check current pricing, billing and project quota before running.

## Notes / limitations
- This is a local starter implementation, not a hosted service.
- The app keeps job state in memory; restarting the server loses live job status.
- It does not yet include a dedicated Hindi TTS voice pipeline, subtitle burn-in, thumbnail generation, cloud storage, user accounts, or persistent job queue.
- Veo 3.1 model documentation lists English as its prompt language. The app therefore asks Gemini to create English visual prompts while keeping narration and dialogue in Hindi in `story.json`.
- Veo can generate sound, but consistent Hindi narration/character voices across 75 clips are not guaranteed by this starter. Add a dedicated Hindi TTS/mixing stage for production.
- Never put service-account credentials or secrets in frontend code or upload them to GitHub.

## Architecture
Browser UI -> FastAPI backend -> Gemini text planner (Vertex AI) -> Veo 3.1 clip generation (Vertex AI) -> local MP4 files -> FFmpeg concat -> downloadable MP4.


## Replit online setup (no local software installation)
1. Open https://replit.com/import and choose ZIP.
2. Upload `AI_3D_Cartoon_Story_Studio.zip` and import.
3. In Replit, open Tools -> Secrets and add:
   - `GCP_PROJECT_ID` = your Google Cloud project ID
   - `GCP_LOCATION` = `us-central1`
   - `GOOGLE_SERVICE_ACCOUNT_JSON` = the complete JSON contents of a Google Cloud service-account key
   - `GEMINI_TEXT_MODEL` = `gemini-2.5-flash`
4. The service account needs Vertex AI permissions (for example, Vertex AI User) in the selected project, and billing/API/model access must be enabled.
5. Press Run. The app preview should open on port 3000.
6. Test with the 3-clip test mode before considering full 10-minute generation.
7. To make it available at a public URL, use Replit Publishing. Review deployment costs and add production secrets in the Publishing settings.

Never paste service-account JSON into the Agent chat, source files, public messages, or GitHub. Add it only in the private Secrets panel. Replit development secrets and published-app secrets may be configured separately.

For production reliability, use a persistent job queue and Cloud Storage for output files. This starter keeps job status and rendered MP4 files locally/in memory, so a restart or scale-to-zero event can interrupt a render. Replit deployment type and storage behavior should be reviewed before long renders.
