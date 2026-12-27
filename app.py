
import streamlit as st
import os
import io
import wave
import asyncio
import tempfile
import subprocess
import numpy as np
import edge_tts
import imageio_ffmpeg

from google import genai
from supabase import create_client


# ==========================================
# 1. PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="Story Studio AI",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. PREMIUM UI DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background: #090b12;
    color: #f1f5f9;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

[data-testid="stSidebar"] {
    background: #10131d;
    border-right: 1px solid #252a3a;
}

[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

h1, h2, h3 {
    color: #f8fafc !important;
    font-weight: 650 !important;
}

p, label {
    color: #cbd5e1;
}

.stTextInput input,
.stTextArea textarea {
    background: #151a27 !important;
    color: white !important;
    border: 1px solid #30394c !important;
    border-radius: 12px !important;
}

.stSelectbox div[data-baseweb="select"] {
    background: #151a27;
    border-radius: 10px;
}

.stButton button,
.stDownloadButton button {
    background: linear-gradient(110deg, #2563eb, #7c3aed);
    color: white;
    border: 0;
    border-radius: 11px;
    min-height: 43px;
    font-weight: 600;
}

.stButton button:hover,
.stDownloadButton button:hover {
    border: 1px solid #818cf8;
    color: white;
    filter: brightness(1.12);
}

[data-testid="stMetric"] {
    background: #151a27;
    padding: 15px;
    border: 1px solid #30394c;
    border-radius: 14px;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: #111622;
    border: 1px solid #293247;
    border-radius: 15px;
}

hr {
    border-color: #252d40;
}

.stProgress > div > div {
    background: linear-gradient(90deg, #2563eb, #9333ea);
}

#MainMenu, footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.hero {
    padding: 35px;
    border-radius: 22px;
    background: linear-gradient(
        120deg,
        #151d35,
        #21163d,
        #111827
    );
    border: 1px solid #343b59;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 34px;
    margin-bottom: 8px;
}

.hero p {
    color: #cbd5e1;
    font-size: 15px;
}

.small-muted {
    color: #94a3b8;
    font-size: 13px;
}

.chat-user {
    background: #20283b;
    padding: 15px 18px;
    border-radius: 16px;
    margin: 12px 0;
}

.chat-ai {
    background: #141b2a;
    padding: 18px;
    border: 1px solid #30394c;
    border-radius: 16px;
    margin: 12px 0;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. SESSION STATE
# ==========================================

defaults = {
    "auth_user": None,
    "access_token": None,
    "refresh_token": None,
    "story": "",
    "characters": "",
    "scenes": "",
    "voice_bytes": None,
    "music_bytes": None,
    "final_video": None,
    "mixed_video": None,
    "current_credits": 0,
    "active_page": "AI Story Chat",
    "chat_history": [],
    "projects": [],
    "display_name": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# 4. SUPABASE CONNECTION
# ==========================================

try:
    supabase = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )
except Exception:
    st.error("Supabase connection failed. Check your Secrets.")
    st.stop()


# ==========================================
# 5. LOGIN / SIGNUP
# ==========================================

if st.session_state.auth_user is None:

    st.markdown("""
    <div class="hero">
        <h1>🎬 Story Studio AI</h1>
        <p>Your creative AI workspace for animated stories.</p>
    </div>
    """, unsafe_allow_html=True)

    login_tab, signup_tab = st.tabs(
        ["🔐 Login", "✨ Create Account"]
    )

    with login_tab:

        st.subheader("Welcome Back")

        email = st.text_input("Email Address", key="login_email")
        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login to Studio", use_container_width=True):

            try:
                response = supabase.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })

                st.session_state.auth_user = response.user

                if response.session:
                    st.session_state.access_token = (
                        response.session.access_token
                    )
                    st.session_state.refresh_token = (
                        response.session.refresh_token
                    )

                st.rerun()

            except Exception as e:
                st.error(f"Login failed: {e}")

    with signup_tab:

        st.subheader("Create Your Account")

        new_email = st.text_input("Your Email", key="signup_email")
        new_password = st.text_input(
            "Create Password",
            type="password",
            key="signup_password"
        )

        if st.button("Create Free Account", use_container_width=True):

            if not new_email.strip():
                st.warning("Enter your email.")

            elif len(new_password) < 8:
                st.warning("Password must contain at least 8 characters.")

            else:
                try:
                    response = supabase.auth.sign_up({
                        "email": new_email,
                        "password": new_password
                    })

                    if response.session:

                        st.session_state.auth_user = response.user
                        st.session_state.access_token = (
                            response.session.access_token
                        )
                        st.session_state.refresh_token = (
                            response.session.refresh_token
                        )

                        st.rerun()

                    else:
                        st.success(
                            "Account created. Verify your email, "
                            "then login."
                        )

                except Exception as e:
                    st.error(f"Signup failed: {e}")

    st.stop()


# ==========================================
# 6. RESTORE SESSION
# ==========================================

try:

    if (
        st.session_state.access_token
        and st.session_state.refresh_token
    ):

        supabase.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )

    else:
        st.session_state.auth_user = None
        st.rerun()

except Exception:
    st.session_state.auth_user = None
    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.rerun()


# ==========================================
# 7. LOAD CREDITS
# ==========================================

user_id = st.session_state.auth_user.id

try:

    result = (
        supabase.table("profiles")
        .select("credits")
        .eq("user_id", user_id)
        .execute()
    )

    if not result.data:
        st.error("Credit profile not found.")
        st.stop()

    current_credits = int(result.data[0]["credits"])
    st.session_state.current_credits = current_credits

except Exception as e:
    st.error(f"Credit loading failed: {e}")
    st.stop()


# ==========================================
# 8. GEMINI CONNECTION
# ==========================================

try:
    client = genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )

    MODEL = st.secrets.get(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )

except Exception:
    client = None
    MODEL = "gemini-3.5-flash-lite"


def ask_ai(prompt):

    if client is None:
        raise ValueError("Gemini API Key is missing.")

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text or "No response generated."


# ==========================================
# 9. CREDIT SYSTEM
# ==========================================

def deduct_credits(amount):

    try:

        result = supabase.rpc(
            "spend_credits",
            {"amount": amount}
        ).execute()

        if result.data is None:
            st.error("Credit deduction was not confirmed.")
            return None

        st.session_state.current_credits = int(result.data)
        return int(result.data)

    except Exception as e:
        st.error(f"Credit deduction failed: {e}")
        return None


# ==========================================
# 10. HELPER FUNCTIONS
# ==========================================

def reset_project():

    for key in [
        "story", "characters", "scenes"
    ]:
        st.session_state[key] = ""

    for key in [
        "voice_bytes", "music_bytes",
        "final_video", "mixed_video"
    ]:
        st.session_state[key] = None

    st.session_state.chat_history = []


def save_project():

    if not st.session_state.story:
        return

    st.session_state.projects.append({
        "story": st.session_state.story,
        "characters": st.session_state.characters,
        "scenes": st.session_state.scenes
    })


def create_music(style_name, minutes, volume):

    sample_rate = 22050
    count = sample_rate * minutes * 60

    t = np.arange(count, dtype=np.float32) / sample_rate

    frequencies = {
        "Horror": [55, 65.4, 82.4],
        "Happy": [261.6, 329.6, 392],
        "Emotional": [220, 261.6, 329.6],
        "Adventure": [110, 146.8, 196],
        "Fantasy": [261.6, 329.6, 392, 523.2]
    }

    audio = np.zeros(count, dtype=np.float32)

    for index, freq in enumerate(frequencies[style_name]):
        audio += (
            np.sin(2 * np.pi * freq * t)
            * (0.35 / (index + 1))
        )

    fade = min(sample_rate * 3, count // 2)

    envelope = np.ones(count, dtype=np.float32)
    envelope[:fade] = np.linspace(0, 1, fade)
    envelope[-fade:] = np.linspace(1, 0, fade)

    audio *= envelope
    audio *= volume / 100
    audio = np.clip(audio, -1, 1)

    buffer = io.BytesIO()

    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(
            (audio * 32767).astype(np.int16).tobytes()
        )

    return buffer.getvalue()


# ==========================================
# 11. PROFESSIONAL SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("""
    <div style="padding:10px 0 15px;">
        <h2 style="margin:0;">🎬 Story Studio</h2>
        <p class="small-muted">AI Creative Workspace</p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    if st.button("＋ New Story", use_container_width=True):
        reset_project()
        st.session_state.active_page = "AI Story Chat"
        st.rerun()

    st.markdown("### WORKSPACE")

    pages = [
        "AI Story Chat",
        "Character Studio",
        "Scene Studio",
        "Voice Studio",
        "Music Studio",
        "Video Studio",
        "My Projects",
        "My Profile",
        "Settings"
    ]

    selected_page = st.radio(
        "Navigation",
        pages,
        key="active_page",
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### YOUR ACCOUNT")

    st.metric("💎 Available Credits", current_credits)

    email = st.session_state.auth_user.email or "User"

    st.markdown(
        f"<p class='small-muted'>{email}</p>",
        unsafe_allow_html=True
    )

    if st.button("↪ Logout", use_container_width=True):

        try:
            supabase.auth.sign_out()
        except Exception:
            pass

        for key in [
            "auth_user", "access_token", "refresh_token"
        ]:
            st.session_state[key] = None

        st.rerun()


# ==========================================
# 12. TOP BRANDING
# ==========================================

st.markdown("""
<div style="display:flex;justify-content:space-between;
align-items:center;margin-bottom:20px;">
    <div>
        <span style="color:#a78bfa;font-size:13px;">
            YOUR AI CREATIVE WORKSPACE
        </span>
        <h2 style="margin:0;">Story Studio AI</h2>
    </div>
</div>
""", unsafe_allow_html=True)


# ==========================================
# 13. AI STORY CHAT
# ==========================================

if selected_page == "AI Story Chat":

    st.markdown("""
    <div class="hero">
        <h1>What story shall we create? ✨</h1>
        <p>
        Turn your imagination into animated stories,
        characters and video production scripts.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("⚙️ Story Preferences", expanded=True):

        col1, col2 = st.columns(2)

        with col1:
            language = st.selectbox(
                "Story Language",
                ["Hindi", "English"]
            )

            style = st.selectbox(
                "Animation Style",
                ["3D Pixar Style", "3D Cartoon", "3D Fantasy"]
            )

        with col2:
            duration = st.selectbox(
                "Video Duration",
                [1, 5, 10, 15]
            )

            audience = st.selectbox(
                "Audience",
                ["Children", "Family", "All Ages"]
            )

    st.markdown("### 💬 Create a New Story")

    topic = st.text_area(
        "Describe your story idea",
        placeholder=(
            "Example: A brave little rabbit saves "
            "his friends from a magical forest..."
        ),
        height=110,
        label_visibility="collapsed"
    )

    if st.button("✨ Generate Story", use_container_width=True):

        if not topic.strip():
            st.warning("Please enter a story idea.")

        elif current_credits < 2:
            st.warning("You need 2 credits.")

        else:

            prompt = f"""
Create an original engaging {language} story for {audience}.

Topic: {topic}
Animation style: {style}
Duration: {duration} minutes.

Requirements:
- Start with a powerful hook.
- Write an interesting beginning, middle and ending.
- Include narrator and character dialogues.
- Use simple language.
- Maintain consistent characters.
- Divide the story into scenes.
- Make it suitable for an animated YouTube video.
"""

            try:

                with st.spinner("✨ Creating your story..."):

                    new_story = ask_ai(prompt)

                    remaining = deduct_credits(2)

                    if remaining is not None:

                        st.session_state.story = new_story
                        st.session_state.characters = ""
                        st.session_state.scenes = ""
                        st.session_state.voice_bytes = None
                        st.session_state.music_bytes = None
                        st.session_state.final_video = None
                        st.session_state.mixed_video = None

                        st.session_state.chat_history.append({
                            "topic": topic,
                            "story": new_story
                        })

                        st.success("Your story is ready!")
                        st.rerun()

            except Exception as e:
                st.error(f"Story generation failed: {e}")

    if st.session_state.story:

        st.divider()
        st.markdown("### 📖 Your Generated Story")

        st.markdown(
            "<div class='chat-ai'>",
            unsafe_allow_html=True
        )

        st.text_area(
            "Generated Story",
            value=st.session_state.story,
            height=400,
            key="story_display"
        )

        st.download_button(
            "⬇️ Download Story",
            st.session_state.story,
            file_name="my_story.txt",
            use_container_width=True
        )

        st.markdown("</div>", unsafe_allow_html=True)

        if st.button("Save to My Projects"):
            save_project()
            st.success("Saved in this session's My Projects.")


# ==========================================
# 14. CHARACTER STUDIO
# ==========================================

elif selected_page == "Character Studio":

    st.markdown("""
    <div class="hero">
        <h1>🎨 Character Studio</h1>
        <p>Create consistent characters for your animated stories.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.story:

        if st.button("✨ Generate Character Designs"):

            if current_credits < 2:
                st.warning("You need 2 credits.")

            else:

                prompt = f"""
Identify every important character in this story.

For each character provide:
1. Name
2. Age
3. Appearance
4. Face, hair and clothing
5. Personality
6. Full-body English image generation prompt.

Style: 3D Pixar-style cartoon.
Keep the character appearance consistent.

Story:
{st.session_state.story}
"""

                try:

                    with st.spinner("Designing characters..."):

                        result = ask_ai(prompt)
                        remaining = deduct_credits(2)

                        if remaining is not None:
                            st.session_state.characters = result
                            st.rerun()

                except Exception as e:
                    st.error(str(e))

    else:
        st.info("First create a story in AI Story Chat.")

    if st.session_state.characters:

        st.subheader("Your Character Designs")

        st.text_area(
            "Character Prompts",
            value=st.session_state.characters,
            height=450
        )

        st.download_button(
            "⬇️ Download Character Prompts",
            st.session_state.characters,
            file_name="character_designs.txt"
        )


# ==========================================
# 15. SCENE STUDIO
# ==========================================

elif selected_page == "Scene Studio":

    st.markdown("""
    <div class="hero">
        <h1>🎥 Scene Production Studio</h1>
        <p>Convert your story into detailed video prompts.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.story:

        scene_duration = st.selectbox(
            "Scene Duration",
            [10, 30, 60],
            index=2
        )

        if st.button("✨ Generate All Scenes"):

            if current_credits < 3:
                st.warning("You need 3 credits.")

            else:

                prompt = f"""
Convert this story into a scene-by-scene video script.

Each scene should be around {scene_duration} seconds.

For each scene provide:
- Scene number and title
- Visual action
- Characters present
- Detailed English video prompt
- Camera movement
- Narrator dialogue
- Character dialogue
- Background music mood
- Sound effects
- Continuity instructions

Maintain character and location consistency.

CHARACTERS:
{st.session_state.characters}

STORY:
{st.session_state.story}
"""

                try:

                    with st.spinner("Creating scene prompts..."):

                        result = ask_ai(prompt)
                        remaining = deduct_credits(3)

                        if remaining is not None:
                            st.session_state.scenes = result
                            st.rerun()

                except Exception as e:
                    st.error(str(e))

    else:
        st.info("Generate a story first.")

    if st.session_state.scenes:

        st.subheader("Your Scene Production Script")

        st.text_area(
            "All Video Scenes",
            value=st.session_state.scenes,
            height=500
        )

        st.download_button(
            "⬇️ Download Scene Prompts",
            st.session_state.scenes,
            file_name="scene_prompts.txt"
        )


# ==========================================
# 16. VOICE STUDIO
# ==========================================

elif selected_page == "Voice Studio":

    st.markdown("""
    <div class="hero">
        <h1>🎙️ AI Voice Studio</h1>
        <p>Generate narration for your animated videos.</p>
    </div>
    """, unsafe_allow_html=True)

    voice_text = st.text_area(
        "Narrator Script",
        value=st.session_state.story,
        height=250,
        key="voice_script"
    )

    voice_type = st.selectbox(
        "Narrator Voice",
        ["Male Hindi Voice", "Female Hindi Voice"]
    )

    if st.button("🎙️ Generate AI Voice", use_container_width=True):

        if not voice_text.strip():
            st.warning("Enter narration text.")

        else:

            voice_name = (
                "hi-IN-MadhurNeural"
                if voice_type == "Male Hindi Voice"
                else "hi-IN-SwaraNeural"
            )

            async def make_voice():

                communicate = edge_tts.Communicate(
                    voice_text,
                    voice_name
                )

                audio_buffer = io.BytesIO()

                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        audio_buffer.write(chunk["data"])

                return audio_buffer.getvalue()

            try:

                with st.spinner("Generating voice..."):

                    st.session_state.voice_bytes = asyncio.run(
                        make_voice()
                    )

                st.success("Voice generated!")

            except Exception as e:
                st.error(str(e))

    if st.session_state.voice_bytes:

        st.audio(st.session_state.voice_bytes)

        st.download_button(
            "⬇️ Download Voice",
            st.session_state.voice_bytes,
            file_name="narration.mp3",
            mime="audio/mpeg"
        )


# ==========================================
# 17. MUSIC STUDIO
# ==========================================

elif selected_page == "Music Studio":

    st.markdown("""
    <div class="hero">
        <h1>🎵 Background Music Studio</h1>
        <p>Create simple background audio for your videos.</p>
    </div>
    """, unsafe_allow_html=True)

    music_style = st.selectbox(
        "Music Mood",
        ["Horror", "Happy", "Emotional", "Adventure", "Fantasy"]
    )

    music_duration = st.slider(
        "Duration in Minutes",
        1, 15, 5
    )

    music_volume = st.slider(
        "Music Volume",
        5, 100, 25
    )

    if st.button("🎼 Generate Music", use_container_width=True):

        try:

            with st.spinner("Creating background audio..."):

                st.session_state.music_bytes = create_music(
                    music_style,
                    music_duration,
                    music_volume
                )

            st.success("Music created!")

        except Exception as e:
            st.error(str(e))

    if st.session_state.music_bytes:

        st.audio(
            st.session_state.music_bytes,
            format="audio/wav"
        )

        st.download_button(
            "⬇️ Download Music",
            st.session_state.music_bytes,
            file_name="background_music.wav",
            mime="audio/wav"
        )


# ==========================================
# 18. VIDEO STUDIO
# ==========================================

elif selected_page == "Video Studio":

    st.markdown("""
    <div class="hero">
        <h1>🎞️ Video Production Studio</h1>
        <p>Upload clips, join scenes and export your final video.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("1. Upload Scene Videos")

    st.caption(
        "Name your clips in order: 01_scene.mp4, "
        "02_scene.mp4, 03_scene.mp4."
    )

    clips = st.file_uploader(
        "Upload Video Clips",
        type=["mp4", "mov"],
        accept_multiple_files=True
    )

    if st.button("🎬 Join All Video Clips"):

        if not clips:
            st.warning("Upload at least one video.")

        else:

            ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

            try:

                with st.spinner("Processing 1080p videos..."):

                    with tempfile.TemporaryDirectory() as temp:

                        normalized = []

                        sorted_clips = sorted(
                            clips,
                            key=lambda x: x.name.lower()
                        )

                        for index, clip in enumerate(sorted_clips):

                            source = os.path.join(
                                temp, f"source_{index}.mp4"
                            )

                            target = os.path.join(
                                temp, f"clip_{index}.mp4"
                            )

                            with open(source, "wb") as file:
                                file.write(clip.getvalue())

                            command = [
                                ffmpeg, "-y",
                                "-i", source,
                                "-vf",
                                "scale=1920:1080:force_original_aspect_ratio=decrease,"
                                "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,"
                                "setsar=1,fps=30",
                                "-an",
                                "-c:v", "libx264",
                                "-preset", "ultrafast",
                                "-pix_fmt", "yuv420p",
                                target
                            ]

                            result = subprocess.run(
                                command,
                                capture_output=True,
                                text=True,
                                timeout=900
                            )

                            if result.returncode != 0:
                                raise Exception(result.stderr[-2000:])

                            normalized.append(target)

                        list_path = os.path.join(temp, "clips.txt")

                        with open(list_path, "w") as file:
                            for path in normalized:
                                file.write(f"file '{path}'\n")

                        output = os.path.join(temp, "joined.mp4")

                        result = subprocess.run(
                            [
                                ffmpeg, "-y",
                                "-f", "concat",
                                "-safe", "0",
                                "-i", list_path,
                                "-c", "copy",
                                "-movflags", "+faststart",
                                output
                            ],
                            capture_output=True,
                            text=True,
                            timeout=1800
                        )

                        if result.returncode != 0:
                            raise Exception(result.stderr[-2000:])

                        with open(output, "rb") as file:
                            st.session_state.final_video = file.read()

                st.success("Video clips joined!")

            except Exception as e:
                st.error(f"Video processing failed: {e}")

    if st.session_state.final_video:

        st.subheader("Joined Video Preview")

        st.video(st.session_state.final_video)

        st.download_button(
            "⬇️ Download Joined Video",
            st.session_state.final_video,
            file_name="joined_video_1080p.mp4",
            mime="video/mp4"
        )

    st.divider()

    st.subheader("2. Final Video Maker")

    uploaded_voice = st.file_uploader(
        "Upload Narrator Audio (Optional)",
        type=["mp3", "wav"],
        key="mix_voice"
    )

    uploaded_music = st.file_uploader(
        "Upload Background Music (Optional)",
        type=["mp3", "wav"],
        key="mix_music"
    )

    voice_level = st.slider(
        "Narrator Volume",
        50, 150, 100
    )

    music_level = st.slider(
        "Music Volume",
        0, 100, 20
    )

    if st.button("🚀 Create Final Video"):

        voice_data = (
            uploaded_voice.getvalue()
            if uploaded_voice
            else st.session_state.voice_bytes
        )

        music_data = (
            uploaded_music.getvalue()
            if uploaded_music
            else st.session_state.music_bytes
        )

        if not st.session_state.final_video:
            st.warning("Join your video clips first.")

        elif not voice_data:
            st.warning("Generate or upload narration first.")

        elif not music_data:
            st.warning("Generate or upload music first.")

        else:

            ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

            try:

                with st.spinner("Creating your final video..."):

                    with tempfile.TemporaryDirectory() as temp:

                        video_path = os.path.join(temp, "video.mp4")
                        voice_path = os.path.join(temp, "voice.mp3")
                        music_path = os.path.join(temp, "music.wav")
                        output_path = os.path.join(temp, "final.mp4")

                        with open(video_path, "wb") as file:
                            file.write(st.session_state.final_video)

                        with open(voice_path, "wb") as file:
                            file.write(voice_data)

                        with open(music_path, "wb") as file:
                            file.write(music_data)

                        command = [
                            ffmpeg, "-y",
                            "-i", video_path,
                            "-i", voice_path,
                            "-stream_loop", "-1",
                            "-i", music_path,
                            "-filter_complex",
                            f"[1:a]volume={voice_level/100}[voice];"
                            f"[2:a]volume={music_level/100}[music];"
                            "[voice][music]amix=inputs=2:duration=longest:"
                            "dropout_transition=2[audio]",
                            "-map", "0:v:0",
                            "-map", "[audio]",
                            "-c:v", "libx264",
                            "-preset", "ultrafast",
                            "-pix_fmt", "yuv420p",
                            "-c:a", "aac",
                            "-b:a", "192k",
                            "-shortest",
                            "-movflags", "+faststart",
                            output_path
                        ]

                        result = subprocess.run(
                            command,
                            capture_output=True,
                            text=True,
                            timeout=1800
                        )

                        if result.returncode != 0:
                            raise Exception(result.stderr[-2500:])

                        with open(output_path, "rb") as file:
                            st.session_state.mixed_video = file.read()

                st.success("Final video is ready!")

            except Exception as e:
                st.error(f"Final video failed: {e}")

    if st.session_state.mixed_video:

        st.subheader("Final Video Preview")

        st.video(st.session_state.mixed_video)

        st.download_button(
            "⬇️ Download Final Video",
            st.session_state.mixed_video,
            file_name="Final_Story_Video.mp4",
            mime="video/mp4",
            use_container_width=True
        )


# ==========================================
# 19. MY PROJECTS
# ==========================================

elif selected_page == "My Projects":

    st.markdown("""
    <div class="hero">
        <h1>📁 My Projects</h1>
        <p>Your recently saved stories in this session.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.projects:

        for index, project in enumerate(
            reversed(st.session_state.projects)
        ):

            with st.expander(f"📖 Project {len(st.session_state.projects)-index}"):

                st.write(project["story"])

                if project["characters"]:
                    st.caption("Character designs saved.")

                if project["scenes"]:
                    st.caption("Scene prompts saved.")

    else:
        st.info(
            "No projects saved yet. Generate a story "
            "and select Save to My Projects."
        )


# ==========================================
# 20. PROFILE
# ==========================================

elif selected_page == "My Profile":

    st.markdown("""
    <div class="hero">
        <h1>👤 My Profile</h1>
        <p>Manage your Story Studio account.</p>
    </div>
    """, unsafe_allow_html=True)

    email = st.session_state.auth_user.email or "User"

    initials = email[:1].upper()

    st.markdown(
        f"""
        <div style="background:#151a27;border:1px solid #30394c;
        border-radius:20px;padding:30px;text-align:center;">
            <div style="width:85px;height:85px;border-radius:50%;
            background:linear-gradient(135deg,#2563eb,#9333ea);
            margin:auto;display:flex;align-items:center;
            justify-content:center;font-size:35px;font-weight:bold;">
                {initials}
            </div>
            <h2 style="margin-top:15px;">{email}</h2>
            <p class="small-muted">Story Studio Member</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("💎 Available Credits", current_credits)

    with col2:
        st.metric("📁 Session Projects", len(st.session_state.projects))

    st.divider()

    st.subheader("Account Information")

    st.write("**Email:**", email)
    st.write("**User ID:**", user_id)

    st.info(
        "Your profile currently uses your account email "
        "and an automatically generated avatar. "
        "Persistent profile photo and username editing "
        "will require an additional profile setup."
    )


# ==========================================
# 21. SETTINGS
# ==========================================

elif selected_page == "Settings":

    st.markdown("""
    <div class="hero">
        <h1>⚙️ Settings</h1>
        <p>Manage your workspace preferences.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Workspace")

    st.write("Theme: Premium Dark")
    st.write("AI Model:", MODEL)

    st.subheader("Account")

    st.write("Email:", st.session_state.auth_user.email)

    st.caption(
        "More account and personalization settings "
        "will be added in future updates."
    )


# ==========================================
# 22. FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:20px;">
    <p style="color:#64748b;font-size:13px;">
        🎬 Story Studio AI · Create Beyond Imagination
    </p>
    <p style="color:#475569;font-size:11px;">
        AI-powered creative workspace
    </p>
</div>
""", unsafe_allow_html=True)
