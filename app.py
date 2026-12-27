    st.title("🗂️ My Projects")
    st.caption("Projects are stored in this active app session. They are not yet saved permanently to Supabase.")
    if not st.session_state.projects: st.info("No projects created in this session yet.")
    for i,p in enumerate(st.session_state.projects):
        with st.expander(f"{p['title']} · {p['kind']} · {p['created']}"):
            st.write(p["content"])
            st.download_button("Download",p["content"],file_name=f"project_{i+1}.txt",key=f"project_dl_{i}")

elif page == "My Profile":
    st.title("👤 My Profile")
    profile = st.session_state.auth_user or {}
    metadata = profile.get("user_metadata") or {}
    avatar_url = metadata.get("avatar_url") or metadata.get("picture") or metadata.get("photo_url")
    display_name = metadata.get("full_name") or metadata.get("name") or metadata.get("given_name") or "Creator"
    st.markdown('<div class="glass">',unsafe_allow_html=True)
    profile_col1, profile_col2 = st.columns([1, 4])
    with profile_col1:
        if avatar_url:
            st.image(avatar_url, width=100)
        else:
            st.markdown("<div style='font-size:64px;text-align:center'>👤</div>", unsafe_allow_html=True)
    with profile_col2:
        st.subheader(display_name)
        st.caption("Google account profile" if avatar_url else "Account profile")
        st.write(profile.get("email", ""))
    st.metric("Available Credits",st.session_state.credits)
    st.write("**Credit usage**")
    st.caption("Story generation: 2 credits · Character designs: 2 · Scene plan: 3 · Voice: 1 · Music: 1 · Video join: 2")
    st.markdown('</div>',unsafe_allow_html=True)

st.markdown("---")
st.markdown('<div style="text-align:center;color:#BFA3AC;font-size:12px">AI 3D Cartoon Story Studio · Ruby Red Glass Edition</div>',unsafe_allow_html=True)

