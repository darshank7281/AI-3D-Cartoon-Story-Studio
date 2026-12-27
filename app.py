import streamlit as st
import os, io, asyncio, tempfile, subprocess, sqlite3, uuid
from datetime import datetime
import numpy as np
import edge_tts
import imageio_ffmpeg
from google import genai
from supabase import create_client
from supabase.client import ClientOptions

# =========================================================
# PAGE CONFIG + RUBY RED GLASSMORPHISM THEME
# =========================================================
st.set_page_config(
    page_title="AI 3D Cartoon Story Studio",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --bg:#160A10; --panel:rgba(50,18,30,.68); --panel2:rgba(65,22,38,.62);
  --red:#E63959; --red2:#FF7185; --text:#FFF7F8; --muted:#D7BAC2;
  --line:rgba(255,113,133,.20);
}
html, body, [class*="css"] {font-family:Inter,sans-serif;}
.stApp {
  background:
    radial-gradient(ellipse at 12% 0%, rgba(180,35,75,.22), transparent 38%),
    radial-gradient(ellipse at 90% 15%, rgba(230,57,89,.13), transparent 32%),
    linear-gradient(135deg,#10070C 0%,#1B0B12 55%,#13080E 100%);
  color:var(--text);
}
[data-testid="stHeader"] {background:rgba(16,7,12,.72);}
[data-testid="stSidebar"] {
  background:linear-gradient(180deg,rgba(42,14,26,.97),rgba(20,8,14,.98));
  border-right:1px solid var(--line);
}
[data-testid="stSidebar"] * {color:var(--text)!important;}
.block-container {padding-top:1.7rem;padding-bottom:3rem;max-width:1500px;}
h1,h2,h3,h4,h5 {color:#fff!important;letter-spacing:-.4px;}
p,li,label,.stMarkdown,.stCaption {color:#F3E5E9!important;}
small,.muted {color:var(--muted)!important;}
div[data-testid="stMetric"] {
  background:linear-gradient(145deg,rgba(82,25,46,.76),rgba(39,13,25,.78));
  border:1px solid var(--line);border-radius:18px;padding:18px;
  box-shadow:0 12px 35px rgba(0,0,0,.18);
}
div[data-testid="stMetricLabel"] {color:#E7C8D0!important;}
div[data-testid="stMetricValue"] {color:#fff!important;}
.stButton>button, .stDownloadButton>button {
  background:linear-gradient(135deg,#E63959,#B91F43)!important;
  color:#fff!important;border:1px solid rgba(255,150,165,.35)!important;
  border-radius:12px!important;font-weight:700!important;
  min-height:42px;box-shadow:0 6px 22px rgba(230,57,89,.22);
  transition:all .2s ease;
}
.stButton>button:hover,.stDownloadButton>button:hover {
  background:linear-gradient(135deg,#FF7185,#D52C50)!important;
  transform:translateY(-1px);box-shadow:0 8px 26px rgba(230,57,89,.35);
}
.stTextInput input,.stTextArea textarea,.stSelectbox div[data-baseweb="select"],
.stNumberInput input {
  background:rgba(25,9,16,.88)!important;color:#fff!important;
  border:1px solid rgba(255,113,133,.28)!important;border-radius:11px!important;
}
.stTextInput input::placeholder,.stTextArea textarea::placeholder {color:#BFA3AC!important;}
.stRadio label,.stCheckbox label {color:#F8E9ED!important;}
div[data-baseweb="tab-list"] {gap:8px;}
button[data-baseweb="tab"] {color:#EAD5DB!important;}
button[data-baseweb="tab"][aria-selected="true"] {
  color:#FF8295!important;border-bottom-color:#E63959!important;
}
div[data-testid="stFileUploader"] {
  background:rgba(48,15,29,.55);border:1px dashed rgba(255,113,133,.4);
  border-radius:16px;padding:12px;
}
div[data-testid="stAlert"] {border-radius:14px;}
hr {border-color:rgba(255,113,133,.18)!important;}
.glass {
  background:linear-gradient(145deg,rgba(83,27,49,.68),rgba(37,12,23,.70));
  border:1px solid rgba(255,113,133,.22);border-radius:20px;
  padding:22px;box-shadow:0 14px 42px rgba(0,0,0,.22);
  backdrop-filter:blur(14px);
}
.hero {
  background:radial-gradient(circle at 85% 20%,rgba(255,113,133,.22),transparent 32%),
  linear-gradient(120deg,rgba(83,20,43,.95),rgba(35,10,21,.95));
  border:1px solid rgba(255,113,133,.30);border-radius:24px;
  padding:30px;box-shadow:0 18px 50px rgba(0,0,0,.25);
}
.eyebrow {color:#FF91A2;font-size:12px;font-weight:800;letter-spacing:2px;text-transform:uppercase;}
.subtle {color:#D7BAC2!important;font-size:13px;}
.pill {display:inline-block;padding:6px 11px;border-radius:30px;
background:rgba(230,57,89,.16);border:1px solid rgba(255,113,133,.3);
color:#FFC2CC;font-size:12px;font-weight:700;}
</style>
""", unsafe_allow_html=True)

# =========================================================
# SECRETS / CONNECTIONS
# =========================================================
def secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return os.getenv(name, default)

GEMINI_API_KEY = secret("GEMINI_API_KEY")
GEMINI_MODEL = secret("GEMINI_MODEL", "gemini-3.5-flash-lite")
SUPABASE_URL = secret("SUPABASE_URL")
SUPABASE_KEY = secret("SUPABASE_KEY")
STREAMLIT_APP_URL = "https://ai-3d-cartoon-story-studio-krkkof2f2ee4tkub2x7thr.streamlit.app/"
AUTH_DB_PATH = "/tmp/story_studio_auth.sqlite3"

class SQLiteAuthStorage:
    """Small persistent PKCE/session store, separated by browser session."""
    def __init__(self, namespace):
        self.namespace = str(namespace)
        with sqlite3.connect(AUTH_DB_PATH, timeout=20) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS auth_storage (namespace TEXT, item_key TEXT, item_value TEXT, PRIMARY KEY(namespace, item_key))")
            conn.commit()

    def get_item(self, key):
        with sqlite3.connect(AUTH_DB_PATH, timeout=20) as conn:
            row = conn.execute(
                "SELECT item_value FROM auth_storage WHERE namespace=? AND item_key=?",
                (self.namespace, str(key))
            ).fetchone()
        return row[0] if row else None

    def set_item(self, key, value):
        with sqlite3.connect(AUTH_DB_PATH, timeout=20) as conn:
            conn.execute(
                "INSERT INTO auth_storage(namespace,item_key,item_value) VALUES(?,?,?) "
                "ON CONFLICT(namespace,item_key) DO UPDATE SET item_value=excluded.item_value",
                (self.namespace, str(key), str(value))
            )
            conn.commit()

    def remove_item(self, key):
        with sqlite3.connect(AUTH_DB_PATH, timeout=20) as conn:
            conn.execute(
                "DELETE FROM auth_storage WHERE namespace=? AND item_key=?",
                (self.namespace, str(key))
            )
            conn.commit()

def get_supabase(namespace):
    if not SUPABASE_URL or not SUPABASE_KEY:
        return None
    options = ClientOptions(
        flow_type="pkce",
        storage=SQLiteAuthStorage(namespace)
    )
    return create_client(SUPABASE_URL, SUPABASE_KEY, options=options)

def get_gemini():
    if not GEMINI_API_KEY:
        return None
    return genai.Client(api_key=GEMINI_API_KEY)

if "auth_user" not in st.session_state: st.session_state.auth_user = None
if "access_token" not in st.session_state: st.session_state.access_token = None
if "refresh_token" not in st.session_state: st.session_state.refresh_token = None
if "credits" not in st.session_state: st.session_state.credits = 0
if "projects" not in st.session_state: st.session_state.projects = []
if "page" not in st.session_state: st.session_state.page = "Dashboard"
if "story" not in st.session_state: st.session_state.story = ""
if "characters" not in st.session_state: st.session_state.characters = ""
if "scenes" not in st.session_state: st.session_state.scenes = ""
if "oauth_url" not in st.session_state: st.session_state.oauth_url = None

# Keep the same storage namespace across Google's redirect back to this app.
try:
    query_namespace = st.query_params.get("sb_session")
except Exception:
    query_namespace = None
if query_namespace:
    st.session_state.sb_storage_namespace = str(query_namespace)
if "sb_storage_namespace" not in st.session_state:
    st.session_state.sb_storage_namespace = uuid.uuid4().hex

if ("sb_client" not in st.session_state or
        st.session_state.get("sb_client_namespace") != st.session_state.sb_storage_namespace):
    st.session_state.sb_client = get_supabase(st.session_state.sb_storage_namespace)
    st.session_state.sb_client_namespace = st.session_state.sb_storage_namespace
sb = st.session_state.sb_client

def restore_supabase_session():
    if sb and st.session_state.access_token and st.session_state.refresh_token:
        try:
            sb.auth.set_session(st.session_state.access_token, st.session_state.refresh_token)
        except Exception:
            pass

def load_credits():
    restore_supabase_session()
    if not sb or not st.session_state.auth_user: return
    try:
        result = sb.table("profiles").select("credits").eq(
            "user_id", st.session_state.auth_user["id"]
        ).single().execute()
        st.session_state.credits = result.data.get("credits", 0)
    except Exception:
        pass

def spend_credits(amount):
    restore_supabase_session()
    if not sb or not st.session_state.auth_user:
        st.error("Please login first.")
        return False
    try:
        result = sb.rpc("spend_credits", {"amount": int(amount)}).execute()
        st.session_state.credits = result.data
        return True
    except Exception as e:
        st.error(f"Credits deduction failed: {e}")
        load_credits()
        return False

# Handle Google's OAuth callback before showing the login screen.
try:
    google_code = st.query_params.get("code")
except Exception:
    google_code = None

if google_code and sb and not st.session_state.auth_user:
    try:
        oauth_result = sb.auth.exchange_code_for_session({"auth_code": google_code})
        oauth_user = oauth_result.user
        oauth_session = oauth_result.session
        metadata = getattr(oauth_user, "user_metadata", None) or {}
        st.session_state.auth_user = {
            "id": oauth_user.id,
            "email": oauth_user.email,
            "user_metadata": metadata
        }
        st.session_state.access_token = oauth_session.access_token
        st.session_state.refresh_token = oauth_session.refresh_token
        st.session_state.oauth_url = None
        try:
            st.query_params.pop("code", None)
        except Exception:
            pass
        load_credits()
        st.rerun()
    except Exception as e:
        st.error(f"Google login failed: {e}")
        st.info("Please restart Google login and try again. OAuth codes can only be used once and expire quickly.")

def login_screen():
    st.markdown('<div class="hero"><div class="eyebrow">WELCOME TO YOUR CREATIVE SPACE</div><h1>AI 3D Cartoon Story Studio</h1><p class="subtle">Create stories, characters, scenes, voiceovers and finished videos.</p></div>', unsafe_allow_html=True)
    if not sb:
        st.error("Supabase connection missing. Check SUPABASE_URL and SUPABASE_KEY in Streamlit Secrets.")
        return

    if st.button("Continue with Google", use_container_width=True, key="google_login"):
        try:
            callback_url = f"{STREAMLIT_APP_URL}?sb_session={st.session_state.sb_storage_namespace}"
            oauth_res = sb.auth.sign_in_with_oauth({
                "provider": "google",
                "options": {"redirect_to": callback_url}
            })
            st.session_state.oauth_url = oauth_res.url
        except Exception as e:
            st.error(f"Could not start Google login: {e}")

    if st.session_state.oauth_url:
        st.link_button("Open Google sign-in", st.session_state.oauth_url, use_container_width=True)

    st.markdown("<div style='text-align:center;color:#D7BAC2;margin:12px 0'>OR CONTINUE WITH EMAIL</div>", unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["Login", "Create account"])
    with tab1:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)
        if submitted:
            try:
                res = sb.auth.sign_in_with_password({"email": email, "password": password})
                st.session_state.auth_user = {"id": res.user.id, "email": res.user.email, "user_metadata": getattr(res.user, "user_metadata", None) or {}}
                st.session_state.access_token = res.session.access_token
                st.session_state.refresh_token = res.session.refresh_token
                load_credits()
                st.rerun()
            except Exception as e: st.error(f"Login failed: {e}")
    with tab2:
        with st.form("signup_form"):
            email2 = st.text_input("Email address")
            password2 = st.text_input("Password", type="password")
            submitted2 = st.form_submit_button("Create account", use_container_width=True)
        if submitted2:
            try:
                res = sb.auth.sign_up({"email": email2, "password": password2})
                if res.session:
                    st.session_state.auth_user = {"id": res.user.id, "email": res.user.email, "user_metadata": getattr(res.user, "user_metadata", None) or {}}
                    st.session_state.access_token = res.session.access_token
                    st.session_state.refresh_token = res.session.refresh_token
                    load_credits()
                    st.success("Account created.")
                    st.rerun()
                else:
                    st.success("Account created. Check your email for confirmation, then login.")
            except Exception as e: st.error(f"Signup failed: {e}")

if not st.session_state.auth_user:
    login_screen()
    st.stop()

load_credits()

# =========================================================
# COMMON HELPERS
# =========================================================
def add_project(title, kind, content):
    st.session_state.projects.insert(0, {
        "title": title, "kind": kind, "created": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        "content": content
    })

def gemini_text(prompt):
    client = get_gemini()
    if not client:
        st.error("GEMINI_API_KEY missing in Streamlit Secrets.")
        return None
    try:
        response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        return response.text
    except Exception as e:
        st.error(f"Gemini error: {e}. Check GEMINI_MODEL in Streamlit Secrets.")
        return None

def run_ffmpeg(args):
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    result = subprocess.run([ffmpeg] + args, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-2500:])
    return result

def generate_voice(text, voice):
    async def _make(path):
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(path)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tmp.close()
    asyncio.run(_make(tmp.name))
    with open(tmp.name, "rb") as f: data = f.read()
    os.unlink(tmp.name)
    return data

def make_music(mood, seconds=60):
    # Simple synthesized background tone bed (not an AI-composed song).
    rates = {"Horror": (110, 55), "Happy": (440, 554), "Emotional": (220, 277),
             "Adventure": (196, 294), "Fantasy": (330, 392)}
    a, b = rates.get(mood, (220, 330))
    sr = 44100
    t = np.linspace(0, seconds, int(sr*seconds), endpoint=False)
    wave = 0.10*np.sin(2*np.pi*a*t) + 0.06*np.sin(2*np.pi*b*t)
    fade = np.minimum(1, np.minimum(t/2, (seconds-t)/2))
    wave = np.clip(wave*fade, -1, 1)
    pcm = (wave*32767).astype(np.int16)
    import wave as wavemod
    buf = io.BytesIO()
    with wavemod.open(buf, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(pcm.tobytes())
    return buf.getvalue()

def video_merge(uploaded_files):
    temp_dir = tempfile.mkdtemp()
    paths = []
    for i, up in enumerate(uploaded_files):
        src = os.path.join(temp_dir, f"input_{i}.mp4")
        out = os.path.join(temp_dir, f"normalized_{i}.mp4")
        with open(src, "wb") as f: f.write(up.getbuffer())
        run_ffmpeg(["-y","-i",src,"-vf","scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p","-an",out])
        paths.append(out)
    listing = os.path.join(temp_dir, "list.txt")
    with open(listing, "w") as f:
        for p in paths: f.write(f"file '{p}'\n")
    final = os.path.join(temp_dir, "joined.mp4")
    run_ffmpeg(["-y","-f","concat","-safe","0","-i",listing,"-c","copy",final])
    with open(final,"rb") as f: data=f.read()
    return data

def mix_video(video_bytes, voice_bytes=None, music_bytes=None):
    td = tempfile.mkdtemp()
    vp = os.path.join(td,"video.mp4")
    with open(vp,"wb") as f: f.write(video_bytes)
    inputs = ["-y","-i",vp]
    if voice_bytes:
        ap=os.path.join(td,"voice.mp3"); open(ap,"wb").write(voice_bytes); inputs += ["-i",ap]
    if music_bytes:
        mp=os.path.join(td,"music.wav"); open(mp,"wb").write(music_bytes); inputs += ["-stream_loop","-1","-i",mp]
    out=os.path.join(td,"final.mp4")
    if voice_bytes and music_bytes:
        args=inputs+["-filter_complex","[1:a]volume=1.0[v];[2:a]volume=0.18[m];[v][m]amix=inputs=2:duration=first:dropout_transition=2[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-shortest",out]
    elif voice_bytes:
        args=inputs+["-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-shortest",out]
    elif music_bytes:
        args=inputs+["-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-shortest",out]
    else:
        return video_bytes
    run_ffmpeg(args)
    with open(out,"rb") as f: return f.read()

# =========================================================
# SIDEBAR NAVIGATION
# =========================================================
pages = ["Dashboard","AI Story","Character Studio","Scene Studio","Voice Studio","Music Studio","Video Studio","My Projects","My Profile"]
with st.sidebar:
    st.markdown('<div style="padding:8px 4px 22px"><div style="font-size:12px;color:#FF91A2;letter-spacing:2px;font-weight:800">CREATIVE AI PLATFORM</div><div style="font-size:23px;font-weight:800;color:white;margin-top:5px">🎬 Story Studio</div><div style="font-size:12px;color:#D7BAC2">Ruby Edition</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">WORKSPACE</div>', unsafe_allow_html=True)
    page = st.radio("Navigation", pages, index=pages.index(st.session_state.page), label_visibility="collapsed")
    st.session_state.page = page
    st.markdown("---")
    st.markdown(f"**✉️ {st.session_state.auth_user.get('email','User')}**")
    st.markdown(f'<div class="pill">💎 {st.session_state.credits} credits</div>', unsafe_allow_html=True)
    if st.button("Log out", use_container_width=True):
        try: sb.auth.sign_out()
        except Exception: pass
        for k in ["auth_user","access_token","refresh_token"]: st.session_state[k]=None
        st.session_state.credits=0
        st.rerun()

# Top bar
top1, top2 = st.columns([4,1])
with top1:
    st.markdown('<div class="eyebrow">AI POWERED CREATION WORKSPACE</div>', unsafe_allow_html=True)
with top2:
    st.markdown(f'<div style="text-align:right"><span class="pill">● ONLINE &nbsp; {st.session_state.credits} CREDITS</span></div>', unsafe_allow_html=True)

page = st.session_state.page

# =========================================================
# DASHBOARD
# =========================================================
if page == "Dashboard":
    st.markdown("""
    <div class="hero">
      <div class="eyebrow">YOUR CREATIVE COMMAND CENTER</div>
      <h1 style="font-size:38px;margin:10px 0">Bring Your Stories to Life ✨</h1>
      <p class="subtle" style="font-size:15px">Create cinematic cartoon stories with AI — from the first idea to the final video.</p>
      <span class="pill">RUBY RED GLASS STUDIO</span>
    </div>""", unsafe_allow_html=True)
    st.write("")
    c1,c2,c3=st.columns(3)
    c1.metric("Available Credits",st.session_state.credits,"Ready to create")
    c2.metric("Projects This Session",len(st.session_state.projects),"Your workspace")
    c3.metric("Creation Studio","8 Tools","Story to video")
    st.write("")
    st.subheader("✨ Quick Create")
    cards=[
        ("✍️","AI Story Generator","Write an engaging story","AI Story"),
        ("🎭","Character Studio","Design consistent characters","Character Studio"),
        ("🎬","Scene Studio","Build scene-by-scene prompts","Scene Studio"),
        ("🎙️","Hindi Voice Studio","Generate narration audio","Voice Studio"),
        ("🎵","Music Studio","Create background sound bed","Music Studio"),
        ("🎞️","Video Studio","Join clips and add audio","Video Studio")]
    for row in range(0,6,3):
        cols=st.columns(3)
        for col,item in zip(cols,cards[row:row+3]):
            with col:
                st.markdown(f'<div class="glass"><div style="font-size:28px">{item[0]}</div><h3>{item[1]}</h3><p class="subtle">{item[2]}</p></div>',unsafe_allow_html=True)
                if st.button("Open Studio →",key="open_"+item[3],use_container_width=True):
                    st.session_state.page=item[3]; st.rerun()
    st.write("")
    st.subheader("🗂️ Recent Projects")
    if st.session_state.projects:
        for p in st.session_state.projects[:5]:
            with st.expander(f"{p['title']}  ·  {p['kind']}  ·  {p['created']}"):
                st.write(p["content"])
    else: st.info("Your generated stories and prompts will appear here during this session.")

# =========================================================
# AI STORY
# =========================================================
elif page == "AI Story":
    st.title("✍️ AI Story Generator")
    st.caption("Generate an original story for your cartoon video.")
    with st.container(border=True):
        c1,c2=st.columns(2)
        with c1:
            topic=st.text_input("Story topic",placeholder="A brave little dog saves a village")
            language=st.selectbox("Language",["Hindi","English"])
            duration=st.selectbox("Story duration",["1 minute","5 minutes","10 minutes","15 minutes"])
        with c2:
            style=st.selectbox("Visual style",["3D Pixar Style","3D Cartoon","3D Fantasy"])
            audience=st.selectbox("Audience",["Children","Family","All Ages"])
            tone=st.selectbox("Story mood",["Emotional","Adventure","Funny","Mystery","Horror","Inspirational"])
        if st.button("✨ Generate Story · 2 Credits",use_container_width=True):
            if not topic.strip(): st.warning("Please enter a story topic.")
            elif st.session_state.credits < 2: st.error("Not enough credits.")
            else:
                with st.spinner("Creating your story..."):
                    prompt=f"""Write a compelling {duration} {language} story for {audience}. Topic: {topic}. Mood: {tone}. Visual style: {style}. Include a powerful hook in the opening, clear beginning-middle-ending, emotional engagement, narrator narration and character dialogues. Make it ready for a YouTube cartoon video. Do not add production notes."""
                    result=gemini_text(prompt)
                    if result and spend_credits(2):
                        st.session_state.story=result
                        add_project(topic,"Story",result)
                        st.rerun()
    if st.session_state.story:
        st.markdown('<div class="glass">',unsafe_allow_html=True)
        st.subheader("Generated Story")
        st.markdown(st.session_state.story)
        st.download_button("Download Story (.txt)",st.session_state.story,file_name="story.txt")
        st.markdown('</div>',unsafe_allow_html=True)

# =========================================================
# CHARACTER STUDIO
# =========================================================
elif page == "Character Studio":
    st.title("🎭 Character Design Studio")
    st.caption("Generate character descriptions and reusable English image prompts.")
    story_input=st.text_area("Paste your story or describe the characters",value=st.session_state.story, height=180)
    char_style=st.selectbox("Character style",["3D Pixar Style","3D Cartoon","3D Fantasy","2D Cartoon"])
    if st.button("Generate Character Designs · 2 Credits",use_container_width=True):
        if not story_input.strip(): st.warning("Paste a story or character idea first.")
        elif st.session_state.credits<2: st.error("Not enough credits.")
        else:
            with st.spinner("Designing characters..."):
                prompt=f"""Analyze this story and create a character bible. Style: {char_style}. For every character include: name, age range, role, personality, face, hair/fur, body shape, exact clothing/colors, accessories, expressions, and a detailed English image-generation prompt. Keep visual traits consistent. Story: {story_input}"""
                result=gemini_text(prompt)
                if result and spend_credits(2):
                    st.session_state.characters=result
                    add_project("Character Designs","Characters",result); st.rerun()
    if st.session_state.characters:
        st.markdown(st.session_state.characters)
        st.download_button("Download Character Prompts",st.session_state.characters,file_name="character_prompts.txt")

# =========================================================
# SCENE STUDIO
# =========================================================
elif page == "Scene Studio":
    st.title("🎬 Scene-by-Scene Video Production")
    st.caption("Create shot-by-shot prompts with narrator and character dialogue.")
    source=st.text_area("Paste story",value=st.session_state.story,height=160)
    seconds=st.selectbox("Each scene duration",["5 seconds","10 seconds","15 seconds"])
    aspect=st.selectbox("Video format",["16:9 YouTube","9:16 Shorts"])
    visual=st.selectbox("Scene visual style",["3D Pixar Style","3D Cartoon","2D Cartoon","Cinematic Fantasy"])
    if st.button("Generate Scene Prompts · 3 Credits",use_container_width=True):
        if not source.strip(): st.warning("Paste your story first.")
        elif st.session_state.credits<3: st.error("Not enough credits.")
        else:
            with st.spinner("Breaking story into scenes..."):
                prompt=f"""Convert this story into a complete scene-by-scene video production script. Each scene exactly {seconds}. Format {aspect}. Style {visual}. For each scene give: scene number, visual action, character appearance/continuity, detailed English video-generation prompt, camera movement, narrator dialogue, character dialogue, background music mood and sound effects. Keep locations and character designs consistent. Story: {source}"""
                result=gemini_text(prompt)
                if result and spend_credits(3):
                    st.session_state.scenes=result
                    add_project("Scene Production Plan","Scenes",result); st.rerun()
    if st.session_state.scenes:
        st.markdown(st.session_state.scenes)
        st.download_button("Download Scene Plan",st.session_state.scenes,file_name="scene_prompts.txt")

# =========================================================
# VOICE STUDIO
# =========================================================
elif page == "Voice Studio":
    st.title("🎙️ Hindi AI Voice Studio")
    narration=st.text_area("Enter narration text",value=st.session_state.story,height=220)
    voice_choice=st.selectbox("Voice",["Male – Deep Hindi","Female – Hindi"])
    voice_id="hi-IN-MadhurNeural" if voice_choice.startswith("Male") else "hi-IN-SwaraNeural"
    if st.button("Generate Voice · 1 Credit",use_container_width=True):
        if not narration.strip(): st.warning("Enter narration text.")
        elif st.session_state.credits<1: st.error("Not enough credits.")
        else:
            try:
                with st.spinner("Generating voice..."):
                    audio=generate_voice(narration,voice_id)
                    if spend_credits(1):
                        st.audio(audio,format="audio/mp3")
                        st.download_button("Download Hindi Voice",audio,file_name="hindi_voice.mp3",mime="audio/mpeg")
            except Exception as e: st.error(f"Voice generation failed: {e}")

# =========================================================
# MUSIC STUDIO
# =========================================================
elif page == "Music Studio":
    st.title("🎵 Background Music Studio")
    st.caption("Creates a simple synthesized audio bed; it is not a full AI-composed music track.")
    mood=st.selectbox("Music mood",["Horror","Happy","Emotional","Adventure","Fantasy"])
    length=st.slider("Duration (seconds)",15,180,60,15)
    if st.button("Generate Background Audio · 1 Credit",use_container_width=True):
        if st.session_state.credits<1: st.error("Not enough credits.")
        else:
            music=make_music(mood,length)
            if spend_credits(1):
                st.audio(music,format="audio/wav")
                st.download_button("Download Background Audio",music,file_name=f"{mood.lower()}_background.wav",mime="audio/wav")

# =========================================================
# VIDEO STUDIO
# =========================================================
elif page == "Video Studio":
    st.title("🎞️ Video Studio")
    st.caption("Upload video clips, automatically join them, then optionally add narration and background audio.")
    uploads=st.file_uploader("Upload video clips in the order you want them joined",type=["mp4","mov","m4v"],accept_multiple_files=True)
    if st.button("Join Uploaded Clips · 2 Credits",use_container_width=True):
        if not uploads: st.warning("Upload at least one video clip.")
        elif st.session_state.credits<2: st.error("Not enough credits.")
        else:
            try:
                with st.spinner("Normalizing and joining clips to 1080p..."):
                    joined=video_merge(uploads)
                    if spend_credits(2):
                        st.session_state.joined_video=joined
                        st.success("Clips joined successfully.")
            except Exception as e: st.error(f"Video merge failed: {e}")
    joined=st.session_state.get("joined_video")
    if joined:
        st.video(joined)
        st.download_button("Download Joined Video",joined,file_name="joined_video_1080p.mp4",mime="video/mp4")
        st.markdown("---")
        st.subheader("Add Voice + Background Music")
        voice_file=st.file_uploader("Optional narration audio",type=["mp3","wav"],key="mixvoice")
        music_file=st.file_uploader("Optional background music",type=["mp3","wav"],key="mixmusic")
        if st.button("Create Final Video Mix",use_container_width=True):
            try:
                with st.spinner("Mixing audio and video..."):
                    final=mix_video(joined,voice_file.getvalue() if voice_file else None,music_file.getvalue() if music_file else None)
                    st.session_state.final_video=final
                st.success("Final video is ready.")
            except Exception as e: st.error(f"Video mixing failed: {e}")
    if st.session_state.get("final_video"):
        st.video(st.session_state.final_video)
        st.download_button("Download Final Video",st.session_state.final_video,file_name="final_story_video.mp4",mime="video/mp4")

# =========================================================
# PROJECTS / PROFILE
# =========================================================
elif page == "My Projects":
    st.title("🗂️ My Projects")
    st.caption("Projects are stored in this active app session. They are not yet saved permanently to Supabase.")
    if not st.session_state.projects: st.info("No projects created in this session yet.")
    for i,p in enumerate(st.session_state.projects):
        with st.expander(f"{p['title']} · {p['kind']} · {p['created']}"):
            st.write(p["content"])
            st.download_button("Download",p["content"],file_name=f"project_{i+1}.txt",key=f"project_dl_{i}")

elif page == "My Profile":
    st.title("👤 My Profile")
    profile = st.session_state.auth_user or {}
    metadata = profile.get("user_metadata") or {}
    avatar_url = metadata.get("avatar_url") or metadata.get("picture") or metadata.get("photo_url")
    display_name = metadata.get("full_name") or metadata.get("name") or metadata.get("given_name") or "Creator"
    st.markdown('<div class="glass">',unsafe_allow_html=True)
    pcol1, pcol2 = st.columns([1, 4])
    with pcol1:
        if avatar_url:
            st.image(avatar_url, width=112)
        else:
            st.markdown("<div style='font-size:72px;text-align:center'>👤</div>", unsafe_allow_html=True)
    with pcol2:
        st.subheader(display_name)
        st.caption("Google account profile" if avatar_url else "Account profile")
        st.write(profile.get("email", ""))
    st.metric("Available Credits",st.session_state.credits)
    st.write("**Credit usage**")
    st.caption("Story generation: 2 credits · Character designs: 2 · Scene plan: 3 · Voice: 1 · Music: 1 · Video join: 2")
    st.markdown('</div>',unsafe_allow_html=True)

st.markdown("---")
st.markdown('<div style="text-align:center;color:#BFA3AC;font-size:12px">AI 3D Cartoon Story Studio · Ruby Red Glass Edition</div>',unsafe_allow_html=True)
