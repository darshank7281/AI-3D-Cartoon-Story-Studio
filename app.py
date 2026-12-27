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

    # Embedded brand logo: it renders on the login page without requiring
    # app_logo.png to be separately uploaded to the GitHub repository.
    login_logo_b64 = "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fuezL39SAjz/8id3FxZUNessfPC976kBK1ojS2oDy9KB1XZwAw+tr428+9VvUNU8z1X18L6DV266cCytr2qNLmsMLW0MLa0PLa8PrUyHVlJjKdc//K73u6L87TuqarfT/tInPrO6Ob7CDC7m+iuf/ZIs638ufcZlV+5YsfaWG256zBcP7360zMJTvPEVr15i6het2vzj73z/MR/rLLS9o0VVX/u8F541uOhApI1P/t2HVjSHlqD+vrf82ckTJ397bScOHXj5M547TrVV3FxnBtdRax38PwPrubWeBjbQ4AYa3EgD69HciNYmam2igU3U2kytjWhuptZWam1Baxu1tlHLhrrxUMPVywpBSKil3p+9WAEUIbW9v9sCiVLInipaJp2fmPjAe/7ioQd3PuuF1207e/vI2Agb44py+vTkwd37vv+d7/z7F744OTO7KG1e/+tf/PU73/UHr/+jHRecOzAwmHfzW2/69e5dj1x8+eNWblhz4KFdlLus09778O5SBJ1OMdcxDrYUAknpGlRb6Mx+9mMfV9JzzzuHDdskeeCuu+tk5qcn/+ED7z927OCznvfcRUuXJvW6K93c5NSuu+/58qc/f/Nvft2qN1vJ4IMP3P/+t7/zVY++7rKrrhgcG03SVBTTJ05e/8Mf//u/fu7YsePjdnB6Ymrfw4/Oz7Ub1nRm5gimKAtL9tiBQ/fcersr3N77dhZZ4b1SIIgra7bmup2vfflLWbfzrBe9YO3GDSPjI8wMos58+8TBI7/40U+//qUvHz1+dLw+MtOd+dH//PfZ55191VOeZAhMfOrgwRrAufvcxz8xOTN53e+/aHR8tN5oELjTXth5z91f+tTnf3XLzxdTvdNp3/7r39SSein57PFJBqQo/fi9AmRtkuedX91044kjRxcvX4bS3X/7HQ/t3tlo1XMp/SQy33MBCsPMTj71kY+QwbXPeNqyFUvrzYZNa8TU7WRHDx382f/88LOf+dc86zTTpnF8w09/9E9/9cHfec7vjo6OqerUyYkiK48dPfa+d77rdX/6xh0XnDM6PEKEu2+745tf+dpzXvyizdu2MtmZ09M1TiZPnfrLt77t+NGjVzzhmtFFYy4v9u7Ze9OPf37Wju2bz9pmVCaOniLFod17vaPh2KEjKDUxyWf++aNTpyae/9IXrd+8oVavi5PZmZlDe/Z95XOf+/EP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"
    st.markdown(
        f"""<div style="text-align:center;position:relative;z-index:2;margin:8px auto 14px;">
        <img src="data:image/png;base64,{login_logo_b64}" alt="AI 3D Cartoon Story Studio logo"
        style="width:clamp(115px,16vw,165px);height:auto;max-height:165px;object-fit:contain;
        filter:drop-shadow(0 0 22px rgba(242,29,85,.42));" />
        </div>
        <div class="hero"><div class="eyebrow">WELCOME TO YOUR CREATIVE SPACE</div>
        <h1>AI 3D Cartoon Story Studio</h1>
        <p class="subtle">Create stories, characters, scenes, voiceovers and finished videos.</p></div>""",
        unsafe_allow_html=True
    )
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
