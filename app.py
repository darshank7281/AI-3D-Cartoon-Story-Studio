import streamlit as st
import os, io, asyncio, tempfile, subprocess, uuid
from urllib.parse import urlparse, urlunparse, parse_qs, urlencode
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
    page_icon="app_favicon.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
:root{--bg:#10050B;--panel:#2A0A17;--panel2:#3A0C20;--red:#F21D55;--red2:#FF456F;--text:#FFF7FA;--muted:#D9BFC8;--line:rgba(255,47,103,.32)}
html,body,[class*="css"]{font-family:Inter,sans-serif}
.stApp{background:radial-gradient(ellipse at 88% 50%,rgba(146,10,49,.22),transparent 38%),radial-gradient(ellipse at 3% 0%,rgba(100,10,39,.26),transparent 36%),linear-gradient(120deg,#0C0308,#18050D 58%,#10040A);color:var(--text)}
[data-testid="stHeader"]{background:rgba(12,3,8,.72)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#230713 0%,#17040D 100%);border-right:1px solid rgba(255,38,94,.48)}
[data-testid="stSidebar"]>div{padding-top:1rem}
[data-testid="stSidebar"] *{color:var(--text)}
.block-container{padding-top:1.25rem;padding-bottom:2.5rem;max-width:1700px}
h1,h2,h3,h4,h5{color:#fff!important;letter-spacing:-.5px}
p,li,label,.stMarkdown,.stCaption{color:#F4E5EA}
.stCaption,small{color:var(--muted)!important}
[data-testid="stMetric"]{background:linear-gradient(145deg,rgba(87,12,39,.76),rgba(35,7,19,.86));border:1px solid var(--line);border-radius:18px;padding:16px;box-shadow:0 12px 35px rgba(0,0,0,.2)}
[data-testid="stMetricLabel"]{color:#E9C8D3!important}[data-testid="stMetricValue"]{color:#fff!important}
.stButton>button,.stDownloadButton>button{background:linear-gradient(110deg,#F31D56,#B90B42)!important;color:#fff!important;border:1px solid rgba(255,111,148,.5)!important;border-radius:14px!important;font-weight:700!important;min-height:43px;box-shadow:0 6px 22px rgba(242,29,85,.22);transition:all .18s ease}
.stButton>button:hover,.stDownloadButton>button:hover{background:linear-gradient(110deg,#FF4777,#D20E4D)!important;transform:translateY(-1px);box-shadow:0 8px 26px rgba(242,29,85,.38)}
[data-testid="stSidebar"] .stButton>button{background:linear-gradient(110deg,rgba(75,24,43,.84),rgba(43,13,27,.92))!important;border:1px solid rgba(255,92,130,.10)!important;text-align:left!important;justify-content:flex-start!important;border-radius:13px!important;min-height:42px;padding-left:18px!important;margin:2px 0!important;box-shadow:none!important}
[data-testid="stSidebar"] .stButton>button[kind="primary"]{background:linear-gradient(110deg,#F3225B,#C40B48)!important;border:1px solid #FF5C8A!important;box-shadow:0 5px 20px rgba(240,24,83,.3)!important}
.stTextInput input,.stTextArea textarea,.stSelectbox div[data-baseweb="select"],.stNumberInput input{background:rgba(25,5,14,.9)!important;color:#fff!important;border:1px solid rgba(255,90,132,.3)!important;border-radius:11px!important}
.stTextInput input::placeholder,.stTextArea textarea::placeholder{color:#BFA3AC!important}
.stRadio label,.stCheckbox label{color:#F8E9ED!important}
div[data-baseweb="tab-list"]{gap:8px}button[data-baseweb="tab"]{color:#EAD5DB!important}button[data-baseweb="tab"][aria-selected="true"]{color:#FF829F!important;border-bottom-color:#F21D55!important}
div[data-testid="stFileUploader"]{background:rgba(48,8,25,.58);border:1px dashed rgba(255,80,125,.42);border-radius:16px;padding:12px}
div[data-testid="stAlert"]{border-radius:14px}hr{border-color:rgba(255,70,116,.22)!important}
.glass{background:linear-gradient(145deg,rgba(105,13,46,.74),rgba(37,6,20,.88));border:1px solid rgba(255,65,112,.48);border-radius:20px;padding:20px;box-shadow:0 14px 42px rgba(0,0,0,.24);backdrop-filter:blur(14px)}
.hero{position:relative;overflow:hidden;background:radial-gradient(circle at 88% 48%,rgba(255,25,90,.42),transparent 30%),radial-gradient(circle at 72% 70%,rgba(177,12,63,.34),transparent 40%),linear-gradient(110deg,rgba(78,7,32,.98),rgba(30,4,16,.98));border:1px solid rgba(255,50,105,.55);border-radius:24px;padding:32px 34px;min-height:285px;box-shadow:0 18px 50px rgba(0,0,0,.32)}
.hero h1{font-size:clamp(32px,3.4vw,54px)!important;line-height:1.08!important;margin:14px 0!important;max-width:760px}
.hero-copy{position:relative;z-index:2;max-width:66%}.hero-mark{position:absolute;right:3%;top:8%;height:84%;width:30%;object-fit:contain;filter:drop-shadow(0 0 22px rgba(255,22,89,.65));opacity:.96}
.eyebrow{color:#FF3B72;font-size:13px;font-weight:800;letter-spacing:1.8px;text-transform:uppercase}.subtle{color:#D9BFC8!important;font-size:13px}
.pill{display:inline-block;padding:7px 13px;border-radius:30px;background:rgba(242,29,85,.18);border:1px solid rgba(255,77,124,.5);color:#FFC6D4;font-size:12px;font-weight:800}
.profile-card{background:linear-gradient(145deg,rgba(100,22,51,.65),rgba(38,9,24,.9));border:1px solid rgba(255,91,133,.23);border-radius:18px;padding:12px;margin:12px 0 18px}
.section-line{display:flex;align-items:center;gap:16px;margin:22px 0 12px}.section-line h3{font-size:23px;margin:0;white-space:nowrap}.section-line span{height:1px;flex:1;background:linear-gradient(90deg,#F21D55,rgba(242,29,85,.08))}
.quick-card{min-height:102px;padding:18px 17px;background:linear-gradient(120deg,rgba(128,14,54,.78),rgba(42,7,23,.92));border:1px solid rgba(255,69,118,.58);border-radius:18px;box-shadow:0 9px 25px rgba(0,0,0,.2)}
.quick-card h4{font-size:17px;margin:0 0 5px}.quick-card p{font-size:12px;margin:0;color:#E5C9D2}
.project-card{background:linear-gradient(110deg,rgba(61,18,37,.82),rgba(31,8,20,.9));border:1px solid rgba(255,91,133,.24);border-radius:18px;padding:18px 20px;margin:8px 0}

.brand-logo{text-align:center;padding:10px 4px 22px;color:#fff}
.brand-mark{width:76px;height:76px;margin:0 auto 10px;border-radius:24px;
background:linear-gradient(145deg,#ff315f,#a40035);display:flex;align-items:center;
justify-content:center;font-size:42px;font-weight:900;box-shadow:0 0 24px #ff174766,
inset 0 1px 8px #ffffff55;border:1px solid #ff7898}
.brand-title{font-size:18px;font-weight:900;letter-spacing:.5px}
.brand-subtitle{font-size:13px;font-weight:800;letter-spacing:2px}
.brand-edition{display:inline-block;margin-top:9px;padding:4px 12px;border-radius:20px;
background:#a50d3d;color:#fff;font-size:10px;font-weight:800;letter-spacing:1px}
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

@st.cache_resource(show_spinner=False)
def get_supabase(namespace, supabase_url, supabase_key):
    """Keep one PKCE-capable Supabase client per browser OAuth session.

    Streamlit reruns the script many times. cache_resource keeps this exact
    client (and its in-memory PKCE verifier) alive across those reruns.
    The namespace comes back in the OAuth redirect URL, so each browser
    session gets its own isolated cached client.
    """
    if not supabase_url or not supabase_key:
        return None
    options = ClientOptions(flow_type="pkce")
    return create_client(supabase_url, supabase_key, options=options)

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

# Keep a stable browser/session identifier through the OAuth redirect.
if "sb_namespace" not in st.session_state:
    st.session_state.sb_namespace = st.query_params.get("sb_session", str(uuid.uuid4()))
st.query_params["sb_session"] = st.session_state.sb_namespace
sb = get_supabase(st.session_state.sb_namespace, SUPABASE_URL, SUPABASE_KEY)


def save_auth_user(user, session):
    metadata = getattr(user, "user_metadata", None) or {}
    st.session_state.auth_user = {
        "id": user.id,
        "email": user.email,
        "user_metadata": metadata,
    }
    if session:
        st.session_state.access_token = session.access_token
        st.session_state.refresh_token = session.refresh_token


def handle_google_callback():
    code = st.query_params.get("code")
    flow_id = st.query_params.get("sb_flow_id")
    if not code or not sb:
        return
    try:
        response = sb.auth.exchange_code_for_session({"auth_code": code}, flow_id=flow_id) if flow_id else sb.auth.exchange_code_for_session({"auth_code": code})
        save_auth_user(response.user, response.session)
        for key in ["code", "state", "sb_flow_id"]:
            if key in st.query_params:
                del st.query_params[key]
        load_credits()
        st.rerun()
    except Exception as e:
        st.error(f"Google Login Failed: {e}")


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

handle_google_callback()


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

def login_screen():
    # Login-only cinematic ambience and compact, consistent controls.
    st.markdown("""
    <style>
    @keyframes rubyDriftA {
      0% { transform: translate3d(-8%, -5%, 0) scale(1); }
      50% { transform: translate3d(10%, 8%, 0) scale(1.12); }
      100% { transform: translate3d(-8%, -5%, 0) scale(1); }
    }
    @keyframes rubyDriftB {
      0% { transform: translate3d(8%, 6%, 0) scale(.95); }
      50% { transform: translate3d(-10%, -7%, 0) scale(1.12); }
      100% { transform: translate3d(8%, 6%, 0) scale(.95); }
    }
    @keyframes rubyShimmer { 0%,100% { opacity:.28; } 50% { opacity:.62; } }
    .stApp:has(.login-shell) {
      background:
        radial-gradient(ellipse at 50% 0%, rgba(113,12,49,.28), transparent 48%),
        linear-gradient(135deg,#090309 0%,#170510 48%,#0b0309 100%) !important;
      overflow:hidden;
    }
    .stApp:has(.login-shell)::before,
    .stApp:has(.login-shell)::after {
      content:""; position:fixed; pointer-events:none; z-index:0;
      width:58vw; height:58vw; max-width:760px; max-height:760px;
      border-radius:50%; filter:blur(78px); opacity:.38;
    }
    .stApp:has(.login-shell)::before {
      left:-18vw; top:12vh;
      background:radial-gradient(circle,rgba(238,18,82,.42),rgba(125,8,48,.12) 42%,transparent 70%);
      animation:rubyDriftA 18s ease-in-out infinite;
    }
    .stApp:has(.login-shell)::after {
      right:-18vw; bottom:-18vh;
      background:radial-gradient(circle,rgba(172,20,93,.38),rgba(72,12,77,.12) 45%,transparent 72%);
      animation:rubyDriftB 22s ease-in-out infinite;
    }
    .login-shell { position:relative; z-index:1; }
    .stApp:has(.login-shell) .hero {
      min-height:0; padding:26px 30px; margin:8px auto 20px;
      max-width:980px; text-align:center;
      background:linear-gradient(115deg,rgba(77,8,34,.78),rgba(25,5,18,.78));
      backdrop-filter:blur(16px);
      box-shadow:0 18px 65px rgba(0,0,0,.32),0 0 45px rgba(242,29,85,.08);
    }
    .stApp:has(.login-shell) .hero h1 { font-size:clamp(27px,3vw,42px)!important; margin:10px 0!important; }
    .stApp:has(.login-shell) .hero .subtle { font-size:14px!important; }
    .stApp:has(.login-shell) [data-testid="stVerticalBlock"] { gap:.65rem; }
    .stApp:has(.login-shell) .stButton>button,
    .stApp:has(.login-shell) .stLinkButton a,
    .stApp:has(.login-shell) [data-testid="stFormSubmitButton"] button {
      min-height:38px!important; height:38px!important; padding:0 18px!important;
      border-radius:10px!important; font-size:13px!important; font-weight:700!important;
      letter-spacing:.1px; box-shadow:0 5px 18px rgba(242,29,85,.18)!important;
    }
    .stApp:has(.login-shell) .stTextInput input { min-height:42px; }
    .stApp:has(.login-shell) div[data-baseweb="tab-list"] { justify-content:center; margin:8px 0 12px; }
    .login-shell .glass-login {
      max-width:560px; margin:0 auto; padding:22px 26px;
      border:1px solid rgba(255,74,125,.27); border-radius:20px;
      background:rgba(25,5,16,.72); backdrop-filter:blur(18px);
      box-shadow:0 18px 55px rgba(0,0,0,.3);
    }
    @media (prefers-reduced-motion: reduce) {
      .stApp:has(.login-shell)::before,.stApp:has(.login-shell)::after { animation:none!important; }
    }
    </style>
    <div class="login-shell"></div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="hero"><div class="eyebrow">WELCOME TO YOUR CREATIVE SPACE</div><h1>AI 3D Cartoon Story Studio</h1><p class="subtle">Create stories, characters, scenes, voiceovers and finished videos.</p></div>', unsafe_allow_html=True)
    if not sb:
        st.error("Supabase connection missing. Check SUPABASE_URL and SUPABASE_KEY in Streamlit Secrets.")
        return

    # Keep the Google action compact and centered rather than full width.
    g_left, g_center, g_right = st.columns([1, 1.25, 1])
    with g_center:
        google_clicked = st.button("Continue with Google", use_container_width=True, key="google_login_compact")
    if google_clicked:
        try:
            base_callback = "https://ai-3d-cartoon-story-studio-krkkof2f2ee4tkub2x7thr.streamlit.app/"
            callback_parts = urlparse(base_callback)
            callback_query = parse_qs(callback_parts.query)
            callback_query["sb_session"] = [st.session_state.sb_namespace]
            callback_url = urlunparse(callback_parts._replace(
                query=urlencode(callback_query, doseq=True)
            ))
            result = sb.auth.sign_in_with_oauth({
                "provider": "google",
                "options": {"redirect_to": callback_url}
            })
            oauth_url = result.url
            flow_id = getattr(result, "flow_id", None)
            if flow_id:
                parsed = urlparse(oauth_url)
                query = parse_qs(parsed.query)
                redirect_to = query.get("redirect_to", [callback_url])[0]
                target = urlparse(redirect_to)
                target_q = parse_qs(target.query)
                target_q["sb_session"] = [st.session_state.sb_namespace]
                target_q["sb_flow_id"] = [str(flow_id)]
                redirect_to = urlunparse(target._replace(query=urlencode(target_q, doseq=True)))
                query["redirect_to"] = [redirect_to]
                oauth_url = urlunparse(parsed._replace(query=urlencode(query, doseq=True)))
            st.session_state.oauth_url = oauth_url
        except Exception as e:
            st.error(f"Google Login Failed: {e}")

    if st.session_state.get("oauth_url"):
        _, link_col, _ = st.columns([1, 1.25, 1])
        with link_col:
            st.link_button("Continue to Google", st.session_state.oauth_url, use_container_width=True)

    st.markdown('<div style="text-align:center;color:#D9BFC8;font-size:11px;font-weight:700;letter-spacing:1.5px;margin:16px 0 8px">OR CONTINUE WITH EMAIL</div>', unsafe_allow_html=True)
    _, form_col, _ = st.columns([1, 1.55, 1])
    with form_col:
        tab1, tab2 = st.tabs(["Login", "Create account"])
        with tab1:
            with st.form("login_form"):
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                _, submit_col, _ = st.columns([1, 1.2, 1])
                with submit_col:
                    submitted = st.form_submit_button("Login", use_container_width=True)
            if submitted:
                try:
                    res = sb.auth.sign_in_with_password({"email": email, "password": password})
                    save_auth_user(res.user, res.session)
                    load_credits()
                    st.rerun()
                except Exception as e:
                    st.error(f"Login failed: {e}")
        with tab2:
            with st.form("signup_form"):
                email2 = st.text_input("Email address")
                password2 = st.text_input("Password", type="password")
                _, submit_col2, _ = st.columns([1, 1.2, 1])
                with submit_col2:
                    submitted2 = st.form_submit_button("Create account", use_container_width=True)
            if submitted2:
                try:
                    res = sb.auth.sign_up({"email": email2, "password": password2})
                    if res.session:
                        save_auth_user(res.user, res.session)
                        load_credits()
                        st.success("Account created.")
                        st.rerun()
                    else:
                        st.success("Account created. Check your email for confirmation, then login.")
                except Exception as e:
                    st.error(f"Signup failed: {e}")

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
    logo_path = os.path.join(os.path.dirname(__file__), "app_logo.png")
    if os.path.exists(logo_path):
        st.image(logo_path, use_container_width=True)
    else:
        st.markdown(
            '<div class="brand-logo"><div class="brand-mark">▶</div>'
            '<div class="brand-title">AI 3D CARTOON</div>'
            '<div class="brand-subtitle">STORY STUDIO</div>'
            '<div class="brand-edition">RUBY EDITION</div></div>',
            unsafe_allow_html=True
        )
    sidebar_profile = st.session_state.auth_user or {}
    sidebar_metadata = sidebar_profile.get("user_metadata") or {}
    sidebar_avatar = sidebar_metadata.get("avatar_url") or sidebar_metadata.get("picture") or sidebar_metadata.get("photo_url")
    sidebar_name = sidebar_metadata.get("full_name") or sidebar_metadata.get("name") or sidebar_metadata.get("given_name") or "Creator"
    st.markdown('<div class="profile-card">', unsafe_allow_html=True)
    pcol, ncol = st.columns([1, 2.5])
    with pcol:
        if sidebar_avatar:
            st.image(sidebar_avatar, width=54)
        else:
            st.markdown('<div style="width:50px;height:50px;border-radius:50%;background:#8F2945;display:flex;align-items:center;justify-content:center;font-weight:800;color:white">C</div>', unsafe_allow_html=True)
    with ncol:
        st.markdown(f'<div style="font-weight:800;padding-top:5px">{sidebar_name}</div><span class="pill">Google Account</span>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<div class="eyebrow" style="padding:2px 8px 8px">WORKSPACE</div>', unsafe_allow_html=True)
    for nav_page in pages:
        if st.button(nav_page, key="nav_" + nav_page.replace(" ", "_"), use_container_width=True,
                     type="primary" if st.session_state.page == nav_page else "secondary"):
            st.session_state.page = nav_page
            st.rerun()
    st.markdown('<div style="height:1px;background:rgba(255,80,125,.25);margin:14px 4px"></div>', unsafe_allow_html=True)
    st.markdown(f'<div style="text-align:center;padding:8px"><span class="pill">{st.session_state.credits} Credits</span></div>', unsafe_allow_html=True)
    if st.button("Log out", use_container_width=True):
        try: sb.auth.sign_out()
        except Exception: pass
        for k in ["auth_user","access_token","refresh_token"]: st.session_state[k]=None
        st.session_state.credits=0
        st.session_state.sb_namespace = str(uuid.uuid4())
        st.query_params.clear()
        st.query_params["sb_session"] = st.session_state.sb_namespace
        st.rerun()

# Compact top line, like the reference dashboard.
top1, top2 = st.columns([4,1])
with top1:
    st.markdown('<div class="eyebrow" style="padding:8px 2px">AI POWERED CREATION WORKSPACE</div>', unsafe_allow_html=True)
with top2:
    st.markdown(f'<div style="text-align:right;padding-top:3px"><span class="pill">● ONLINE &nbsp; · &nbsp; {st.session_state.credits} CREDITS</span></div>', unsafe_allow_html=True)

page = st.session_state.page

# =========================================================
# DASHBOARD
# =========================================================
if page == "Dashboard":
    st.markdown(f"""
    <div class="hero">
      <div class="hero-copy">
        <div class="eyebrow">YOUR CREATIVE COMMAND CENTER</div>
        <h1>Bring Your Stories to Life</h1>
        <p class="subtle" style="font-size:17px;line-height:1.55">Create cinematic cartoon stories with AI —<br>from the first idea to the final video.</p>
        <span class="pill">RUBY RED GLASS STUDIO</span>
      </div>
      <img class="hero-mark" src="app_logo_mark.png" />
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-line"><h3>Quick Create</h3><span></span><small>Choose a Studio to get started</small></div>', unsafe_allow_html=True)
    quick_tools = [
        ("AI Story Generator", "Write an engaging story", "AI Story"),
        ("Character Studio", "Design consistent characters", "Character Studio"),
        ("Scene Studio", "Build scene-by-scene prompts", "Scene Studio"),
        ("Hindi Voice Studio", "Generate narration audio", "Voice Studio"),
        ("Music Studio", "Create background sound bed", "Music Studio"),
        ("Video Studio", "Join clips and add audio", "Video Studio"),
    ]
    for row in range(0, len(quick_tools), 3):
        cols = st.columns(3, gap="medium")
        for col, item in zip(cols, quick_tools[row:row+3]):
            with col:
                st.markdown(f'<div class="quick-card"><h4>{item[0]}</h4><p>{item[1]}</p></div>', unsafe_allow_html=True)
                if st.button("Open Studio  →", key="open_" + item[2], use_container_width=True):
                    st.session_state.page = item[2]
                    st.rerun()

    st.markdown('<div class="section-line"><h3>Recent Projects</h3><span></span></div>', unsafe_allow_html=True)
    if st.session_state.projects:
        for p in st.session_state.projects[:5]:
            st.markdown('<div class="project-card">', unsafe_allow_html=True)
            st.markdown(f"**{p['title']}**  ·  {p['kind']}  ")
            st.caption(p['created'])
            st.write(p["content"][:500] + ("..." if len(p["content"]) > 500 else ""))
            st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="project-card"><span style="color:#F4E5EA">Your generated stories and prompts will appear here during this session.</span></div>', unsafe_allow_html=True)

# =========================================================
# AI STORY
# =========================================================
elif page == "AI Story":
    st.title(" AI Story Generator")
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
        if st.button(" Generate Story · 2 Credits",use_container_width=True):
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
    st.title(" Character Design Studio")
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
    st.title(" Scene-by-Scene Video Production")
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
    st.title(" Hindi AI Voice Studio")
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
    st.title(" Background Music Studio")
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
    st.title(" Video Studio")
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
    st.title(" My Projects")
    st.caption("Projects are stored in this active app session. They are not yet saved permanently to Supabase.")
    if not st.session_state.projects: st.info("No projects created in this session yet.")
    for i,p in enumerate(st.session_state.projects):
        with st.expander(f"{p['title']} · {p['kind']} · {p['created']}"):
            st.write(p["content"])
            st.download_button("Download",p["content"],file_name=f"project_{i+1}.txt",key=f"project_dl_{i}")

elif page == "My Profile":
    st.title(" My Profile")
    profile = st.session_state.auth_user or {}
    metadata = profile.get("user_metadata") or {}
    avatar_url = metadata.get("avatar_url") or metadata.get("picture") or metadata.get("photo_url")
    display_name = metadata.get("full_name") or metadata.get("name") or metadata.get("given_name") or "Creator"
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    profile_col1, profile_col2 = st.columns([1, 4])
    with profile_col1:
        if avatar_url:
            st.image(avatar_url, width=100)
        else:
            st.markdown("<div style='font-size:64px;text-align:center'></div>", unsafe_allow_html=True)
    with profile_col2:
        st.subheader(display_name)
        st.caption("Google account profile" if avatar_url else "Account profile")
        st.write(profile.get("email", ""))
    st.metric("Available Credits", st.session_state.credits)
    st.write("**Credit usage**")
    st.caption("Story generation: 2 credits · Character designs: 2 · Scene plan: 3 · Voice: 1 · Music: 1 · Video join: 2")
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("---")
st.markdown('<div style="text-align:center;color:#BFA3AC;font-size:12px">AI 3D Cartoon Story Studio · Ruby Red Glass Edition</div>',unsafe_allow_html=True)
