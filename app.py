
import streamlit as st
from google import genai

st.set_page_config(
    page_title="AI 3D Cartoon Story Studio",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 AI 3D Cartoon Story Studio")
st.subheader("Create complete AI cartoon stories")

try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    api_key = None

if not api_key:
    st.error("Gemini API Key not found. Please add it in Streamlit Secrets.")
    st.stop()

client = genai.Client(api_key=api_key)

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
    "Video Duration",
    ["1 Minute", "5 Minutes", "10 Minutes", "15 Minutes"]
)

audience = st.sidebar.selectbox(
    "Target Audience",
    ["Children", "Family", "All Ages"]
)

topic = st.text_input(
    "Enter Your Story Topic",
    placeholder="Example: A brave little rabbit"
)

if st.button("✨ Generate Complete Story", type="primary"):
    if not topic.strip():
        st.warning("Please enter a story topic.")
    else:
        prompt = f"""
        Create a complete original cartoon story for YouTube.

        Story topic: {topic}
        Language: {language}
        Animation style: {style}
        Video duration: {duration}
        Audience: {audience}

        Follow this format:

        1. Attractive YouTube title.
        2. Interesting opening hook.
        3. Complete story script.
        4. Character descriptions with consistent appearance.
        5. Scene-by-scene breakdown.
        6. Detailed visual prompt for every scene.
        7. Narrator dialogue for every scene.
        8. Character dialogues where appropriate.
        9. Background music and sound effects suggestions.
        10. Emotional and satisfying ending.

        Make the story engaging, child-friendly and original.
        Keep character appearances consistent in every scene.
        """

        with st.spinner("Gemini AI is creating your story..."):
            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

                st.success("Your story is ready!")
                st.markdown(response.text)

                st.download_button(
                    "⬇️ Download Story",
                    data=response.text,
                    file_name="cartoon_story.txt",
                    mime="text/plain"
                )

            except Exception as e:
                st.error(f"Gemini Error: {e}")

st.divider()
st.caption("AI 3D Cartoon Story Studio")
