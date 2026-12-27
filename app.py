
import streamlit as st
import os, io, wave, asyncio, tempfile, subprocess, html
import numpy as np
import edge_tts
import imageio_ffmpeg
from google import genai
from supabase import create_client

# ==================================================
# PAGE CONFIG
# ==================================================
st.set_page_config(
    page_title="Story Studio AI",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================================================
# PREMIUM SAAS DESIGN
# ==================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #090d19;
    --panel: #11182b;
    --panel2: #151e35;
    --border: #283554;
    --purple: #8757ff;
    --blue: #368cff;
    --muted: #929fbd;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
      radial-gradient(ellipse at 10% 0%, #25164b 0%, transparent 32%),
      radial-gradient(ellipse at 90% 10%, #102d51 0%, transparent 32%),
      var(--bg);
    color: #f5f7ff;
}

.block-container {
    max-width: 1500px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#10172b,#090e1d);
    border-right: 1px solid #25314e;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.5rem;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #c3cce2;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 9px 12px;
    border-radius: 10px;
    margin-bottom: 4px;
    transition: 0.2s;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #202a48;
}

h1, h2, h3 {
    color: #fff !important;
    letter-spacing: -0.5px;
}

p, .stCaption {
    color: #aab5ce;
}

hr {
    border-color: #27334f;
}

.stButton > button {
    background: linear-gradient(110deg,#8054fa,#378cff);
    color: white;
    border: 1px solid #856aff;
    border-radius: 10px;
    min-height: 43px;
    font-weight: 700;
    transition: .2s;
}

.stButton > button:hover {
    box-shadow: 0 0 24px #7956ff66;
    border-color: #b6a2ff;
    color: white;
}

.stDownloadButton > button {
    background: #1a2540;
    color: white;
    border: 1px solid #39496e;
    border-radius: 10px;
}

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background: #111a2e !important;
    color: white !important;
    border: 1px solid #2b3a5c !important;
    border-radius: 10px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #865cff !important;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg,#19233d,#11182a);
    border: 1px solid #344364;
    border-radius: 15px;
    padding: 18px;
}

div[data-testid="stMetricValue"] {
    color: white;
    font-weight: 800;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}

.stTabs [data-baseweb="tab"] {
    background: #151e34;
    border-radius: 9px;
    color: #dce4ff;
}

.stTabs [aria-selected="true"] {
    background: #5b42a7 !important;
}

.hero {
    background:
      radial-gradient(circle at 85% 15%,#5e4bdc55,transparent 35%),
      linear-gradient(115deg,#211b4a,#172e55);
    border: 1px solid #514b91;
    border-radius: 20px;
    padding: 30px;
    margin: 10px 0 24px;
    box-shadow: 0 12px 40px #00000025;
}

.hero h1 {
    font-size: 32px;
    margin: 0 0 10px;
}

.hero p {
    font-size: 14px;
    color: #c2c9e8;
}

.panel {
    background: linear-gradient(145deg,#18223b,#11182a);
    border: 1px solid #2d3c5e;
    border-radius: 16px;
    padding: 20px;
    min-height: 125px;
    margin-bottom: 12px;
}

.panel h3 {
    font-size: 17px;
    margin: 8px 0;
}

.panel p {
    font-size: 13px;
    color: #9eacc9;
}

.panel-icon {
    font-size: 25px;
}

.section-label {
    color: #a5b2d0;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.6px;
    margin: 10px 0;
}

.top-label {
    color: #9aa8c7;
    font-size: 11px;
    letter-spacing: 1.5px;
    font-weight: 700;
}

.credit-pill {
    display: inline-block;
    background: #30245b;
    border: 1px solid #7052c9;
    color: #d8caff;
    border-radius: 30px;
    padding: 8px 14px;
    font-size: 13px;
    font-weight: 700;
}

.logo-mark {
    width: 43px;
    height: 43px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 13px;
    background: linear-gradient(135deg,#925cff,#347fff);
    box-shadow: 0 0 25px #7453f766;
    font-size: 23px;
    margin-right: 9px;
}

.muted {
    color: #8f9bb8;
    font-size: 12px;
}

div[data-testid="stFileUploader"] {
    background: #121a2d;
    border: 1px dashed #485982;
    border-radius: 12px;
    padding: 12px;
}

footer {visibility: hidden;}
#MainMenu {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ==================================================
# SESSION STATE
# ==================================================
defaults = {
    "auth_user": None,
    "page": "Dashboard",
    "story": "",
    "characters": "",
    "scenes": "",
    "voice_file": None,
    "music_file": None,
    "joined_video": None,
    "final_video": None,
    "projects": [],
    "total_stories": 0,
    "search_text": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# SECRETS
# ==================================================
def get_secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


SUPABASE_URL = get_secret("SUPABASE_URL")
SUPABASE_KEY = get_secret("SUPABASE_KEY")
GEMINI_API_KEY = get_secret("GEMINI_API_KEY")
GEMINI_MODEL = get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite")

supabase = None

if SUPABASE_URL and SUPABASE_KEY:
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception:
        pass


# ==================================================
# AUTH
# ==================================================
def save_auth_session(session, user):
    st.session_state.auth_user = {
        "id": user.id,
        "email": user.email,
        "access_token": session.access_token,
        "refresh_token": session.refresh_token
    }


def restore_session():
    user = st.session_state.auth_user
    if not user or not supabase:
        return False

    try:
        supabase.auth.set_session(
            user["access_token"],
            user["refresh_token"]
        )
        return True
    except Exception:
        st.session_state.auth_user = None
        return False


def logout():
    try:
        if supabase:
            supabase.auth.sign_out()
    except Exception:
        pass

    st.session_state.auth_user = None
    st.rerun()


def login_screen():
    st.markdown("<br><br>", unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.4, 1])

    with center:
        st.markdown("""
        <div class="hero" style="text-align:center">
            <div style="font-size:48px">🎬</div>
            <h1>Story Studio AI</h1>
            <p>Your creative world. Powered by AI.</p>
        </div>
        """, unsafe_allow_html=True)

        if not supabase:
            st.error("Supabase configuration missing. Check Streamlit Secrets.")
            st.stop()

        tab1, tab2 = st.tabs(["Sign In", "Create Account"])

        with tab1:
            email = st.text_input("Email address", key="login_email")
            password = st.text_input(
                "Password", type="password", key="login_password"
            )

            if st.button("Sign In →", use_container_width=True):
                try:
                    result = supabase.auth.sign_in_with_password({
                        "email": email,
                        "password": password
                    })
                    save_auth_session(result.session, result.user)
                    st.rerun()
                except Exception:
                    st.error("Login failed. Check your email and password.")

        with tab2:
            email2 = st.text_input("Email address", key="signup_email")
            password2 = st.text_input(
                "Create password", type="password", key="signup_password"
            )

            if st.button("Create Account →", use_container_width=True):
                try:
                    result = supabase.auth.sign_up({
                        "email": email2,
                        "password": password2
                    })

                    if result.session and result.user:
                        save_auth_session(result.session, result.user)
                        st.rerun()
                    else:
                        st.success(
                            "Account created. Confirm your email, then sign in."
                        )
                except Exception:
                    st.error("Signup failed. Please try again.")


# ==================================================
# CREDITS
# ==================================================
def get_credits():
    try:
        result = (
            supabase.table("profiles")
            .select("credits")
            .eq("user_id", st.session_state.auth_user["id"])
            .single()
            .execute()
        )
        return int(result.data["credits"])
    except Exception:
        return 0


def spend_credits(amount):
    try:
        result = supabase.rpc(
            "spend_credits", {"amount": int(amount)}
        ).execute()
        return True, int(result.data)
    except Exception as e:
        return False, str(e)


# ==================================================
# GEMINI
# ==================================================
def ask_gemini(prompt):
    if not GEMINI_API_KEY:
        st.error("GEMINI_API_KEY is missing in Streamlit Secrets.")
        return None

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )
        return response.text
    except Exception as e:
        st.error(f"Gemini error: {e}")
        return None


# ==================================================
# PROJECTS
# ==================================================
def save_project(name, content, category):
    st.session_state.projects.insert(0, {
        "name": name,
        "content": content,
        "category": category
    })


def go_to(page):
    st.session_state.page = page
    st.rerun()


# ==================================================
# LOGIN CHECK
# ==================================================
if not st.session_state.auth_user:
    login_screen()
    st.stop()

if not restore_session():
    login_screen()
    st.stop()

credits = get_credits()
user_email = st.session_state.auth_user["email"]


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================
with st.sidebar:

    st.markdown("""
    <div style="display:flex;align-items:center;padding:5px 0 22px">
        <div class="logo-mark">🎬</div>
        <div>
            <div style="font-size:18px;font-weight:800;color:white">
                Story Studio
            </div>
            <div class="muted">AI CREATIVE WORKSPACE</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-label">MAIN MENU</div>',
                unsafe_allow_html=True)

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
        "Dashboard": "🏠",
        "AI Story": "✨",
        "Character Studio": "🎭",
        "Scene Studio": "🎬",
        "Voice Studio": "🎙️",
        "Music Studio": "🎵",
        "Video Studio": "🎞️",
        "My Projects": "📁",
        "My Profile": "👤"
    }

    selected = st.radio(
        "Navigation",
        pages,
        format_func=lambda x: f"{icons[x]}   {x}",
        key="page",
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown('<div class="section-label">YOUR PLAN</div>',
                unsafe_allow_html=True)

    st.markdown(
        f"<div class='credit-pill'>💎 {credits} Credits Available</div>",
        unsafe_allow_html=True
    )

    st.progress(min(credits / 100, 1.0))
    st.caption("Credit balance")

    st.markdown("---")

    st.markdown(
        f"<div class='muted'>SIGNED IN AS</div>"
        f"<div style='font-size:12px;word-break:break-word;color:#dce4ff'>"
        f"{html.escape(user_email)}</div>",
        unsafe_allow_html=True
    )

    if st.button("↪ Sign Out", use_container_width=True):
        logout()


# ==================================================
# TOP HEADER
# ==================================================
top_left, top_search, top_right = st.columns([2.1, 2.3, 1.4])

with top_left:
    st.markdown(
        f"<div class='top-label'>STORY STUDIO AI / {selected.upper()}</div>",
        unsafe_allow_html=True
    )

with top_search:
    st.text_input(
        "Search",
        placeholder="🔎  Search your projects...",
        key="search_text",
        label_visibility="collapsed"
    )

with top_right:
    st.markdown(
        f"<div style='text-align:right;padding-top:7px'>"
        f"<span class='credit-pill'>💎 {credits} Credits</span>"
        f"</div>",
        unsafe_allow_html=True
    )

st.markdown("---")


# ==================================================
# DASHBOARD
# ==================================================
if selected == "Dashboard":

    st.markdown("""
    <div class="hero">
        <div class="top-label">YOUR CREATIVE WORKSPACE</div>
        <h1>Bring Your Stories to Life ✨</h1>
        <p>Create beautiful AI-powered cartoon stories,
        design characters and produce videos in one place.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Overview")

    a, b, c = st.columns(3)

    a.metric("💎 Available Credits", credits)
    b.metric("📖 Stories Created", st.session_state.total_stories)
    c.metric("📁 Your Projects", len(st.session_state.projects))

    st.markdown("## Create Something Amazing")
    st.caption("Choose a creative tool to start your next project.")

    q1, q2, q3 = st.columns(3)

    with q1:
        st.markdown("""
        <div class="panel">
            <div class="panel-icon">✨</div>
            <h3>AI Story Generator</h3>
            <p>Turn your ideas into engaging stories.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Create a Story →", key="dash_story",
                     use_container_width=True):
            go_to("AI Story")

    with q2:
        st.markdown("""
        <div class="panel">
            <div class="panel-icon">🎭</div>
            <h3>Character Studio</h3>
            <p>Build unique and consistent characters.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Design Characters →", key="dash_char",
                     use_container_width=True):
            go_to("Character Studio")

    with q3:
        st.markdown("""
        <div class="panel">
            <div class="panel-icon">🎞️</div>
            <h3>Video Studio</h3>
            <p>Combine clips, voice and background music.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open Video Studio →", key="dash_video",
                     use_container_width=True):
            go_to("Video Studio")

    st.markdown("## Creative Tools")

    t1, t2, t3, t4 = st.columns(4)

    tool_cards = [
        ("🎬", "Scene Studio", "Create scene prompts", "Scene Studio"),
        ("🎙️", "Voice Studio", "Generate narration", "Voice Studio"),
        ("🎵", "Music Studio", "Create background audio", "Music Studio"),
        ("📁", "My Projects", "View your work", "My Projects")
    ]

    for col, item in zip([t1, t2, t3, t4], tool_cards):
        with col:
            st.markdown(
                f"<div class='panel'><div class='panel-icon'>{item[0]}</div>"
                f"<h3>{item[1]}</h3><p>{item[2]}</p></div>",
                unsafe_allow_html=True
            )
            if st.button("Open →", key=f"tool_{item[3]}",
                         use_container_width=True):
                go_to(item[3])

    st.markdown("## Recent Projects")

    search = st.session_state.search_text.lower().strip()
    filtered = [
        p for p in st.session_state.projects
        if search in p["name"].lower() or search in p["category"].lower()
    ]

    if filtered:
        for project in filtered[:5]:
            with st.expander(
                f"📄 {project['name']}  •  {project['category']}"
            ):
                st.text(project["content"])
    else:
        st.info("Your recent projects will appear here after creation.")


# ==================================================
# AI STORY
# ==================================================
elif selected == "AI Story":

    st.markdown("## ✨ AI Story Generator")
    st.caption("Transform your imagination into a complete story.")

    st.markdown("""
    <div class="panel">
        <h3>Start with an idea 💡</h3>
        <p>Describe the story you want to create.
        Gemini will help you write it.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        language = st.selectbox("Story Language", ["Hindi", "English"])
        style = st.selectbox(
            "Animation Style",
            ["3D Pixar Style", "3D Cartoon", "3D Fantasy"]
        )

    with col2:
        duration = st.selectbox(
            "Story Duration",
            ["1 minute", "5 minutes", "10 minutes", "15 minutes"]
        )
        audience = st.selectbox(
            "Audience",
            ["Children", "Family", "All Ages"]
        )

    topic = st.text_area(
        "Your Story Idea",
        placeholder="Example: A brave little dog saves a village...",
        height=120
    )

    if st.button("✨ Generate My Story", use_container_width=True):

        if not topic.strip():
            st.warning("Please enter your story idea.")
        elif credits < 2:
            st.error("You do not have enough credits.")
        else:
            prompt = f"""
            Create an original YouTube story.
            Topic: {topic}
            Language: {language}
            Style: {style}
            Duration: {duration}
            Audience: {audience}

            Include:
            - Powerful opening hook
            - Interesting beginning, middle and ending
            - Narrator dialogue and character dialogue
            - Emotional moments
            - Engaging ending
            - Scene divisions
            Write in the selected language.
            """

            with st.spinner("✨ Your story is being created..."):
                result = ask_gemini(prompt)

            if result:
                ok, message = spend_credits(2)
                if ok:
                    st.session_state.story = result
                    st.session_state.total_stories += 1
                    save_project(topic[:60], result, "AI Story")
                    st.success("Your story is ready!")
                    st.rerun()
                else:
                    st.error(f"Credit deduction failed: {message}")

    if st.session_state.story:
        st.markdown("---")
        st.markdown("### Your Generated Story")
        st.markdown(st.session_state.story)

        st.download_button(
            "⬇️ Download Story",
            st.session_state.story,
            file_name="story.txt",
            use_container_width=True
        )


# ==================================================
# CHARACTER STUDIO
# ==================================================
elif selected == "Character Studio":

    st.markdown("## 🎭 Character Design Studio")
    st.caption("Create consistent characters for your animated stories.")

    story_input = st.text_area(
        "Story or Character Description",
        value=st.session_state.story[:4000],
        height=180
    )

    character_style = st.selectbox(
        "Character Style",
        ["3D Pixar Style", "3D Cartoon", "3D Fantasy"]
    )

    if st.button("🎨 Generate Character Designs",
                 use_container_width=True):

        if not story_input.strip():
            st.warning("Enter a story or character description.")
        elif credits < 1:
            st.error("Not enough credits.")
        else:
            with st.spinner("Designing your characters..."):
                result = ask_gemini(f"""
                Create a detailed character design sheet.
                Style: {character_style}
                Story: {story_input}

                For every character include:
                Name, age, role, face, hair, body,
                clothes, colors, personality and detailed
                English AI image prompt.

                Maintain consistent character appearance.
                """)

            if result:
                ok, message = spend_credits(1)
                if ok:
                    st.session_state.characters = result
                    save_project("Character Designs", result, "Characters")
                    st.success("Character designs created!")
                    st.rerun()
                else:
                    st.error(f"Credit deduction failed: {message}")

    if st.session_state.characters:
        st.markdown("---")
        st.markdown("### Character Design Sheet")
        st.markdown(st.session_state.characters)

        st.download_button(
            "⬇️ Download Character Prompts",
            st.session_state.characters,
            file_name="character_designs.txt"
        )


# ==================================================
# SCENE STUDIO
# ==================================================
elif selected == "Scene Studio":

    st.markdown("## 🎬 Scene Production Studio")
    st.caption("Convert your story into scene-by-scene video prompts.")

    story_input = st.text_area(
        "Paste Your Story",
        value=st.session_state.story[:5000],
        height=180
    )

    c1, c2 = st.columns(2)

    with c1:
        scene_duration = st.selectbox(
            "Scene Duration",
            ["10 seconds", "30 seconds", "60 seconds"]
        )

    with c2:
        scene_style = st.selectbox(
            "Animation Style",
            ["3D Pixar Style", "3D Cartoon", "3D Fantasy"]
        )

    if st.button("🎞️ Generate Scene Prompts",
                 use_container_width=True):

        if not story_input.strip():
            st.warning("Paste your story first.")
        elif credits < 2:
            st.error("Not enough credits.")
        else:
            with st.spinner("Creating your scene plan..."):
                result = ask_gemini(f"""
                Convert the story into scene-by-scene video prompts.
                Style: {scene_style}
                Scene duration: {scene_duration}

                For every scene provide:
                Scene number, duration, location, background,
                character actions, English video prompt,
                camera angle, camera movement, narrator dialogue,
                character dialogues, music mood, sound effects,
                continuity instructions.

                Keep characters, clothes and locations consistent.

                Story:
                {story_input}
                """)

            if result:
                ok, message = spend_credits(2)
                if ok:
                    st.session_state.scenes = result
                    save_project("Scene Prompts", result, "Scenes")
                    st.success("Scene prompts created!")
                    st.rerun()
                else:
                    st.error(f"Credit deduction failed: {message}")

    if st.session_state.scenes:
        st.markdown("---")
        st.markdown("### Your Scene Production Plan")
        st.markdown(st.session_state.scenes)

        st.download_button(
            "⬇️ Download Scene Prompts",
            st.session_state.scenes,
            file_name="scene_prompts.txt"
        )


# ==================================================
# VOICE STUDIO
# ==================================================
elif selected == "Voice Studio":

    st.markdown("## 🎙️ AI Voice Studio")
    st.caption("Create Hindi narration audio for your story.")

    narration = st.text_area(
        "Narration Script",
        value=st.session_state.story[:4000],
        height=220
    )

    col1, col2 = st.columns(2)

    with col1:
        voice_choice = st.selectbox(
            "Voice",
            ["Male - Madhur", "Female - Swara"]
        )

    with col2:
        rate = st.selectbox(
            "Speaking Speed",
            ["-10%", "+0%", "+10%"]
        )

    if st.button("🎙️ Generate Voice", use_container_width=True):

        if not narration.strip():
            st.warning("Enter your narration first.")
        else:
            voice_id = (
                "hi-IN-MadhurNeural"
                if voice_choice.startswith("Male")
                else "hi-IN-SwaraNeural"
            )

            async def create_voice():
                communicate = edge_tts.Communicate(
                    narration, voice_id, rate=rate
                )
                await communicate.save("narration.mp3")

            try:
                with st.spinner("Generating narration..."):
                    asyncio.run(create_voice())

                with open("narration.mp3", "rb") as f:
                    st.session_state.voice_file = f.read()

                st.success("Voice generated successfully!")

            except Exception as e:
                st.error(f"Voice error: {e}")

    if st.session_state.voice_file:
        st.audio(st.session_state.voice_file, format="audio/mp3")
        st.download_button(
            "⬇️ Download Narration",
            st.session_state.voice_file,
            file_name="narration.mp3",
            mime="audio/mpeg"
        )


# ==================================================
# MUSIC STUDIO
# ==================================================
elif selected == "Music Studio":

    st.markdown("## 🎵 Background Music Studio")
    st.caption("Generate simple synthesized background audio.")

    col1, col2 = st.columns(2)

    with col1:
        mood = st.selectbox(
            "Music Mood",
            ["Happy", "Horror", "Emotional", "Adventure", "Fantasy"]
        )

    with col2:
        music_duration = st.slider(
            "Duration in Seconds", 10, 120, 30
        )

    if st.button("🎵 Generate Background Music",
                 use_container_width=True):

        sample_rate = 22050
        t = np.linspace(
            0,
            music_duration,
            int(sample_rate * music_duration),
            endpoint=False
        )

        notes = {
            "Happy": [261.63, 329.63, 392.00],
            "Horror": [55, 58.27, 65.41],
            "Emotional": [220, 261.63, 329.63],
            "Adventure": [196, 293.66, 392],
            "Fantasy": [261.63, 349.23, 440]
        }

        audio = sum(
            np.sin(2 * np.pi * f * t) for f in notes[mood]
        ) / 3

        fade = np.minimum(
            np.minimum(t / 2, (music_duration - t) / 2), 1
        )

        audio = audio * fade * 0.25
        audio_int = np.int16(audio * 32767)

        buffer = io.BytesIO()

        with wave.open(buffer, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            wav.writeframes(audio_int.tobytes())

        st.session_state.music_file = buffer.getvalue()
        st.success("Background audio created!")

    if st.session_state.music_file:
        st.audio(st.session_state.music_file, format="audio/wav")
        st.download_button(
            "⬇️ Download Music",
            st.session_state.music_file,
            file_name="background_music.wav",
            mime="audio/wav"
        )


# ==================================================
# VIDEO STUDIO
# ==================================================
elif selected == "Video Studio":

    st.markdown("## 🎞️ Video Production Studio")
    st.caption("Join your generated clips and add narration and music.")

    st.markdown("""
    <div class="panel">
        <h3>Step 1 — Upload Your Clips</h3>
        <p>Upload clips in the order you want them to appear.</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded_files = st.file_uploader(
        "Upload MP4 / MOV / MKV clips",
        type=["mp4", "mov", "mkv"],
        accept_multiple_files=True
    )

    if st.button("Join Video Clips", use_container_width=True):

        if not uploaded_files:
            st.warning("Upload at least one video.")
        else:
            try:
                with st.spinner("Joining clips in 1080p..."):

                    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
                    temp_dir = tempfile.mkdtemp()
                    inputs = []

                    command = [ffmpeg, "-y"]

                    for i, uploaded in enumerate(uploaded_files):
                        path = os.path.join(temp_dir, f"clip_{i}.mp4")

                        with open(path, "wb") as f:
                            f.write(uploaded.getbuffer())

                        inputs.append(path)
                        command += ["-i", path]

                    filters = []
                    labels = []

                    for i in range(len(inputs)):
                        filters.append(
                            f"[{i}:v]scale=1920:1080:"
                            f"force_original_aspect_ratio=decrease,"
                            f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2,"
                            f"fps=30,setsar=1[v{i}]"
                        )
                        labels.append(f"[v{i}]")

                    filters.append(
                        "".join(labels)
                        + f"concat=n={len(inputs)}:v=1:a=0[outv]"
                    )

                    output_path = os.path.join(temp_dir, "joined.mp4")

                    command += [
                        "-filter_complex", ";".join(filters),
                        "-map", "[outv]",
                        "-c:v", "libx264",
                        "-preset", "veryfast",
                        "-crf", "20",
                        "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart",
                        output_path
                    ]

                    process = subprocess.run(
                        command, capture_output=True, text=True
                    )

                    if process.returncode != 0:
                        raise Exception(process.stderr[-2000:])

                    with open(output_path, "rb") as f:
                        st.session_state.joined_video = f.read()

                st.success("Your clips have been joined!")

            except Exception as e:
                st.error(f"Video processing error: {e}")

    if st.session_state.joined_video:
        st.markdown("### Joined Video")
        st.video(st.session_state.joined_video)

        st.download_button(
            "⬇️ Download Joined Video",
            st.session_state.joined_video,
            file_name="joined_video.mp4",
            mime="video/mp4"
        )

    st.markdown("---")

    st.markdown("""
    <div class="panel">
        <h3>Step 2 — Create Final Video</h3>
        <p>Add your Voice Studio narration and Music Studio audio.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("✨ Create Final Video", use_container_width=True):

        if not st.session_state.joined_video:
            st.warning("Join your video clips first.")
        elif not st.session_state.voice_file:
            st.warning("Generate narration in Voice Studio first.")
        elif not st.session_state.music_file:
            st.warning("Generate music in Music Studio first.")
        else:
            try:
                with st.spinner("Mixing final video..."):

                    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
                    temp_dir = tempfile.mkdtemp()

                    video_path = os.path.join(temp_dir, "video.mp4")
                    voice_path = os.path.join(temp_dir, "voice.mp3")
                    music_path = os.path.join(temp_dir, "music.wav")
                    output_path = os.path.join(temp_dir, "final.mp4")

                    with open(video_path, "wb") as f:
                        f.write(st.session_state.joined_video)

                    with open(voice_path, "wb") as f:
                        f.write(st.session_state.voice_file)

                    with open(music_path, "wb") as f:
                        f.write(st.session_state.music_file)

                    command = [
                        ffmpeg, "-y",
                        "-i", video_path,
                        "-i", voice_path,
                        "-stream_loop", "-1",
                        "-i", music_path,
                        "-filter_complex",
                        "[1:a]volume=1.0[a1];"
                        "[2:a]volume=0.18[a2];"
                        "[a1][a2]amix=inputs=2:duration=first:"
                        "dropout_transition=2[aout]",
                        "-map", "0:v",
                        "-map", "[aout]",
                        "-c:v", "copy",
                        "-c:a", "aac",
                        "-shortest",
                        "-movflags", "+faststart",
                        output_path
                    ]

                    process = subprocess.run(
                        command, capture_output=True, text=True
                    )

                    if process.returncode != 0:
                        raise Exception(process.stderr[-2000:])

                    with open(output_path, "rb") as f:
                        st.session_state.final_video = f.read()

                st.success("Final video created!")

            except Exception as e:
                st.error(f"Final video error: {e}")

    if st.session_state.final_video:
        st.markdown("### Your Final Video")
        st.video(st.session_state.final_video)

        st.download_button(
            "⬇️ Download Final MP4",
            st.session_state.final_video,
            file_name="final_story_video.mp4",
            mime="video/mp4",
            use_container_width=True
        )


# ==================================================
# MY PROJECTS
# ==================================================
elif selected == "My Projects":

    st.markdown("## 📁 My Projects")
    st.caption("Your recently created stories and production files.")

    search = st.session_state.search_text.lower().strip()

    projects = [
        p for p in st.session_state.projects
        if search in p["name"].lower()
        or search in p["category"].lower()
    ]

    if not projects:
        st.info("No projects found. Create your first project!")
    else:
        for i, project in enumerate(projects):
            with st.expander(
                f"📄 {project['name']}  •  {project['category']}"
            ):
                st.markdown(project["content"])
                st.download_button(
                    "⬇️ Download Project",
                    project["content"],
                    file_name=f"project_{i+1}.txt",
                    key=f"download_project_{i}"
                )


# ==================================================
# PROFILE
# ==================================================
elif selected == "My Profile":

    st.markdown("## 👤 My Profile")

    st.markdown("""
    <div class="hero">
        <div style="font-size:40px">👤</div>
        <h1>Your Creative Account</h1>
        <p>Manage your Story Studio AI account.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Account Details")

    p1, p2 = st.columns(2)

    with p1:
        st.markdown("<div class='panel'>"
                    "<div class='muted'>EMAIL ADDRESS</div>"
                    f"<h3 style='word-break:break-word'>{html.escape(user_email)}</h3>"
                    "</div>", unsafe_allow_html=True)

    with p2:
        st.markdown(
            f"<div class='panel'><div class='muted'>AVAILABLE CREDITS</div>"
            f"<h3>💎 {credits}</h3></div>",
            unsafe_allow_html=True
        )

    st.markdown("### Account Security")
    st.info(
        "Your login is managed through Supabase authentication. "
        "Profile photo and username editing are not enabled yet."
    )

    if st.button("Sign Out of Story Studio", use_container_width=True):
        logout()


# ==================================================
# FOOTER
# ==================================================
st.markdown("---")

st.markdown("""
<div style="text-align:center;padding:15px">
    <div style="font-size:17px;font-weight:800;color:#c7c5ff">
        🎬 STORY STUDIO AI
    </div>
    <div class="muted">
        CREATE • IMAGINE • ANIMATE
    </div>
    <div class="muted" style="margin-top:8px">
        Your creative world, powered by AI.
    </div>
</div>
""", unsafe_allow_html=True)
