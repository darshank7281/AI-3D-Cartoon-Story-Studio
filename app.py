
import streamlit as st
from google import genai

st.set_page_config(
    page_title="AI 3D Cartoon Story Studio",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 AI 3D Cartoon Story Studio")
st.write("Your complete AI cartoon story production studio.")

try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
except Exception:
    st.error("Gemini API Key not found. Check Streamlit Secrets.")
    st.stop()

if "story" not in st.session_state:
    st.session_state.story = ""

if "characters" not in st.session_state:
    st.session_state.characters = ""

if "scenes" not in st.session_state:
    st.session_state.scenes = ""

st.sidebar.header("Story Settings")

language = st.sidebar.selectbox(
    "Story Language",
    ["Hindi", "English"]
)

style = st.sidebar.selectbox(
    "Animation Style",
    ["3D Pixar Style", "3D Cartoon", "3D Fantasy"]
)

duration = st.sidebar.selectbox(
    "Total Video Duration",
    ["1 Minute", "5 Minutes", "10 Minutes", "15 Minutes"]
)

audience = st.sidebar.selectbox(
    "Target Audience",
    ["Children", "Family", "All Ages"]
)

topic = st.text_input(
    "Enter Story Topic",
    placeholder="Magical Forest and Brave Rabbit"
)

st.divider()

# STORY GENERATOR

st.header("📖 1. Story Generator")

if st.button("✨ Generate Complete Story", type="primary"):
    if not topic.strip():
        st.warning("Please enter a story topic.")
    else:
        prompt = f"""
Create a complete original cartoon story.

Topic: {topic}
Language: {language}
Animation: {style}
Duration: {duration}
Audience: {audience}

Include:
1. Attractive title.
2. Interesting opening hook.
3. Complete story.
4. Important character names.
5. Scene-by-scene story breakdown.
6. Narrator dialogues.
7. Character dialogues.
8. Emotional ending.

Make it engaging, original and child-friendly.
Maintain consistent character appearances.
"""
        with st.spinner("Gemini is creating your story..."):
            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )
                st.session_state.story = response.text
                st.session_state.characters = ""
                st.session_state.scenes = ""
                st.success("Story created successfully!")
            except Exception as e:
                st.error(f"Gemini Error: {e}")

if st.session_state.story:
    st.subheader("Your Complete Story")
    st.markdown(st.session_state.story)

    st.download_button(
        "⬇️ Download Story",
        data=st.session_state.story,
        file_name="cartoon_story.txt",
        mime="text/plain"
    )

    st.divider()

    # CHARACTER DESIGN

    st.header("🎭 2. Character Design Generator")

    if st.button("🎨 Generate Character Designs"):
        prompt = f"""
Read this story and identify all important characters:

{st.session_state.story}

For every character provide:
1. Name and role.
2. Age and height.
3. Body shape.
4. Face and eyes.
5. Hair or fur.
6. Clothes and accessories.
7. Personality.
8. Unique identifying features.
9. A detailed standalone image generation prompt.

Image prompt requirements:
- High quality 3D cartoon animation.
- Full body standing pose.
- Front facing character.
- Clear facial expression.
- Clean simple background.
- Detailed clothing and colours.
- Consistent character appearance.
- No text or watermark.

Write prompts in English for better image generation.
Keep explanations in {language}.
"""
        with st.spinner("Designing characters..."):
            try:
                result = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )
                st.session_state.characters = result.text
                st.success("Character designs ready!")
            except Exception as e:
                st.error(f"Character Error: {e}")

    if st.session_state.characters:
        st.markdown(st.session_state.characters)

        st.download_button(
            "⬇️ Download Character Prompts",
            data=st.session_state.characters,
            file_name="character_designs.txt",
            mime="text/plain"
        )

    st.divider()

    # VIDEO SCENE GENERATOR

    st.header("🎬 3. Scene-by-Scene Video Production")

    st.info(
        "Each scene is planned for 1 minute (60 seconds). "
        "The generated prompts can be used in Google Flow."
    )

    if st.button("🎥 Generate All Video Scenes", type="primary"):
        character_info = (
            st.session_state.characters
            if st.session_state.characters
            else "Identify characters from the story and maintain consistent designs."
        )

        scene_prompt = f"""
You are a professional 3D animated cartoon film director.

Create a complete scene-by-scene video production plan
for this story:

{st.session_state.story}

CHARACTER DESIGNS:
{character_info}

Animation style: {style}
Language: {language}
Total video duration: {duration}
Target audience: {audience}

IMPORTANT:
Every scene must have a duration of exactly 60 seconds.
Create the appropriate number of scenes for the total duration.
For example, 10 minutes means 10 scenes.

For EVERY scene use this format:

SCENE NUMBER AND TITLE:

DURATION:
60 seconds.

STORY ACTION:
Explain exactly what happens in this scene.

CHARACTERS:
Describe which characters appear.
Keep their appearance exactly consistent.

VIDEO GENERATION PROMPT:
Write a detailed English prompt for 3D cartoon video generation.
Include character appearance, location, actions,
facial expressions, lighting, environment and visual continuity.

CAMERA:
Describe camera angle, movement and shots.

NARRATOR DIALOGUE:
Write complete natural {language} narration
covering the full scene.

CHARACTER DIALOGUES:
Write dialogue with character names.
If nobody speaks, write No dialogue.

BACKGROUND MUSIC:
Describe suitable music.

SOUND EFFECTS:
Describe suitable sound effects.

CONTINUITY:
Explain how this scene connects to the next scene.

Make every scene detailed and visually interesting.
Do not change character clothes, colours, faces or proportions.
Do not skip important story events.
Keep all dialogue suitable for the selected audience.
"""

        with st.spinner("Creating detailed 60-second scenes..."):
            try:
                result = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=scene_prompt
                )
                st.session_state.scenes = result.text
                st.success("Video scene plan created!")
            except Exception as e:
                st.error(f"Scene Error: {e}")

    if st.session_state.scenes:
        st.subheader("🎞️ Complete Video Scene Plan")
        st.markdown(st.session_state.scenes)

        st.download_button(
            "⬇️ Download All Scene Prompts",
            data=st.session_state.scenes,
            file_name="video_scene_prompts.txt",
            mime="text/plain"
        )

        st.caption(
            "Note: These are video prompts, not generated video clips. "
            "Use them in Google Flow to create the actual videos."
        )

st.divider()
st.caption("AI 3D Cartoon Story Studio | Production Edition")


# ==========================================
# 4. VIDEO UPLOAD AND AUTOMATIC MERGER
# ==========================================

import os
import tempfile
import subprocess
import imageio_ffmpeg

st.divider()
st.header("🎞️ 4. Video Upload & Final Movie Maker")

st.write(
    "Upload your scene videos in the correct order "
    "and combine them into one Full HD YouTube video."
)

st.info(
    "Tip: Name your clips 01_scene.mp4, 02_scene.mp4, "
    "03_scene.mp4 so they are joined in the correct order."
)

uploaded_clips = st.file_uploader(
    "Upload Scene Video Clips",
    type=["mp4", "mov"],
    accept_multiple_files=True,
    help="Upload your Google Flow scene clips."
)

if uploaded_clips:

    st.write(f"Total clips uploaded: {len(uploaded_clips)}")

    sorted_clips = sorted(
        uploaded_clips,
        key=lambda clip: clip.name.lower()
    )

    for index, clip in enumerate(sorted_clips, start=1):
        st.write(f"{index}. {clip.name}")

    if st.button("🎬 Create Final 1080p Video", type="primary"):

        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

        with st.spinner(
            "Combining and rendering your Full HD video. Please wait..."
        ):

            try:
                with tempfile.TemporaryDirectory() as temp_dir:

                    concat_file = os.path.join(
                        temp_dir, "clips.txt"
                    )

                    output_file = os.path.join(
                        temp_dir, "final_video.mp4"
                    )

                    file_lines = []

                    for index, clip in enumerate(
                        sorted_clips, start=1
                    ):
                        clip_path = os.path.join(
                            temp_dir, f"clip_{index:03d}.mp4"
                        )

                        with open(clip_path, "wb") as f:
                            f.write(clip.getbuffer())

                        safe_path = clip_path.replace(
                            "\\", "/"
                        ).replace("'", "'\\''")

                        file_lines.append(
                            f"file '{safe_path}'"
                        )

                    with open(
                        concat_file, "w", encoding="utf-8"
                    ) as f:
                        f.write("\n".join(file_lines))

                    command = [
                        ffmpeg,
                        "-y",
                        "-f", "concat",
                        "-safe", "0",
                        "-i", concat_file,
                        "-vf",
                        "scale=1920:1080:force_original_aspect_ratio=decrease,"
                        "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,"
                        "setsar=1,fps=30",
                        "-c:v", "libx264",
                        "-preset", "veryfast",
                        "-crf", "20",
                        "-pix_fmt", "yuv420p",
                        "-c:a", "aac",
                        "-b:a", "192k",
                        "-movflags", "+faststart",
                        output_file
                    ]

                    result = subprocess.run(
                        command,
                        capture_output=True,
                        text=True,
                        timeout=1800
                    )

                    if result.returncode != 0:
                        raise RuntimeError(
                            result.stderr[-3000:]
                        )

                    with open(output_file, "rb") as f:
                        final_video = f.read()

                    st.session_state["final_video"] = final_video

                st.success("Your Full HD video is ready!")

            except Exception as e:
                st.error(f"Video rendering error: {e}")

if "final_video" in st.session_state:

    st.subheader("🎉 Your Final YouTube Video")

    st.video(st.session_state["final_video"])

    st.download_button(
        "⬇️ Download Final 1080p MP4",
        data=st.session_state["final_video"],
        file_name="final_youtube_video_1080p.mp4",
        mime="video/mp4"
    )
    
# ==============================
# HINDI AI VOICE GENERATOR
# ==============================
import asyncio
import edge_tts
import streamlit as st

st.divider()
st.header("🎙️ Hindi AI Voice Generator")

voice_text = st.text_area(
    "Enter your Hindi story or narrator dialogue:",
    height=200,
    placeholder="यहाँ अपनी कहानी का Narrator Dialogue लिखें..."
)

voice_type = st.selectbox(
    "Choose Voice",
    [
        "Male Hindi Voice",
        "Female Hindi Voice"
    ]
)

if st.button("Generate Hindi Voice"):
    if not voice_text.strip():
        st.warning("Please enter your story dialogue first.")
    else:
        voice_name = (
            "hi-IN-MadhurNeural"
            if voice_type == "Male Hindi Voice"
            else "hi-IN-SwaraNeural"
        )

        async def create_voice():
            communicate = edge_tts.Communicate(
                voice_text,
                voice_name
            )
            await communicate.save("hindi_voice.mp3")

        try:
            with st.spinner("Generating Hindi voice..."):
                asyncio.run(create_voice())

            with open("hindi_voice.mp3", "rb") as audio_file:
                audio_bytes = audio_file.read()

            st.audio(audio_bytes, format="audio/mp3")

            st.download_button(
                "⬇️ Download Hindi Voice MP3",
                data=audio_bytes,
                file_name="hindi_voice.mp3",
                mime="audio/mpeg"
            )

            st.success("Hindi voice generated successfully!")

        except Exception as e:
            st.error(f"Voice generation failed: {e}")


# =====================================
# AUTOMATIC BACKGROUND MUSIC GENERATOR
# =====================================
import numpy as np
import wave
import io

st.divider()
st.header("🎵 Automatic Background Music Generator")

music_style = st.selectbox(
    "Choose Background Music Style",
    ["Horror", "Happy", "Emotional", "Adventure", "Fantasy"],
    key="music_style"
)

music_duration = st.slider(
    "Music Duration (Minutes)",
    min_value=1,
    max_value=15,
    value=5,
    key="music_duration"
)

music_volume = st.slider(
    "Background Music Volume",
    min_value=5,
    max_value=100,
    value=25,
    key="music_volume"
)

def generate_background_music(style, minutes):
    sample_rate = 22050
    duration = minutes * 60
    total_samples = sample_rate * duration

    styles = {
        "Horror": [55, 65, 73],
        "Happy": [262, 330, 392],
        "Emotional": [220, 261, 330],
        "Adventure": [110, 146, 196],
        "Fantasy": [261, 329, 392, 523]
    }

    frequencies = styles[style]
    t = np.arange(total_samples) / sample_rate

    audio = np.zeros(total_samples, dtype=np.float32)

    for i, freq in enumerate(frequencies):
        tone = np.sin(2 * np.pi * freq * t)
        audio += tone * (0.5 / (i + 1))

    # Gentle volume fade
    fade_samples = sample_rate * 3
    envelope = np.ones(total_samples, dtype=np.float32)
    envelope[:fade_samples] = np.linspace(0, 1, fade_samples)
    envelope[-fade_samples:] = np.linspace(1, 0, fade_samples)

    audio *= envelope
    audio *= music_volume / 100
    audio = np.clip(audio, -1, 1)

    audio_int16 = (audio * 32767).astype(np.int16)

    buffer = io.BytesIO()

    with wave.open(buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(audio_int16.tobytes())

    buffer.seek(0)
    return buffer.getvalue()


if st.button("🎼 Generate Background Music"):
    try:
        with st.spinner("Creating background music..."):
            music_data = generate_background_music(
                music_style,
                music_duration
            )

        st.audio(music_data, format="audio/wav")

        st.download_button(
            "⬇️ Download Background Music",
            data=music_data,
            file_name=f"{music_style}_background_music.wav",
            mime="audio/wav"
        )

        st.success("Background music created successfully!")

    except Exception as e:
        st.error(f"Music generation failed: {e}")



