
import streamlit as st
import requests
from urllib.parse import urlparse

st.set_page_config(
    page_title="YouTube Transcript Extractor",
    page_icon="🎬"
)

st.title("YouTube Transcript Extractor")
st.write("Paste a YouTube link to extract its transcript.")

url = st.text_input("YouTube URL")
timestamps = st.checkbox("Include timestamps", value=True)

if st.button("Extract Transcript"):
    st.session_state.pop("transcript", None)

    try:
        url = url.strip()
        parsed = urlparse(url)

        if parsed.scheme not in ("https", "http") or parsed.hostname not in (
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com",
            "youtu.be"
        ):
            st.error("Please enter a valid YouTube link.")
            st.stop()

        api_key = st.secrets["SUPADATA_API_KEY"]

        with st.spinner("Extracting transcript..."):
            response = requests.get(
                "https://api.supadata.ai/v1/transcript",
                headers={"x-api-key": api_key},
                params={
                    "url": url,
                    "text": "false",
                    "mode": "native"
                },
                timeout=60
            )

            if response.status_code == 206:
                st.error("No existing captions are available.")
                st.stop()

            if response.status_code != 200:
                st.error(
                    f"API response: {response.status_code}"
                )
                st.stop()

            data = response.json()
            content = data.get("content", [])

            if not content:
                st.error("No transcript found.")
                st.stop()

            lines = []

            for item in content:
                seconds = int(item["offset"] / 1000)
                hours, remainder = divmod(seconds, 3600)
                minutes, seconds = divmod(remainder, 60)

                time = f"{hours:02d}:{minutes:02d}:{seconds:02d}"

                if timestamps:
                    lines.append(f"{time} - {item['text']}")
                else:
                    lines.append(item["text"])

            st.session_state["transcript"] = "\n".join(lines)

    except Exception:
        st.error("Unable to retrieve transcript. Check your settings and try again.")

if "transcript" in st.session_state:
    st.success("Transcript extracted successfully!")

    st.text_area(
        "Transcript",
        st.session_state["transcript"],
        height=500
    )

    st.download_button(
        "Download Transcript",
        st.session_state["transcript"],
        file_name="transcript.txt",
        mime="text/plain"
    )
