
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


# =====================================
# 1. PAGE SETTINGS
# =====================================
st.set_page_config(
    page_title="AI 3D Cartoon Story Studio",
    page_icon="🎬",
    layout="wide"
)

# =====================================
# PROFESSIONAL DARK UI
# =====================================
st.markdown("""
<style>

/* Main background */
.stApp {
    background: #0b0d12;
    color: #f1f5f9;
}

/* Main content width and spacing */
.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 5rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #11141c;
    border-right: 1px solid #252a36;
}

[data-testid="stSidebar"] * {
    color: #e5e7eb;
}

/* Headings */
h1, h2, h3 {
    color: #f8fafc !important;
    font-weight: 650 !important;
}

/* Paragraphs */
p, label, .stMarkdown {
    color: #cbd5e1;
}

/* Inputs */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background: #171b25 !important;
    color: #ffffff !important;
    border: 1px solid #303747 !important;
    border-radius: 10px !important;
}

/* Buttons */
.stButton button,
.stDownloadButton button {
    background: #2563eb;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 0.65rem 1rem;
    font-weight: 600;
    transition: 0.2s;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background: #1d4ed8;
    color: white;
    border: none;
}

/* Cards and containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #121722;
    border: 1px solid #252d3b;
    border-radius: 14px;
}

/* Dividers */
hr {
    border-color: #252a36;
}

/* Metrics */
[data-testid="stMetric"] {
    background: #171b25;
    border: 1px solid #303747;
    padding: 14px;
    border-radius: 12px;
}

/* Hide Streamlit branding */
#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# =====================================
# 2. SUPABASE CONNECTION
# =====================================
try:
    supabase = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )
except Exception as e:
    st.error(f"Supabase connection error: {e}")
    st.stop()


# =====================================
# 3. SESSION STATE
# =====================================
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
    "current_credits": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================
# 4. LOGIN / SIGNUP
# =====================================
if st.session_state.auth_user is None:

    st.title("🔐 Welcome to AI Story Studio")

    login_tab, signup_tab = st.tabs(
        ["Login", "Create Account"]
    )

    with login_tab:

        login_email = st.text_input(
            "Email Address",
            key="login_email"
        )

        login_password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):

            try:
                response = supabase.auth.sign_in_with_password({
                    "email": login_email,
                    "password": login_password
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

        signup_email = st.text_input(
            "Your Email",
            key="signup_email"
        )

        signup_password = st.text_input(
            "Create Password",
            type="password",
            key="signup_password"
        )

        if st.button("Create Account", use_container_width=True):

            if not signup_email.strip():
                st.warning("Enter your email address.")

            elif len(signup_password) < 8:
                st.warning("Password must be at least 8 characters.")

            else:
                try:
                    response = supabase.auth.sign_up({
                        "email": signup_email,
                        "password": signup_password
                    })

                    if response.session:

                        st.session_state.auth_user = response.user
                        st.session_state.access_token = (
                            response.session.access_token
                        )
                        st.session_state.refresh_token = (
                            response.session.refresh_token
                        )

                        st.success("Account created!")
                        st.rerun()

                    else:
                        st.success(
                            "Account created! Check your email "
                            "to verify your account, then Login."
                        )

                except Exception as e:
                    st.error(f"Signup failed: {e}")

    st.stop()


# =====================================
# 5. RESTORE SUPABASE SESSION
# =====================================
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
        st.error("Login session expired. Please login again.")

        st.session_state.auth_user = None
        st.rerun()

except Exception as e:

    st.error(f"Session restore failed: {e}")
    st.session_state.auth_user = None
    st.rerun()


# =====================================
# 6. LOAD USER CREDITS
# =====================================
user_id = st.session_state.auth_user.id

try:

    credit_result = (
        supabase.table("profiles")
        .select("credits")
        .eq("user_id", user_id)
        .execute()
    )

    if not credit_result.data:
        st.error("Your credit profile was not found.")
        st.stop()

    current_credits = int(
        credit_result.data[0]["credits"]
    )

    st.session_state.current_credits = current_credits

except Exception as e:

    st.error(f"Could not load credits: {e}")
    st.stop()


# =====================================
# 7. SIDEBAR ACCOUNT
# =====================================
st.sidebar.success(
    f"Logged in: {st.session_state.auth_user.email}"
)

st.sidebar.metric(
    "💎 Your Free Credits",
    current_credits
)

if st.sidebar.button("Logout"):

    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    for key in [
        "auth_user",
        "access_token",
        "refresh_token"
    ]:
        st.session_state[key] = None

    st.rerun()


# =====================================
# 8. GEMINI SETUP
# =====================================
try:

    API_KEY = st.secrets["GEMINI_API_KEY"]

    MODEL = st.secrets.get(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )

    client = genai.Client(api_key=API_KEY)

except Exception:

    client = None
    MODEL = "gemini-3.5-flash-lite"


def ask_ai(prompt):

    if client is None:
        raise ValueError(
            "Gemini API Key missing. Check Streamlit Secrets."
        )

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text or "No response received."


# =====================================
# 9. CREDIT DEDUCTION
# =====================================
def deduct_credits(amount):

    try:

        result = supabase.rpc(
            "spend_credits",
            {"amount": amount}
        ).execute()

        if result.data is None:
            st.error("Credit deduction was not confirmed.")
            return None

        return int(result.data)

    except Exception as e:

        st.error(f"Credit deduction failed: {e}")
        return None


# =====================================
# 10. MAIN APP
# =====================================
st.title("🎬 AI 3D Cartoon Story Studio")

st.caption(
    "Create stories, characters, Hindi voice "
    "and complete videos in one place."
)


# =====================================
# 11. STORY SETTINGS
# =====================================
st.sidebar.header("⚙️ Story Settings")

language = st.sidebar.selectbox(
    "Story Language",
    ["Hindi", "English"]
)

style = st.sidebar.selectbox(
    "Animation Style",
    ["3D Pixar Style", "3D Cartoon", "3D Fantasy"]
)

duration = st.sidebar.selectbox(
    "Video Duration",
    [1, 5, 10, 15]
)

audience = st.sidebar.selectbox(
    "Audience",
    ["Children", "Family", "All Ages"]
)


# =====================================
# 12. STORY GENERATOR
# =====================================
st.header("📖 1. AI Story Generator")

st.caption("Cost: 2 Credits per successful story.")

topic = st.text_input(
    "Enter your story topic",
    placeholder="Example: The magical forest and the brave rabbit"
)

if st.button(
    "✨ Generate Story",
    use_container_width=True
):

    if not topic.strip():

        st.warning("Please enter a story topic.")

    elif current_credits < 2:

        st.warning("You need at least 2 credits.")

    else:

        prompt = f"""
Create an engaging original {language} story for {audience}.

Topic: {topic}
Animation style: {style}
Target video duration: {duration} minutes.

Requirements:
- Start with a powerful hook.
- Make the story interesting and emotional.
- Include a clear beginning, middle and ending.
- Use simple language suitable for the audience.
- Include narrator narration and character dialogues.
- Keep character names and personalities consistent.
- Divide the story into scenes.
- Make it suitable for a YouTube animated video.
"""

        try:

            with st.spinner("Writing your story..."):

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

                    st.success("Story created! 2 credits used.")

                    st.rerun()

        except Exception as e:

            st.error(f"Story generation failed: {e}")


if st.session_state.story:

    st.text_area(
        "Your Generated Story",
        value=st.session_state.story,
        height=300
    )

    st.download_button(
        "⬇️ Download Story",
        st.session_state.story,
        file_name="story.txt"
    )


# =====================================
# 13. CHARACTER DESIGN
# =====================================
st.divider()
st.header("🎨 2. Character Design Generator")

st.caption("Cost: 2 Credits per successful generation.")

if st.button(
    "Generate Character Designs",
    use_container_width=True
):

    if not st.session_state.story:

        st.warning("Generate a story first.")

    elif current_credits < 2:

        st.warning("You need at least 2 credits.")

    else:

        prompt = f"""
Read this story and identify every important character.

For each character provide:
1. Character name
2. Age or approximate age
3. Appearance, face, hair, clothes and colors
4. Personality
5. Full-body front-facing English image generation prompt.

Style: {style}.
Make each character visually distinctive.
Keep character appearance consistent across all scenes.

Story:
{st.session_state.story}
"""

        try:

            with st.spinner("Designing characters..."):

                new_characters = ask_ai(prompt)

                remaining = deduct_credits(2)

                if remaining is not None:

                    st.session_state.characters = new_characters

                    st.success("Character designs created! 2 credits used.")

                    st.rerun()

        except Exception as e:

            st.error(f"Character generation failed: {e}")


if st.session_state.characters:

    st.text_area(
        "Character Designs and Image Prompts",
        value=st.session_state.characters,
        height=350
    )

    st.download_button(
        "⬇️ Download Character Prompts",
        st.session_state.characters,
        file_name="character_prompts.txt"
    )


# =====================================
# 14. SCENE GENERATOR
# =====================================
st.divider()
st.header("🎥 3. Scene-by-Scene Video Prompts")

st.caption("Cost: 3 Credits per successful generation.")

if st.button(
    "Generate Video Scenes",
    use_container_width=True
):

    if not st.session_state.story:

        st.warning("Generate a story first.")

    elif current_credits < 3:

        st.warning("You need at least 3 credits.")

    else:

        prompt = f"""
Convert this story into a scene-by-scene video production script.

Target duration: {duration} minutes.
Create approximately {duration} scenes, each around 60 seconds.
Animation style: {style}.
Language for narration and dialogue: {language}.

For every scene provide:
- Scene number and title
- Visual action
- Characters present
- Detailed English text-to-video prompt
- Camera movement
- Narrator dialogue
- Character dialogue
- Background music mood
- Sound effects
- Continuity instructions

Keep character appearance, clothing, locations and visual style consistent.
Make the prompts detailed and ready to copy into a video generator.

CHARACTER DESIGNS:
{st.session_state.characters}

STORY:
{st.session_state.story}
"""

        try:

            with st.spinner("Creating scene prompts..."):

                new_scenes = ask_ai(prompt)

                remaining = deduct_credits(3)

                if remaining is not None:

                    st.session_state.scenes = new_scenes

                    st.success("Scene prompts created! 3 credits used.")

                    st.rerun()

        except Exception as e:

            st.error(f"Scene generation failed: {e}")


if st.session_state.scenes:

    st.text_area(
        "Scene-by-Scene Production Script",
        value=st.session_state.scenes,
        height=500
    )

    st.download_button(
        "⬇️ Download All Scene Prompts",
        st.session_state.scenes,
        file_name="scene_prompts.txt"
    )


# =====================================
# 15. HINDI AI VOICE
# =====================================
st.divider()
st.header("🎙️ 4. AI Narrator Voice")

voice_text = st.text_area(
    "Narrator Script",
    value=st.session_state.story,
    height=200,
    key="narrator_script"
)

voice_type = st.selectbox(
    "Select Narrator Voice",
    ["Male Hindi Voice", "Female Hindi Voice"]
)

if st.button(
    "Generate Hindi AI Voice",
    use_container_width=True
):

    if not voice_text.strip():

        st.warning("Enter narrator text first.")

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

            with st.spinner("Generating Hindi voice..."):

                st.session_state.voice_bytes = asyncio.run(
                    make_voice()
                )

            st.success("Hindi voice generated!")

        except Exception as e:

            st.error(f"Voice generation failed: {e}")


if st.session_state.voice_bytes:

    st.audio(
        st.session_state.voice_bytes,
        format="audio/mp3"
    )

    st.download_button(
        "⬇️ Download Hindi Voice",
        st.session_state.voice_bytes,
        file_name="hindi_narrator.mp3",
        mime="audio/mpeg"
    )


# =====================================
# 16. BACKGROUND MUSIC
# =====================================
st.divider()
st.header("🎵 5. Background Music Generator")

music_style = st.selectbox(
    "Music Mood",
    ["Horror", "Happy", "Emotional", "Adventure", "Fantasy"]
)

music_duration = st.slider(
    "Music Duration (Minutes)",
    1, 15, duration
)

music_volume = st.slider(
    "Music Volume",
    5, 100, 25
)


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


if st.button(
    "🎼 Generate Background Music",
    use_container_width=True
):

    try:

        with st.spinner("Creating background music..."):

            st.session_state.music_bytes = create_music(
                music_style,
                music_duration,
                music_volume
            )

        st.success("Background music created!")

    except Exception as e:

        st.error(str(e))


if st.session_state.music_bytes:

    st.audio(
        st.session_state.music_bytes,
        format="audio/wav"
    )

    st.download_button(
        "⬇️ Download Background Music",
        st.session_state.music_bytes,
        file_name="background_music.wav",
        mime="audio/wav"
    )


# =====================================
# 17. VIDEO UPLOAD AND JOIN
# =====================================
st.divider()
st.header("🎞️ 6. Upload and Join Video Clips")

st.info(
    "Upload clips in scene order. Name them 01_scene.mp4, "
    "02_scene.mp4, 03_scene.mp4 and so on."
)

clips = st.file_uploader(
    "Upload your scene videos",
    type=["mp4", "mov"],
    accept_multiple_files=True,
    key="story_video_clips"
)


if st.button(
    "Join All Video Clips",
    use_container_width=True
):

    if not clips:

        st.warning("Upload at least one video clip.")

    else:

        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

        try:

            with st.spinner("Joining and converting clips to 1080p..."):

                with tempfile.TemporaryDirectory() as temp:

                    normalized = []

                    sorted_clips = sorted(
                        clips,
                        key=lambda x: x.name.lower()
                    )

                    for index, clip in enumerate(sorted_clips):

                        source = os.path.join(
                            temp,
                            f"source_{index}.mp4"
                        )

                        target = os.path.join(
                            temp,
                            f"clip_{index}.mp4"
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

                    list_path = os.path.join(
                        temp,
                        "clips.txt"
                    )

                    with open(list_path, "w") as file:

                        for path in normalized:
                            file.write(f"file '{path}'\n")

                    output = os.path.join(
                        temp,
                        "joined.mp4"
                    )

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

            st.success("All video clips joined!")

        except Exception as e:

            st.error(f"Video joining failed: {e}")


if st.session_state.final_video:

    st.video(st.session_state.final_video)

    st.download_button(
        "⬇️ Download Joined Video",
        st.session_state.final_video,
        file_name="joined_video_1080p.mp4",
        mime="video/mp4"
    )


# =====================================
# 18. FINAL VIDEO MAKER
# =====================================
st.divider()
st.header("🚀 7. One-Click Final Video Maker")

st.write(
    "Mix your joined video, narrator voice and background music."
)

uploaded_voice = st.file_uploader(
    "Or upload another narrator MP3 (optional)",
    type=["mp3", "wav"],
    key="optional_voice"
)

uploaded_music = st.file_uploader(
    "Or upload another music file (optional)",
    type=["mp3", "wav"],
    key="optional_music"
)

voice_level = st.slider(
    "Narrator Volume",
    50, 150, 100,
    key="mix_voice_level"
)

music_level = st.slider(
    "Music Volume",
    0, 100, 20,
    key="mix_music_level"
)


if st.button(
    "🎬 Create Final Video",
    use_container_width=True
):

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

        st.warning("Generate or upload a narrator voice first.")

    elif not music_data:

        st.warning("Generate or upload background music first.")

    else:

        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

        try:

            with st.spinner("Mixing video, narration and music..."):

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

            st.success("Your final video is ready!")

        except Exception as e:

            st.error(f"Final video creation failed: {e}")


if st.session_state.mixed_video:

    st.video(st.session_state.mixed_video)

    st.download_button(
        "⬇️ Download Final 1080p Story Video",
        st.session_state.mixed_video,
        file_name="Final_Story_Video.mp4",
        mime="video/mp4",
        use_container_width=True
    )


# =====================================
# 19. FOOTER
# =====================================
st.divider()

st.caption(
    "AI 3D Cartoon Story Studio | "
    "Video processing requires sufficient Streamlit Cloud memory."
)
