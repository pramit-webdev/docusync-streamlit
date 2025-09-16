import streamlit as st
import requests
import time

# -----------------------
# Backend URL (your Render backend)
# -----------------------
BACKEND_URL = "https://backend-7zcy.onrender.com"

st.set_page_config(page_title="DocuSync", page_icon="📄", layout="wide")

# -----------------------
# Sidebar for File Upload
# -----------------------
st.sidebar.header("📂 Upload Documents")
uploaded_files = st.sidebar.file_uploader(
    "Upload files (PDF, DOCX, TXT, CSV)",
    accept_multiple_files=True
)

if st.sidebar.button("🚀 Process Files") and uploaded_files:
    with st.spinner("Processing files..."):
        files = [("files", (f.name, f, "application/octet-stream")) for f in uploaded_files]
        try:
            res = requests.post(f"{BACKEND_URL}/process/", files=files)
            if res.status_code == 200:
                st.sidebar.success("✅ Files processed successfully")
                st.sidebar.json(res.json())  # Show summaries, insights, etc.
            else:
                st.sidebar.error(f"❌ Error: {res.text}")
        except Exception as e:
            st.sidebar.error(f"Failed to connect to backend: {e}")

# -----------------------
# Chat UI
# -----------------------
st.title("💬 DocuSync Chat Assistant")
st.markdown("Ask questions about your uploaded documents and get insights.")

# Session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display existing chat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User input
if question := st.chat_input("Type your question here..."):
    # Save user message
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    # Query backend
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                res = requests.post(f"{BACKEND_URL}/query/", json={"question": question})
                if res.status_code == 200:
                    data = res.json()
                    answer = data.get("answer", "⚠️ No answer generated.")
                    sources = data.get("sources", [])

                    # Save assistant message
                    st.session_state.messages.append({"role": "assistant", "content": answer})

                    # Display answer
                    st.markdown(answer)

                    # Sources toggle
                    if sources:
                        with st.expander("📚 Sources"):
                            st.json(sources)
                else:
                    error_msg = f"❌ Error: {res.text}"
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
                    st.error(error_msg)
            except Exception as e:
                err = f"⚠️ Backend error: {e}"
                st.session_state.messages.append({"role": "assistant", "content": err})
                st.error(err)
