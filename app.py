
import streamlit as st
import os, io, asyncio, tempfile, subprocess, sqlite3
import urllib.parse
import uuid
from datetime import datetime
import numpy as np
import edge_tts
import imageio_ffmpeg
from google import genai
from supabase import create_client
from supabase.client import ClientOptions

# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="Story Studio | AI Creative Workspace",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# PREMIUM RUBY RED UI
# =====================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

:root {
    --bg:#10070D;
    --panel:#1D1018;
    --panel2:#28121E;
    --red:#E63959;
    --red2:#FF7185;
    --white:#FFF7F8;
    --muted:#C7AEB7;
    --border:rgba(255,113,133,.18);
}

html,body,[class*="css"] {
    font-family:'Inter',sans-serif!important;
}

.stApp {
    background:
    radial-gradient(ellipse at 10% 0%,rgba(230,57,89,.16),transparent 35%),
    radial-gradient(ellipse at 95% 20%,rgba(170,30,70,.12),transparent 35%),
    linear-gradient(135deg,#10070D,#180B13 55%,#10070D);
    color:var(--white);
}

[data-testid="stHeader"] {
    background:rgba(16,7,13,.85);
}

[data-testid="stSidebar"] {
    background:linear-gradient(180deg,#21101A,#130910);
    border-right:1px solid var(--border);
}

[data-testid="stSidebar"] * {
    color:var(--white);
}

.block-container {
    max-width:1500px;
    padding-top:2rem;
    padding-bottom:4rem;
}

h1,h2,h3,h4 {
    color:#FFFFFF!important;
    font-weight:800!important;
    letter-spacing:-.6px;
}

p,label,li,.stMarkdown {
    color:#F3E7EB;
}

small,.stCaption {
    color:var(--muted)!important;
}

.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background:#160B12!important;
    color:#FFFFFF!important;
    border:1px solid rgba(255,113,133,.25)!important;
    border-radius:12px!important;
    min-height:44px;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color:#B99DA7!important;
}

div[data-baseweb="select"]>div {
    background:#160B12!important;
    color:#FFFFFF!important;
    border:1px solid rgba(255,113,133,.25)!important;
    border-radius:12px!important;
}

div[data-testid="stMetric"] {
    background:linear-gradient(145deg,#321725,#1C0E17);
    border:1px solid var(--border);
    border-radius:18px;
    padding:20px;
    box-shadow:0 10px 30px rgba(0,0,0,.20);
}

div[data-testid="stMetricLabel"] {
    color:#DCC3CC!important;
}

div[data-testid="stMetricValue"] {
    color:#FFFFFF!important;
    font-weight:800;
}

.stButton>button,
.stDownloadButton>button,
.stFormSubmitButton>button,
.stLinkButton>a {
    background:linear-gradient(135deg,#E63959,#B91F43)!important;
    color:#FFFFFF!important;
    border:1px solid rgba(255,150,165,.30)!important;
    border-radius:12px!important;
    font-weight:700!important;
    min-height:44px;
    transition:all .2s ease;
}

.stButton>button:hover,
.stDownloadButton>button:hover {
    background:linear-gradient(135deg,#FF7185,#D52C50)!important;
    transform:translateY(-2px);
    box-shadow:0 8px 25px rgba(230,57,89,.25);
}

button[data-baseweb="tab"] {
    color:#EBD7DE!important;
    font-weight:700!important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color:#FF8295!important;
}

div[data-testid="stFileUploader"] {
    background:rgba(40,15,27,.65);
    border:1px dashed rgba(255,113,133,.4);
    border-radius:16px;
    padding:15px;
}

div[data-testid="stAlert"] {
    border-radius:14px;
}

hr {
    border-color:rgba(255,113,133,.16)!important;
}

div[data-testid="stExpander"] {
    background:rgba(35,15,25,.75);
    border:1px solid var(--border);
    border-radius:14px;
}

.hero {
    padding:36px;
    border-radius:25px;
    background:
    radial-gradient(circle at 90% 10%,rgba(255,113,133,.24),transparent 35%),
    linear-gradient(120deg,#401629,#21101B 75%);
    border:1px solid rgba(255,113,133,.25);
    box-shadow:0 20px 50px rgba(0,0,0,.22);
    margin-bottom:24px;
}

.hero h1 {
    font-size:38px!important;
    margin:10px 0!important;
}

.eyebrow {
    color:#FF91A2;
    font-size:11px;
    font-weight:900;
    letter-spacing:2.5px;
    text-transform:uppercase;
}

.muted {
    color:#D4BBC4!important;
    font-size:14px;
}

.glass-card {
    background:linear-gradient(145deg,rgba(66,26,43,.82),rgba(28,13,22,.90));
    border:1px solid rgba(255,113,133,.20);
    border-radius:20px;
    padding:23px;
    min-height:170px;
    box-shadow:0 12px 32px rgba(0,0,0,.18);
    transition:.2s ease;
}

.glass-card:hover {
    border-color:rgba(255,113,133,.55);
    transform:translateY(-3px);
}

.card-icon {
    font-size:30px;
    margin-bottom:12px;
}

.card-title {
    font-size:17px;
    color:white;
    font-weight:800;
    margin-bottom:7px;
}

.card-description {
    color:#D4BBC4;
    font-size:13px;
    line-height:1.6;
}

.pill {
    display:inline-block;
    padding:7px 13px;
    background:rgba(230,57,89,.16);
    color:#FFC1CC;
    border:1px solid rgba(255,113,133,.30);
    border-radius:30px;
    font-size:11px;
    font-weight:800;
}

.section-heading {
    font-size:21px;
    font-weight:800;
    color:white;
    margin:26px 0 15px;
}

.sidebar-brand {
    padding:12px 5px 25px;
}

.sidebar-brand .brand-name {
    font-size:22px;
    font-weight:900;
    color:white;
}

.sidebar-brand .brand-sub {
    color:#D2AEBB;
    font-size:12px;
    margin-top:5px;
}

[data-testid="stRadio"] label {
    color:#F6E8ED!important;
    font-weight:600;
}

[data-testid="stRadio"]>div {
    gap:7px;
}

[data-testid="stRadio"] label:hover {
    color:#FF91A2!important;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# SECRETS
# =====================================================
def secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return os.getenv(name, default)

GEMINI_API_KEY = secret("GEMINI_API_KEY")
GEMINI_MODEL = secret("GEMINI_MODEL", "gemini-3.5-flash-lite")
SUPABASE_URL = secret("SUPABASE_URL")
SUPABASE_KEY = secret("SUPABASE_KEY")

STREAMLIT_APP_URL = (
    "https://ai-3d-cartoon-story-studio-krkkof2f2ee4tkub2x7thr.streamlit.app/"
)

# =====================================================
# PERSISTENT SUPABASE AUTH STORAGE
# =====================================================
AUTH_DB_PATH = "/tmp/story_studio_auth.sqlite3"

def init_auth_database():
    with sqlite3.connect(AUTH_DB_PATH, timeout=20) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS auth_storage (
                storage_key TEXT PRIMARY KEY,
                storage_value TEXT NOT NULL
            )
        """)
        conn.commit()

class SQLiteAuthStorage:
    """
    Stores Supabase PKCE verifier data outside Streamlit
    Session State so it survives the OAuth redirect.
    """

    def get_item(self, key):
        init_auth_database()

        with sqlite3.connect(AUTH_DB_PATH, timeout=20) as conn:
            row = conn.execute(
                "SELECT storage_value FROM auth_storage WHERE storage_key=?",
                (key,)
            ).fetchone()

        return row[0] if row else None

    def set_item(self, key, value):
        init_auth_database()

        with sqlite3.connect(AUTH_DB_PATH, timeout=20) as conn:
            conn.execute("""
                INSERT INTO auth_storage(storage_key, storage_value)
                VALUES(?,?)
                ON CONFLICT(storage_key)
                DO UPDATE SET storage_value=excluded.storage_value
            """, (key, value))
            conn.commit()

    def remove_item(self, key):
        init_auth_database()

        with sqlite3.connect(AUTH_DB_PATH, timeout=20) as conn:
            conn.execute(
                "DELETE FROM auth_storage WHERE storage_key=?",
                (key,)
            )
            conn.commit()

# =====================================================
# SUPABASE CONNECTION
# =====================================================
def get_supabase(storage_key):
    if not SUPABASE_URL or not SUPABASE_KEY:
        return None

    options = ClientOptions(
        flow_type="pkce",
        storage=SQLiteAuthStorage(),
        storage_key=storage_key
    )

    return create_client(
        SUPABASE_URL,
        SUPABASE_KEY,
        options=options
    )

def get_gemini():
    if not GEMINI_API_KEY:
        return None
    return genai.Client(api_key=GEMINI_API_KEY)

# =====================================================
# SESSION STATE
# =====================================================
defaults = {
    "auth_user": None,
    "access_token": None,
    "refresh_token": None,
    "credits": 0,
    "projects": [],
    "page": "Dashboard",
    "story": "",
    "characters": "",
    "scenes": "",
    "joined_video": None,
    "final_video": None,
    "last_voice": None,
    "last_music": None,
    "oauth_url": None,
    "oauth_flow_id": None,
    "supabase_storage_key": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# Read OAuth storage key from callback URL.
callback_storage_key = st.query_params.get("sb_storage_key")

if callback_storage_key:
    st.session_state.supabase_storage_key = callback_storage_key

if not st.session_state.supabase_storage_key:
    st.session_state.supabase_storage_key = uuid.uuid4().hex

# Create Supabase client using the same storage key.
sb = get_supabase(st.session_state.supabase_storage_key)

# =====================================================
# AUTH AND CREDITS
# =====================================================
def restore_session():
    if sb and st.session_state.access_token and st.session_state.refresh_token:
        try:
            sb.auth.set_session(
                st.session_state.access_token,
                st.session_state.refresh_token
            )
        except Exception:
            pass

def load_credits():
    restore_session()

    if not sb or not st.session_state.auth_user:
        return

    try:
        result = sb.table("profiles").select("credits").eq(
            "user_id", st.session_state.auth_user["id"]
        ).single().execute()

        st.session_state.credits = result.data.get("credits", 0)

    except Exception:
        pass

def spend_credits(amount):
    restore_session()

    if not sb or not st.session_state.auth_user:
        st.error("Please login first.")
        return False

    try:
        result = sb.rpc(
            "spend_credits",
            {"amount": int(amount)}
        ).execute()

        st.session_state.credits = result.data
        return True

    except Exception as e:
        st.error(f"Credit deduction failed: {e}")
        load_credits()
        return False

def save_user_session(user, session):
    metadata = getattr(user, "user_metadata", None) or {}

    st.session_state.auth_user = {
        "id": user.id,
        "email": user.email,
        "user_metadata": metadata
    }

    st.session_state.access_token = session.access_token
    st.session_state.refresh_token = session.refresh_token

# =====================================================
# OAUTH URL HELPERS
# =====================================================
def build_callback_url(storage_key, flow_id=None):
    params = {
        "sb_storage_key": storage_key
    }

    if flow_id:
        params["sb_flow_id"] = str(flow_id)

    return STREAMLIT_APP_URL + "?" + urllib.parse.urlencode(params)

def update_oauth_redirect(oauth_url, callback_url):
    """
    Changes the nested redirect_to URL returned by Supabase
    so the callback receives the storage key and flow ID.
    """

    parsed = urllib.parse.urlparse(oauth_url)
    query = urllib.parse.parse_qs(parsed.query)

    query["redirect_to"] = [callback_url]

    new_query = urllib.parse.urlencode(
        query,
        doseq=True
    )

    return urllib.parse.urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        new_query,
        parsed.fragment
    ))

# =====================================================
# LOGIN SCREEN
# =====================================================
def login_screen():
    st.markdown("""
    <div class="hero">
        <div class="eyebrow">YOUR CREATIVE WORKSPACE</div>
        <h1>AI Story Studio 🎬</h1>
        <p class="muted">
            Create stories, characters, scenes, voiceovers and videos in one place.
        </p>
        <span class="pill">PREMIUM CREATOR EDITION</span>
    </div>
    """, unsafe_allow_html=True)

    if not sb:
        st.error("Supabase connection missing. Check your Streamlit Secrets.")
        return

    left, center, right = st.columns([1, 1.5, 1])

    with center:
        st.markdown(
            '<div class="section-heading">Welcome back</div>',
            unsafe_allow_html=True
        )

        # GOOGLE LOGIN
        if st.button(
            "🌐 Continue with Google",
            use_container_width=True,
            key="google_login"
        ):
            try:
                # A fresh storage key for every OAuth flow.
                storage_key = uuid.uuid4().hex

                st.session_state.supabase_storage_key = storage_key

                oauth_client = get_supabase(storage_key)

                oauth_res = oauth_client.auth.sign_in_with_oauth({
                    "provider": "google",
                    "options": {
                        "redirect_to": STREAMLIT_APP_URL
                    }
                })

                flow_id = getattr(oauth_res, "flow_id", None)

                st.session_state.oauth_flow_id = flow_id

                callback_url = build_callback_url(
                    storage_key,
                    flow_id
                )

                st.session_state.oauth_url = update_oauth_redirect(
                    oauth_res.url,
                    callback_url
                )

                st.rerun()

            except Exception as e:
                st.error(f"Google Login Error: {e}")

        if st.session_state.oauth_url:
            st.link_button(
                "Continue to Google Account →",
                st.session_state.oauth_url,
                use_container_width=True
            )

        st.markdown("---")
        st.markdown("##### Or login using email")

        tab1, tab2 = st.tabs(["Login", "Create Account"])

        with tab1:
            with st.form("login_form"):
                email = st.text_input("Email address")
                password = st.text_input("Password", type="password")

                submit = st.form_submit_button(
                    "Login to Studio",
                    use_container_width=True
                )

            if submit:
                try:
                    res = sb.auth.sign_in_with_password({
                        "email": email,
                        "password": password
                    })

                    save_user_session(res.user, res.session)
                    load_credits()
                    st.rerun()

                except Exception as e:
                    st.error(f"Login failed: {e}")

        with tab2:
            with st.form("signup_form"):
                email2 = st.text_input(
                    "Email address",
                    key="signup_email"
                )

                password2 = st.text_input(
                    "Password",
                    type="password",
                    key="signup_password"
                )

                submit2 = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

            if submit2:
                try:
                    res = sb.auth.sign_up({
                        "email": email2,
                        "password": password2
                    })

                    if res.session:
                        save_user_session(res.user, res.session)
                        load_credits()
                        st.rerun()
                    else:
                        st.success(
                            "Account created. Confirm your email, then login."
                        )

                except Exception as e:
                    st.error(f"Signup failed: {e}")

# =====================================================
# GOOGLE OAUTH CALLBACK
# =====================================================
google_code = st.query_params.get("code")
oauth_error = (
    st.query_params.get("error_description")
    or st.query_params.get("error")
)

if oauth_error:
    st.error(f"Google Login Error: {oauth_error}")
    st.session_state.oauth_url = None
    st.query_params.clear()

elif google_code and sb and not st.session_state.auth_user:
    try:
        flow_id = st.query_params.get("sb_flow_id")

        if flow_id:
            try:
                oauth_result = sb.auth.exchange_code_for_session(
                    {"auth_code": google_code},
                    flow_id=flow_id
                )
            except TypeError:
                oauth_result = sb.auth.exchange_code_for_session({
                    "auth_code": google_code
                })
        else:
            oauth_result = sb.auth.exchange_code_for_session({
                "auth_code": google_code
            })

        save_user_session(
            oauth_result.user,
            oauth_result.session
        )

        st.session_state.oauth_url = None
        st.session_state.oauth_flow_id = None

        st.query_params.clear()

        load_credits()
        st.rerun()

    except Exception as e:
        st.session_state.oauth_url = None
        st.error(f"Google Login Failed: {e}")

        st.info(
            "Please start Google Login again. "
            "The previous authorization code may have expired."
        )

        st.query_params.clear()

if not st.session_state.auth_user:
    login_screen()
    st.stop()

load_credits()

# =====================================================
# COMMON HELPERS
# =====================================================
def add_project(title, kind, content):
    st.session_state.projects.insert(0, {
        "title": title,
        "kind": kind,
        "created": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        "content": content
    })

def gemini_text(prompt):
    client = get_gemini()

    if not client:
        st.error("GEMINI_API_KEY missing in Streamlit Secrets.")
        return None

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )
        return response.text

    except Exception as e:
        st.error(f"Gemini error: {e}")
        return None

def run_ffmpeg(args):
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

    result = subprocess.run(
        [ffmpeg] + args,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr[-2500:])

    return result

def generate_voice(text, voice):
    async def make(path):
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(path)

    tmp = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".mp3"
    )
    tmp.close()

    try:
        asyncio.run(make(tmp.name))

        with open(tmp.name, "rb") as f:
            return f.read()

    finally:
        if os.path.exists(tmp.name):
            os.unlink(tmp.name)

def make_music(mood, seconds=60):
    rates = {
        "Horror": (110, 55),
        "Happy": (440, 554),
        "Emotional": (220, 277),
        "Adventure": (196, 294),
        "Fantasy": (330, 392)
    }

    a, b = rates.get(mood, (220, 330))
    sr = 44100

    t = np.linspace(
        0,
        seconds,
        int(sr * seconds),
        endpoint=False
    )

    wave_data = (
        0.10 * np.sin(2 * np.pi * a * t)
        + 0.06 * np.sin(2 * np.pi * b * t)
    )

    fade = np.minimum(
        1,
        np.minimum(t / 2, (seconds - t) / 2)
    )

    wave_data = np.clip(wave_data * fade, -1, 1)
    pcm = (wave_data * 32767).astype(np.int16)

    import wave as wavemod

    buf = io.BytesIO()

    with wavemod.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    return buf.getvalue()

def video_merge(uploaded_files):
    temp_dir = tempfile.mkdtemp()
    paths = []

    for i, up in enumerate(uploaded_files):
        src = os.path.join(temp_dir, f"input_{i}.mp4")
        out = os.path.join(temp_dir, f"normalized_{i}.mp4")

        with open(src, "wb") as f:
            f.write(up.getbuffer())

        run_ffmpeg([
            "-y", "-i", src,
            "-vf",
            "scale=1920:1080:force_original_aspect_ratio=decrease,"
            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-pix_fmt", "yuv420p",
            "-an", out
        ])

        paths.append(out)

    listing = os.path.join(temp_dir, "list.txt")

    with open(listing, "w") as f:
        for path in paths:
            f.write(f"file '{path}'\n")

    final = os.path.join(temp_dir, "joined.mp4")

    run_ffmpeg([
        "-y", "-f", "concat", "-safe", "0",
        "-i", listing, "-c", "copy", final
    ])

    with open(final, "rb") as f:
        return f.read()

def mix_video(video_bytes, voice_bytes=None, music_bytes=None):
    td = tempfile.mkdtemp()
    vp = os.path.join(td, "video.mp4")

    with open(vp, "wb") as f:
        f.write(video_bytes)

    inputs = ["-y", "-i", vp]

    if voice_bytes:
        ap = os.path.join(td, "voice.mp3")

        with open(ap, "wb") as f:
            f.write(voice_bytes)

        inputs += ["-i", ap]

    if music_bytes:
        mp = os.path.join(td, "music.wav")

        with open(mp, "wb") as f:
            f.write(music_bytes)

        inputs += ["-stream_loop", "-1", "-i", mp]

    out = os.path.join(td, "final.mp4")

    if voice_bytes and music_bytes:
        args = inputs + [
            "-filter_complex",
            "[1:a]volume=1.0[v];[2:a]volume=0.18[m];"
            "[v][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
            "-map", "0:v", "-map", "[a]",
            "-c:v", "copy", "-c:a", "aac", "-shortest", out
        ]

    elif voice_bytes:
        args = inputs + [
            "-map", "0:v", "-map", "1:a",
            "-c:v", "copy", "-c:a", "aac", "-shortest", out
        ]

    elif music_bytes:
        args = inputs + [
            "-map", "0:v", "-map", "1:a",
            "-c:v", "copy", "-c:a", "aac", "-shortest", out
        ]

    else:
        return video_bytes

    run_ffmpeg(args)

    with open(out, "rb") as f:
        return f.read()

# =====================================================
# USER PROFILE DATA
# =====================================================
user = st.session_state.auth_user
metadata = user.get("user_metadata", {}) or {}

avatar_url = (
    metadata.get("avatar_url")
    or metadata.get("picture")
)

display_name = (
    metadata.get("full_name")
    or metadata.get("name")
    or metadata.get("given_name")
    or "Creator"
)

# =====================================================
# NAVIGATION
# =====================================================
pages = [
    "Dashboard",
    "AI Story",
    "Character Studio",
    "Scene Studio",
    "Voice Studio",
    "Music Studio",
    "Video Studio",
    "My Projects",
    "My Profile"
]

icons = {
    "Dashboard": "⌂",
    "AI Story": "✍",
    "Character Studio": "🎭",
    "Scene Studio": "🎬",
    "Voice Studio": "🎙",
    "Music Studio": "♫",
    "Video Studio": "▶",
    "My Projects": "▤",
    "My Profile": "◉"
}

with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="eyebrow">CREATIVE AI PLATFORM</div>
        <div class="brand-name">🎬 Story Studio</div>
        <div class="brand-sub">Premium Creator Workspace</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="eyebrow">MAIN MENU</div>',
        unsafe_allow_html=True
    )

    page = st.radio(
        "Navigation",
        pages,
        index=pages.index(st.session_state.page),
        format_func=lambda x: f"{icons[x]}   {x}",
        label_visibility="collapsed"
    )

    st.session_state.page = page

    st.markdown("---")
    st.markdown(
        '<div class="eyebrow">YOUR ACCOUNT</div>',
        unsafe_allow_html=True
    )

    if avatar_url:
        st.image(avatar_url, width=65)
    else:
        st.markdown("### 👤")

    st.write(display_name)

    st.markdown(
        f'<div class="pill">💎 {st.session_state.credits} CREDITS AVAILABLE</div>',
        unsafe_allow_html=True
    )

    st.write("")

    if st.button("↪ Log out", use_container_width=True):
        try:
            restore_session()
            sb.auth.sign_out()
        except Exception:
            pass

        for key in [
            "auth_user",
            "access_token",
            "refresh_token",
            "oauth_url",
            "oauth_flow_id"
        ]:
            st.session_state[key] = None

        st.session_state.credits = 0
        st.rerun()

# =====================================================
# TOP BAR
# =====================================================
top_left, top_right = st.columns([3, 1])

with top_left:
    st.markdown(
        '<div class="eyebrow">AI POWERED CREATION WORKSPACE</div>',
        unsafe_allow_html=True
    )

with top_right:
    st.markdown(
        f'<div style="text-align:right"><span class="pill">● ONLINE &nbsp; {st.session_state.credits} CREDITS</span></div>',
        unsafe_allow_html=True
    )

page = st.session_state.page

# =====================================================
# DASHBOARD
# =====================================================
if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">YOUR CREATIVE COMMAND CENTER</div>
        <h1>Bring Your Stories to Life ✨</h1>
        <p class="muted" style="font-size:15px">
            Your complete AI workspace for creating stories,
            characters, scenes, voiceovers and videos.
        </p>
        <span class="pill">RUBY RED CREATOR EDITION</span>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)

    c1.metric("Available Credits", st.session_state.credits)
    c2.metric("Projects Created", len(st.session_state.projects))
    c3.metric("Creative Tools", "6+", "Ready to use")

    st.markdown(
        '<div class="section-heading">Quick Create</div>',
        unsafe_allow_html=True
    )

    cards = [
        ("✍️", "AI Story Generator", "Create engaging stories with AI.", "AI Story"),
        ("🎭", "Character Studio", "Design reusable cartoon characters.", "Character Studio"),
        ("🎬", "Scene Studio", "Convert stories into video scenes.", "Scene Studio"),
        ("🎙️", "Voice Studio", "Generate Hindi voiceovers.", "Voice Studio"),
        ("🎵", "Music Studio", "Create background audio.", "Music Studio"),
        ("🎞️", "Video Studio", "Join clips and add audio.", "Video Studio")
    ]

    for start in range(0, 6, 3):
        cols = st.columns(3)

        for col, item in zip(cols, cards[start:start+3]):
            with col:
                st.markdown(f"""
                <div class="glass-card">
                    <div class="card-icon">{item[0]}</div>
                    <div class="card-title">{item[1]}</div>
                    <div class="card-description">{item[2]}</div>
                </div>
                """, unsafe_allow_html=True)

                if st.button(
                    f"Open {item[1]} →",
                    key=f"quick_{item[3]}",
                    use_container_width=True
                ):
                    st.session_state.page = item[3]
                    st.rerun()

    st.markdown(
        '<div class="section-heading">Recent Projects</div>',
        unsafe_allow_html=True
    )

    if st.session_state.projects:
        for project in st.session_state.projects[:5]:
            with st.expander(
                f"{project['title']}  ·  {project['kind']}  ·  {project['created']}"
            ):
                st.write(project["content"])
    else:
        st.info("Your created projects will appear here.")

# =====================================================
# AI STORY
# =====================================================
elif page == "AI Story":

    st.title("✍️ AI Story Generator")
    st.caption("Turn your idea into an engaging cartoon story.")

    with st.container(border=True):
        left, right = st.columns(2)

        with left:
            topic = st.text_input(
                "Story topic",
                placeholder="A brave little dog saves a village"
            )
            language = st.selectbox("Language", ["Hindi", "English"])
            duration = st.selectbox(
                "Story duration",
                ["1 minute", "5 minutes", "10 minutes", "15 minutes"]
            )

        with right:
            style = st.selectbox(
                "Visual style",
                ["3D Pixar Style", "3D Cartoon", "3D Fantasy"]
            )
            audience = st.selectbox(
                "Target audience",
                ["Children", "Family", "All Ages"]
            )
            tone = st.selectbox(
                "Story mood",
                ["Emotional", "Adventure", "Funny", "Mystery", "Horror", "Inspirational"]
            )

        if st.button("✨ Generate Story · 2 Credits", use_container_width=True):

            if not topic.strip():
                st.warning("Please enter a story topic.")

            elif st.session_state.credits < 2:
                st.error("Not enough credits.")

            else:
                prompt = f"""
                Write a compelling {duration} {language} story for {audience}.
                Topic: {topic}
                Mood: {tone}
                Visual style: {style}

                Include a powerful opening hook, clear beginning, middle and ending,
                emotional engagement, narrator narration and character dialogues.
                Make it ready for a YouTube cartoon video.
                """

                with st.spinner("Creating your story..."):
                    result = gemini_text(prompt)

                    if result and spend_credits(2):
                        st.session_state.story = result
                        add_project(topic, "Story", result)
                        st.rerun()

    if st.session_state.story:
        st.markdown("### Generated Story")
        st.markdown(st.session_state.story)

        st.download_button(
            "⬇ Download Story",
            st.session_state.story,
            file_name="story.txt"
        )

# =====================================================
# CHARACTER STUDIO
# =====================================================
elif page == "Character Studio":

    st.title("🎭 Character Design Studio")
    st.caption("Create consistent characters and image prompts.")

    story_input = st.text_area(
        "Paste your story or character idea",
        value=st.session_state.story,
        height=180
    )

    char_style = st.selectbox(
        "Character visual style",
        ["3D Pixar Style", "3D Cartoon", "3D Fantasy", "2D Cartoon"]
    )

    if st.button("Generate Character Designs · 2 Credits", use_container_width=True):

        if not story_input.strip():
            st.warning("Paste a story first.")

        elif st.session_state.credits < 2:
            st.error("Not enough credits.")

        else:
            prompt = f"""
            Analyze this story and create a detailed character bible.
            Style: {char_style}

            For every character include:
            Name, age range, role, personality, face, hair or fur,
            body shape, clothing and colors, accessories, expressions,
            and a detailed English image-generation prompt.

            Keep character appearance consistent.

            Story:
            {story_input}
            """

            with st.spinner("Designing characters..."):
                result = gemini_text(prompt)

                if result and spend_credits(2):
                    st.session_state.characters = result
                    add_project("Character Designs", "Characters", result)
                    st.rerun()

    if st.session_state.characters:
        st.markdown("### Character Designs")
        st.markdown(st.session_state.characters)

        st.download_button(
            "⬇ Download Character Prompts",
            st.session_state.characters,
            file_name="character_prompts.txt"
        )

# =====================================================
# SCENE STUDIO
# =====================================================
elif page == "Scene Studio":

    st.title("🎬 Scene Production Studio")
    st.caption("Convert your story into scene-by-scene video prompts.")

    source = st.text_area(
        "Paste your story",
        value=st.session_state.story,
        height=180
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        seconds = st.selectbox(
            "Scene duration",
            ["5 seconds", "10 seconds", "15 seconds"]
        )

    with c2:
        aspect = st.selectbox(
            "Video format",
            ["16:9 YouTube", "9:16 Shorts"]
        )

    with c3:
        visual = st.selectbox(
            "Visual style",
            ["3D Pixar Style", "3D Cartoon", "2D Cartoon", "Cinematic Fantasy"]
        )

    if st.button("Generate Scene Prompts · 3 Credits", use_container_width=True):

        if not source.strip():
            st.warning("Paste your story first.")

        elif st.session_state.credits < 3:
            st.error("Not enough credits.")

        else:
            prompt = f"""
            Convert this story into a complete scene-by-scene video production script.

            Each scene exactly {seconds}.
            Format: {aspect}.
            Visual style: {visual}.

            For every scene provide:
            Scene number, visual action, character appearance and continuity,
            detailed English video generation prompt, camera movement,
            narrator dialogue, character dialogue, background music mood,
            and sound effects.

            Keep characters and locations consistent.

            Story:
            {source}
            """

            with st.spinner("Building your scene plan..."):
                result = gemini_text(prompt)

                if result and spend_credits(3):
                    st.session_state.scenes = result
                    add_project("Scene Production Plan", "Scenes", result)
                    st.rerun()

    if st.session_state.scenes:
        st.markdown("### Generated Scene Plan")
        st.markdown(st.session_state.scenes)

        st.download_button(
            "⬇ Download Scene Plan",
            st.session_state.scenes,
            file_name="scene_prompts.txt"
        )

# =====================================================
# VOICE STUDIO
# =====================================================
elif page == "Voice Studio":

    st.title("🎙️ Hindi AI Voice Studio")
    st.caption("Generate narration audio for your cartoon stories.")

    narration = st.text_area(
        "Narration text",
        value=st.session_state.story,
        height=220
    )

    voice_choice = st.selectbox(
        "Choose voice",
        ["Male – Deep Hindi", "Female – Hindi"]
    )

    voice_id = (
        "hi-IN-MadhurNeural"
        if voice_choice.startswith("Male")
        else "hi-IN-SwaraNeural"
    )

    if st.button("Generate Voice · 1 Credit", use_container_width=True):

        if not narration.strip():
            st.warning("Enter narration text.")

        elif st.session_state.credits < 1:
            st.error("Not enough credits.")

        else:
            try:
                with st.spinner("Generating voice..."):
                    audio = generate_voice(narration, voice_id)

                    if spend_credits(1):
                        st.session_state.last_voice = audio
                        st.success("Voice generated successfully.")

            except Exception as e:
                st.error(f"Voice generation failed: {e}")

    if st.session_state.last_voice:
        st.audio(st.session_state.last_voice, format="audio/mp3")

        st.download_button(
            "⬇ Download Hindi Voice",
            st.session_state.last_voice,
            file_name="hindi_voice.mp3",
            mime="audio/mpeg"
        )

# =====================================================
# MUSIC STUDIO
# =====================================================
elif page == "Music Studio":

    st.title("🎵 Background Music Studio")
    st.caption("Generate a simple synthesized background audio bed.")

    mood = st.selectbox(
        "Music mood",
        ["Horror", "Happy", "Emotional", "Adventure", "Fantasy"]
    )

    length = st.slider(
        "Audio duration",
        15, 180, 60, 15
    )

    if st.button("Generate Background Audio · 1 Credit", use_container_width=True):

        if st.session_state.credits < 1:
            st.error("Not enough credits.")

        else:
            with st.spinner("Creating background audio..."):
                music = make_music(mood, length)

                if spend_credits(1):
                    st.session_state.last_music = music
                    st.success("Background audio generated.")

    if st.session_state.last_music:
        st.audio(st.session_state.last_music, format="audio/wav")

        st.download_button(
            "⬇ Download Background Audio",
            st.session_state.last_music,
            file_name=f"{mood.lower()}_background.wav",
            mime="audio/wav"
        )

# =====================================================
# VIDEO STUDIO
# =====================================================
elif page == "Video Studio":

    st.title("🎞️ Video Production Studio")
    st.caption("Join video clips, add narration and background music.")

    uploads = st.file_uploader(
        "Upload video clips in the correct order",
        type=["mp4", "mov", "m4v"],
        accept_multiple_files=True
    )

    if st.button("Join Video Clips · 2 Credits", use_container_width=True):

        if not uploads:
            st.warning("Upload at least one video clip.")

        elif st.session_state.credits < 2:
            st.error("Not enough credits.")

        else:
            try:
                with st.spinner("Joining clips in 1080p..."):
                    joined = video_merge(uploads)

                    if spend_credits(2):
                        st.session_state.joined_video = joined
                        st.success("Video clips joined successfully.")

            except Exception as e:
                st.error(f"Video merge failed: {e}")

    joined = st.session_state.get("joined_video")

    if joined:
        st.markdown("### Your Joined Video")
        st.video(joined)

        st.download_button(
            "⬇ Download Joined Video",
            joined,
            file_name="joined_video_1080p.mp4",
            mime="video/mp4"
        )

        st.markdown("---")
        st.subheader("Add Voice + Background Music")

        voice_file = st.file_uploader(
            "Optional narration audio",
            type=["mp3", "wav"],
            key="mixvoice"
        )

        music_file = st.file_uploader(
            "Optional background music",
            type=["mp3", "wav"],
            key="mixmusic"
        )

        if st.button("Create Final Video Mix", use_container_width=True):
            try:
                with st.spinner("Mixing audio and video..."):
                    final = mix_video(
                        joined,
                        voice_file.getvalue() if voice_file else None,
                        music_file.getvalue() if music_file else None
                    )

                    st.session_state.final_video = final

                st.success("Final video is ready.")

            except Exception as e:
                st.error(f"Video mixing failed: {e}")

    if st.session_state.final_video:
        st.markdown("### Final Video")
        st.video(st.session_state.final_video)

        st.download_button(
            "⬇ Download Final Video",
            st.session_state.final_video,
            file_name="final_story_video.mp4",
            mime="video/mp4"
        )

# =====================================================
# MY PROJECTS
# =====================================================
elif page == "My Projects":

    st.title("🗂️ My Projects")
    st.caption("Your projects created during this active app session.")

    if not st.session_state.projects:
        st.info("No projects created yet.")

    for i, project in enumerate(st.session_state.projects):
        with st.expander(
            f"{project['title']} · {project['kind']} · {project['created']}"
        ):
            st.write(project["content"])

            st.download_button(
                "Download Project",
                project["content"],
                file_name=f"project_{i+1}.txt",
                key=f"project_download_{i}"
            )

# =====================================================
# MY PROFILE
# =====================================================
elif page == "My Profile":

    st.title("👤 My Profile")
    st.caption("Your Creator Account")

    user = st.session_state.auth_user
    metadata = user.get("user_metadata", {}) or {}

    avatar_url = (
        metadata.get("avatar_url")
        or metadata.get("picture")
    )

    display_name = (
        metadata.get("full_name")
        or metadata.get("name")
        or metadata.get("given_name")
        or "Creator"
    )

    st.markdown("---")

    col1, col2 = st.columns([1, 3])

    with col1:
        if avatar_url:
            st.image(avatar_url, width=130)
        else:
            st.markdown("### 👤")
            st.caption("Profile photo unavailable")

    with col2:
        st.subheader(display_name)

        if avatar_url:
            st.caption("Google Creator Account")
        else:
            st.caption("Creator Account")

        st.markdown(
            '<span class="pill">✓ ACCOUNT ACTIVE</span>',
            unsafe_allow_html=True
        )

    st.markdown("---")

    st.metric(
        "Available Credits",
        st.session_state.credits
    )

    st.markdown("### Credit Usage")

    st.write("""
    - Story generation: 2 credits
    - Character designs: 2 credits
    - Scene production plan: 3 credits
    - Voice generation: 1 credit
    - Background audio: 1 credit
    - Video joining: 2 credits
    """)

# =====================================================
# FOOTER
# =====================================================
st.markdown("---")

st.markdown("""
<div style="
    text-align:center;
    padding:15px;
    color:#BFA3AC;
    font-size:12px;
">
    AI STORY STUDIO · PREMIUM CREATOR WORKSPACE
    <br>
    Built for creators. Powered by AI.
</div>
""", unsafe_allow_html=True)
