
import streamlit as st
from google import genai

st.set_page_config(
    page_title="AI 3D Cartoon Story Studio",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 AI 3D Cartoon Story Studio")
st.write("Create stories, characters and 3D cartoon image prompts.")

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

st.sidebar.header("Story Settings")

language = st.sidebar.selectbox(
    "Story Language", ["Hindi", "English"]
)

style = st.sidebar.selectbox(
    "Animation Style",
    ["3D Pixar Style", "3D Cartoon", "3D Fantasy"]
)

duration = st.sidebar.selectbox(
    "Video Duration",
    ["1 Minute", "5 Minutes", "10 Minutes", "15 Minutes"]
)

audience = st.sidebar.selectbox(
    "Target Audience", ["Children", "Family", "All Ages"]
)

topic = st.text_input(
    "Enter Story Topic",
    placeholder="Example: Magical Forest and Brave Rabbit"
)

if st.button("✨ Generate Complete Story", type="primary"):
    if not topic.strip():
        st.warning("Please enter a story topic.")
    else:
        prompt = f"""
Create an original and engaging cartoon story.

Topic: {topic}
Language: {language}
Animation style: {style}
Duration: {duration}
Audience: {audience}

Include:
1. Attractive title
2. Interesting opening hook
3. Complete story
4. Character names and descriptions
5. Scene-by-scene script
6. Detailed visual prompts for each scene
7. Narrator dialogues
8. Character dialogues
9. Background music suggestions
10. Satisfying ending

Keep character appearances consistent.
Make the story suitable for the target audience.
"""
        with st.spinner("Gemini is writing your story..."):
            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )
                st.session_state.story = response.text
                st.session_state.characters = ""
                st.success("Story generated successfully!")
            except Exception as e:
                st.error(f"Gemini Error: {e}")

if st.session_state.story:
    st.divider()
    st.header("📖 Your Complete Story")
    st.markdown(st.session_state.story)

    st.download_button(
        "⬇️ Download Story",
        data=st.session_state.story,
        file_name="cartoon_story.txt",
        mime="text/plain"
    )

    st.divider()
    st.header("🎭 Character Design Studio")

    st.write(
        "Generate consistent character descriptions "
        "and ready-to-use 3D cartoon image prompts."
    )

    if st.button("🎨 Generate Character Designs"):
        character_prompt = f"""
Read this complete story:

{st.session_state.story}

Identify every important character.

For EACH character provide:

1. Character name
2. Role in the story
3. Age or approximate age
4. Body shape and height
5. Face and facial features
6. Eye colour and hairstyle
7. Clothes and accessories
8. Personality
9. Unique identifying features
10. Detailed image generation prompt

IMAGE PROMPT REQUIREMENTS:
- High quality 3D cartoon animation style.
- Full body character.
- Front facing standing pose.
- Clear facial expression.
- Clean simple background.
- Attractive colours.
- Consistent appearance for future scenes.
- Describe exact clothes, colours, face and body.
- No text, watermark or logo.

Give each character a separate prompt.
Use the selected story language where suitable.
"""
        with st.spinner("Creating character designs..."):
            try:
                result = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=character_prompt
                )
                st.session_state.characters = result.text
            except Exception as e:
                st.error(f"Character Error: {e}")

    if st.session_state.characters:
        st.success("Character designs are ready!")
        st.markdown(st.session_state.characters)

        st.download_button(
            "⬇️ Download Character Prompts",
            data=st.session_state.characters,
            file_name="character_designs.txt",
            mime="text/plain"
        )

st.divider()
st.caption("AI 3D Cartoon Story Studio | Character Design Edition")
