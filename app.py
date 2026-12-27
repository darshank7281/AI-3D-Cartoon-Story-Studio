import streamlit as st
import os, io, asyncio, tempfile, subprocess, sqlite3, uuid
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
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --bg:#160A10; --panel:rgba(50,18,30,.68); --panel2:rgba(65,22,38,.62);
  --red:#E63959; --red2:#FF7185; --text:#FFF7F8; --muted:#D7BAC2;
  --line:rgba(255,113,133,.20);
}
html, body, [class*="css"] {font-family:Inter,sans-serif;}
.stApp {
  background:
    radial-gradient(ellipse at 12% 0%, rgba(180,35,75,.22), transparent 38%),
    radial-gradient(ellipse at 90% 15%, rgba(230,57,89,.13), transparent 32%),
    linear-gradient(135deg,#10070C 0%,#1B0B12 55%,#13080E 100%);
  color:var(--text);
}
