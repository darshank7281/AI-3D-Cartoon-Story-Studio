
import streamlit as st

st.set_page_config(
    page_title="AI 3D Cartoon Story Studio",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 AI 3D Cartoon Story Studio")
st.subheader("Create magical 3D cartoon stories for YouTube")

st.info("Welcome! Create your children's cartoon story here.")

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

topic = st.text_input(
    "Enter Your Story Topic",
    placeholder="Example: A brave little rabbit"
)

audience = st.selectbox(
    "Target Audience",
    ["Children", "Family", "All Ages"]
)

if st.button("✨ Create Story Plan", type="primary"):
    if topic.strip():
        st.success("Your story settings are ready!")
        st.write("### 📖 Story Details")
        st.write("**Topic:**", topic)
        st.write("**Language:**", language)
        st.write("**Style:**", style)
        st.write("**Duration:**", duration)
        st.write("**Audience:**", audience)
        st.info("Next step: Connect Gemini AI to generate the complete story and scenes.")
    else:
        st.warning("Please enter a story topic.")

st.divider()
st.caption("AI 3D Cartoon Story Studio | Version 1.0")

