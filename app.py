
import streamlit as st
import os
import io
import re
import wave
import asyncio
import tempfile
import subprocess
import numpy as np
import edge_tts
import imageio_ffmpeg
from google import genai
from supabase import create_client

# =========================================
# PAGE CONFIG
# =========================================
st.set_page_config(
    page_title="Story Studio AI",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================
# PREMIUM DARK UI
# =========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background:
    radial-gradient(ellipse at 10% 0%, #21164a 0%, transparent 35%),
    radial-gradient(ellipse at 90% 10%, #102c54 0%, transparent 35%),
    #080b16;
    color: #f5f7ff;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#10152b,#090d1b);
    border-right: 1px solid #252d49;
}
[data-testid="stSidebar"] * {
    color: #e5e9ff;
}
.block-container {
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}
h1, h2, h3 {
    color: #ffffff !important;
}
p, label {
    color: #b9c2dc;
}
.stButton > button {
    background: linear-gradient(100deg,#7654f6,#398bff);
    color: white;
    border: 0;
    border-radius: 11px;
    font-weight: 700;
    min-height: 43px;
    transition: 0.2s;
}
.stButton > button:hover {
    border: 1px solid #a99aff;
    box-shadow: 0 0 22px #7154f655;
    color: white;
}
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] {
    background: #11182b !important;
    color: white !important;
    border: 1px solid #293454 !important;
    border-radius: 10px !important;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
}
.stTabs [data-baseweb="tab"] {
    background: #141b30;
    border-radius: 9px;
    color: #dce2ff;
}
.stTabs [aria-selected="true"] {
    background: #5540a5 !important;
}
div[data-testid="stMetric"] {
    background: linear-gradient(145deg,#171e36,#111629);
    border: 1px solid #303a5c;
    padding: 20px;
    border-radius: 16px;
}
div[data-testid="stMetricValue"] {
    color: #ffffff;
}
.stProgress > div > div {
    background: linear-gradient(90deg,#7755fa,#3c9cff);
}
hr {
    border-color: #27314d;
}
.card {
    background: linear-gradient(145deg,#171e36dd,#111629dd);
    border: 1px solid #303a5c;
    border-radius: 17px;
    padding: 22px;
    margin-bottom: 15px;
}
.hero {
    background: linear-gradient(115deg,#30216b,#173d70);
    border: 1px solid #6556ae;
    padding: 30px;
    border-radius: 20px;
    margin-bottom: 25px;
}
.hero h1 {
    font-size: 34px;
    margin-bottom: 8px;
}
.small-muted {
    color: #9da9c9;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)

# =========================================
# SESSION STATE
# =========================================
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
    "search": ""
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =========================================
# SECRETS AND CONNECTIONS
# =========================================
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
    except Exception as e:
        st.error("Supabase connection error. Check your app Secrets.")

# =========================================
# AUTHENTICATION
# =========================================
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
    left, center, right = st.columns([1, 1.5, 1])
    with center:
        st.markdown("""
        <div class="hero" style="text-align:center">
            <h1>🎬 Story Studio AI</h1>
            <p>Your AI-powered cartoon story production studio.</p>
        </div>
        """, unsafe_allow_html=True)

        if not supabase:
            st.error("Supabase configuration missing. Check Streamlit Secrets.")
            st.stop()

        tab1, tab2 = st.tabs(["Login", "Create Account"])

        with tab1:
            email = st.text_input("Email address", key="login_email")
            password = st.text_input(
                "Password", type="password", key="login_password"
            )
            if st.button("Login to Studio", use_container_width=True):
                try:
                    result = supabase.auth.sign_in_with_password({
                        "email": email,
                        "password": password
                    })
                    save_auth_session(result.session, result.user)
                    st.success("Login successful!")
                    st.rerun()
                except Exception as e:
                    st.error("Login failed. Check your email and password.")

        with tab2:
            new_email = st.text_input("Email address", key="signup_email")
            new_password = st.text_input(
                "Create password", type="password", key="signup_password"
            )
            if st.button("Create Account", use_container_width=True):
                try:
                    result = supabase.auth.sign_up({
                        "email": new_email,
                        "password": new_password
                    })
                    if result.session and result.user:
                        save_auth_session(result.session, result.user)
                        st.success("Account created!")
                        st.rerun()
                    else:
                        st.success(
                            "Account created. Check your email for confirmation, "
                            "then return and login."
                        )
                except Exception as e:
                    st.error("Account creation failed. Please try again.")

# =========================================
# CREDIT SYSTEM
# =========================================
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

# =========================================
# GEMINI
# =========================================
def get_gemini():
    if not GEMINI_API_KEY:
        st.error("GEMINI_API_KEY is missing in Streamlit Secrets.")
        return None
    try:
        return genai.Client(api_key=GEMINI_API_KEY)
    except Exception as e:
        st.error("Gemini connection could not be created.")
        return None

def ask_gemini(prompt):
    client = get_gemini()
    if not client:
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

def save_project(name, content, category):
    st.session_state.projects.insert(0, {
        "name": name,
        "content": content,
        "category": category
    })

# =========================================
# SIDEBAR
# =========================================
if not st.session_state.auth_user:
    login_screen()
    st.stop()

if not restore_session():
    login_screen()
    st.stop()

credits = get_credits()

with st.sidebar:
    st.markdown("""
    <div style="padding:12px 5px 25px">
        <h2 style="margin:0">🎬 Story Studio</h2>
        <div class="small-muted">AI CREATIVE WORKSPACE</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### WORKSPACE")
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

    selected = st.radio(
        "Navigation",
        pages,
        key="page",
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown(f"### 💎 {credits} Credits")
    st.progress(min(credits / 100, 1.0))
    st.caption("Your available credits")

    st.divider()
    st.caption(st.session_state.auth_user["email"])
    if st.button("↪ Logout", use_container_width=True):
        logout()

# =========================================
# TOP HEADER
# =========================================
top1, top2 = st.columns([3, 1])
with top1:
    st.markdown(
        f"<div class='small-muted'>STORY STUDIO AI / {selected.upper()}</div>",
        unsafe_allow_html=True
    )
with top2:
    st.markdown(
        f"<div style='text-align:right'>💎 <b>{credits} Credits</b></div>",
        unsafe_allow_html=True
    )

st.divider()

# =========================================
# DASHBOARD
# =========================================
if selected == "Dashboard":
    st.markdown("""
    <div class="hero">
        <h1>Welcome to Story Studio AI ✨</h1>
        <p>Create amazing 3D cartoon stories with AI.
        Turn your imagination into animated stories.</p>
    </div>
    """, unsafe_allow_html=True)

    a, b, c = st.columns(3)
    a.metric("💎 Available Credits", credits)
    b.metric("📖 Stories Created", st.session_state.total_stories)
    c.metric("📁 My Projects", len(st.session_state.projects))

    st.markdown("## 🚀 Quick Create")
    q1, q2, q3 = st.columns(3)

    with q1:
        st.markdown(
            "<div class='card'><h3>📖 AI Story</h3>"
            "<p>Generate creative stories with Gemini.</p></div>",
            unsafe_allow_html=True
        )
        if st.button("Create Story", key="quick_story", use_container_width=True):
            st.session_state.page = "AI Story"
            st.rerun()

    with q2:
        st.markdown(
            "<div class='card'><h3>🧑 Character Studio</h3>"
            "<p>Design consistent cartoon characters.</p></div>",
            unsafe_allow_html=True
        )
        if st.button("Design Characters", use_container_width=True):
            st.session_state.page = "Character Studio"
            st.rerun()

    with q3:
        st.markdown(
            "<div class='card'><h3>🎞️ Video Studio</h3>"
            "<p>Join your clips and create final video.</p></div>",
            unsafe_allow_html=True
        )
        if st.button("Open Video Studio", use_container_width=True):
            st.session_state.page = "Video Studio"
            st.rerun()

    st.markdown("## 🗂️ Recent Projects")
    if st.session_state.projects:
        for project in st.session_state.projects[:5]:
            st.markdown(
                f"<div class='card'><b>{project['name']}</b>"
                f"<div class='small-muted'>{project['category']}</div></div>",
                unsafe_allow_html=True
            )
    else:
        st.info("Your projects will appear here after you create them.")

# =========================================
# AI STORY
# =========================================
elif selected == "AI Story":
    st.title("📖 AI Story Generator")
    st.caption("Create engaging stories for your YouTube channel.")

    with st.container():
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
            "What story do you want to create?",
            placeholder="Example: A brave little dog saves a village..."
        )

        if st.button("✨ Generate Story", use_container_width=True):
            if not topic.strip():
                st.warning("Please enter a story topic.")
            elif credits < 2:
                st.error("You do not have enough credits.")
            else:
                with st.spinner("Creating your story..."):
                    prompt = f"""
                    Write an original, engaging YouTube story.
                    Topic: {topic}
                    Language: {language}
                    Animation style: {style}
                    Duration: {duration}
                    Audience: {audience}

                    Requirements:
                    - Strong opening hook.
                    - Interesting beginning, middle and ending.
                    - Natural narration and character dialogues.
                    - Emotional and engaging storytelling.
                    - Write in the selected language.
                    - Divide into clear scenes.
                    - Make it suitable for the selected audience.
                    """
                    result = ask_gemini(prompt)
                    if result:
                        ok, message = spend_credits(2)
                        if ok:
                            st.session_state.story = result
                            st.session_state.total_stories += 1
                            save_project(
                                topic[:50], result, "AI Story"
                            )
                            st.success("Story created successfully!")
                            st.rerun()
                        else:
                            st.error(f"Credit deduction failed: {message}")

    if st.session_state.story:
        st.markdown("## Your Generated Story")
        st.markdown(st.session_state.story)
        st.download_button(
            "⬇️ Download Story",
            st.session_state.story,
            file_name="story.txt",
            use_container_width=True
        )

# =========================================
# CHARACTER STUDIO
# =========================================
elif selected == "Character Studio":
    st.title("🧑 Character Design Studio")
    st.caption("Create detailed character descriptions and image prompts.")

    story_for_character = st.text_area(
        "Paste your story or describe your characters",
        value=st.session_state.story[:4000]
    )

    style = st.selectbox(
        "Character Style",
        ["3D Pixar Style", "3D Cartoon", "3D Fantasy"],
        key="character_style"
    )

    if st.button("🎨 Generate Character Designs", use_container_width=True):
        if not story_for_character.strip():
            st.warning("Enter your story first.")
        elif credits < 1:
            st.error("Not enough credits.")
        else:
            with st.spinner("Designing characters..."):
                result = ask_gemini(f"""
                Analyze this story and create a character design sheet.
                Style: {style}
                Story: {story_for_character}

                For every character include:
                1. Character name
                2. Age and role
                3. Face, hair and body details
                4. Clothing and colors
                5. Personality
                6. English AI image generation prompt.
                Maintain the same appearance in every scene.
                """)
                if result:
                    ok, message = spend_credits(1)
                    if ok:
                        st.session_state.characters = result
                        save_project("Character Designs", result, "Characters")
                        st.rerun()
                    else:
                        st.error(f"Credit deduction failed: {message}")

    if st.session_state.characters:
        st.markdown("## Character Designs")
        st.markdown(st.session_state.characters)
        st.download_button(
            "⬇️ Download Character Prompts",
            st.session_state.characters,
            file_name="characters.txt"
        )

# =========================================
# SCENE STUDIO
# =========================================
elif selected == "Scene Studio":
    st.title("🎬 Scene-by-Scene Studio")

    story_input = st.text_area(
        "Paste your complete story",
        value=st.session_state.story[:5000],
        height=180
    )
    scene_duration = st.selectbox(
        "Duration of each scene",
        ["10 seconds", "30 seconds", "60 seconds"]
    )
    scene_style = st.selectbox(
        "Video style",
        ["3D Pixar Style", "3D Cartoon", "3D Fantasy"],
        key="scene_style"
    )

    if st.button("🎞️ Generate Scene Prompts", use_container_width=True):
        if not story_input.strip():
            st.warning("Paste your story first.")
        elif credits < 2:
            st.error("Not enough credits.")
        else:
            with st.spinner("Creating scene production plan..."):
                result = ask_gemini(f"""
                Convert this story into a detailed scene-by-scene video plan.
                Animation style: {scene_style}
                Each scene duration: {scene_duration}

                For every scene include:
                - Scene number and duration
                - Location and background
                - Characters and their actions
                - English video generation prompt
                - Camera movement and angle
                - Narrator dialogue
                - Character dialogues
                - Background music mood
                - Sound effects
                - Continuity instructions

                Maintain consistent characters, clothes and locations.
                Story:
                {story_input}
                """)
                if result:
                    ok, message = spend_credits(2)
                    if ok:
                        st.session_state.scenes = result
                        save_project("Scene Prompts", result, "Scenes")
                        st.rerun()
                    else:
                        st.error(f"Credit deduction failed: {message}")

    if st.session_state.scenes:
        st.markdown("## Production Plan")
        st.markdown(st.session_state.scenes)
        st.download_button(
            "⬇️ Download Scene Prompts",
            st.session_state.scenes,
            file_name="scene_prompts.txt"
        )

# =========================================
# VOICE STUDIO
# =========================================
elif selected == "Voice Studio":
    st.title("🎙️ Hindi AI Voice Studio")
    st.caption("Convert your narration into an audio file.")

    narration = st.text_area(
        "Paste narrator dialogue or story",
        value=st.session_state.story[:4000],
        height=220
    )
    voice = st.selectbox(
        "Choose Voice",
        ["Male - Madhur", "Female - Swara"]
    )
    rate = st.selectbox("Speaking Speed", ["-10%", "+0%", "+10%"])

    if st.button("Generate Voice", use_container_width=True):
        if not narration.strip():
            st.warning("Please enter narration.")
        else:
            voice_id = (
                "hi-IN-MadhurNeural"
                if voice.startswith("Male")
                else "hi-IN-SwaraNeural"
            )
            async def create_voice():
                communicate = edge_tts.Communicate(
                    narration, voice_id, rate=rate
                )
                await communicate.save("narration.mp3")

            try:
                with st.spinner("Generating voice..."):
                    asyncio.run(create_voice())
                with open("narration.mp3", "rb") as f:
                    st.session_state.voice_file = f.read()
                st.success("Voice generated!")
            except Exception as e:
                st.error(f"Voice generation error: {e}")

    if st.session_state.voice_file:
        st.audio(st.session_state.voice_file, format="audio/mp3")
        st.download_button(
            "⬇️ Download Voice",
            st.session_state.voice_file,
            file_name="narration.mp3",
            mime="audio/mpeg"
        )

# =========================================
# MUSIC STUDIO
# =========================================
elif selected == "Music Studio":
    st.title("🎵 Background Music Studio")
    st.caption("Generate simple synthesized background audio.")

    mood = st.selectbox(
        "Music Mood",
        ["Happy", "Horror", "Emotional", "Adventure", "Fantasy"]
    )
    music_duration = st.slider("Duration in seconds", 10, 120, 30)

    if st.button("Generate Background Music", use_container_width=True):
        sample_rate = 22050
        duration_seconds = music_duration
        t = np.linspace(
            0, duration_seconds,
            int(sample_rate * duration_seconds),
            endpoint=False
        )

        notes = {
            "Happy": [261.63, 329.63, 392.00],
            "Horror": [55, 58.27, 65.41],
            "Emotional": [220, 261.63, 329.63],
            "Adventure": [196, 293.66, 392],
            "Fantasy": [261.63, 349.23, 440]
        }
        frequencies = notes[mood]
        audio = sum(
            np.sin(2 * np.pi * f * t) for f in frequencies
        ) / len(frequencies)

        fade = np.minimum(
            np.minimum(t / 2, (duration_seconds - t) / 2), 1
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
        st.success("Background audio generated!")

    if st.session_state.music_file:
        st.audio(st.session_state.music_file, format="audio/wav")
        st.download_button(
            "⬇️ Download Music",
            st.session_state.music_file,
            file_name="background_music.wav",
            mime="audio/wav"
        )

# =========================================
# VIDEO STUDIO
# =========================================
elif selected == "Video Studio":
    st.title("🎞️ Video Production Studio")
    st.caption("Upload generated clips, join them and add narration/music.")

    st.markdown("### 1. Upload Your Video Clips")
    st.info(
        "Upload clips in the order you want them to appear. "
        "The app joins uploaded clips; it does not generate video clips itself."
    )

    uploaded_files = st.file_uploader(
        "Upload video clips",
        type=["mp4", "mov", "mkv"],
        accept_multiple_files=True
    )

    if st.button("Join Video Clips", use_container_width=True):
        if not uploaded_files:
            st.warning("Upload at least one video clip.")
        else:
            try:
                with st.spinner("Joining and converting clips to 1080p..."):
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
                        command,
                        capture_output=True,
                        text=True
                    )
                    if process.returncode != 0:
                        raise Exception(process.stderr[-2000:])

                    with open(output_path, "rb") as f:
                        st.session_state.joined_video = f.read()

                    st.success("Video clips joined successfully!")
            except Exception as e:
                st.error(f"Video processing error: {e}")

    if st.session_state.joined_video:
        st.markdown("### 2. Joined Video")
        st.video(st.session_state.joined_video)
        st.download_button(
            "⬇️ Download Joined Video",
            st.session_state.joined_video,
            file_name="joined_video.mp4",
            mime="video/mp4"
        )

    st.divider()
    st.markdown("### 3. Create Final Video")

    st.caption(
        "Add the voice from Voice Studio and music from Music Studio. "
        "Original clip audio is not retained in the joined video."
    )

    if st.button("🎬 Create Final Video", use_container_width=True):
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
                        command,
                        capture_output=True,
                        text=True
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

# =========================================
# MY PROJECTS
# =========================================
elif selected == "My Projects":
    st.title("📁 My Projects")
    st.caption("Your projects created during this app session.")

    if not st.session_state.projects:
        st.info("No projects yet. Create your first story!")
    else:
        for i, project in enumerate(st.session_state.projects):
            with st.expander(
                f"📄 {project['name']} — {project['category']}"
            ):
                st.text(project["content"])
                st.download_button(
                    "Download",
                    project["content"],
                    file_name=f"project_{i+1}.txt",
                    key=f"project_download_{i}"
                )

# =========================================
# PROFILE
# =========================================
elif selected == "My Profile":
    st.title("👤 My Profile")
    user = st.session_state.auth_user

    st.markdown("""
    <div class="hero">
        <h1>👤 Your Studio Profile</h1>
        <p>Manage your account and check your available credits.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Account Information")
    st.write("**Email:**", user["email"])
    st.write("**User ID:**", user["id"])
    st.metric("💎 Available Credits", credits)

    st.info(
        "Your account is managed securely through Supabase. "
        "Profile photo and username editing are not enabled yet."
    )

    if st.button("Logout from Account"):
        logout()

# =========================================
# FOOTER
# =========================================
st.divider()
st.markdown(
    "<div style='text-align:center;color:#7783a5;font-size:12px'>"
    "STORY STUDIO AI • CREATE • IMAGINE • ANIMATE"
    "</div>",
    unsafe_allow_html=True
)
