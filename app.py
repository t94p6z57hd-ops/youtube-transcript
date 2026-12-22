
import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
from urllib.parse import urlparse, parse_qs

st.set_page_config(
    page_title="YouTube Transcript Extractor",
    page_icon="🎬"
)

st.title("YouTube Transcript Extractor")
st.write("Paste a YouTube link to extract its transcript.")

url = st.text_input("YouTube URL")
timestamps = st.checkbox("Include timestamps", value=True)

def get_video_id(url):
    parsed = urlparse(url)
    if parsed.hostname == "youtu.be":
        return parsed.path.strip("/")
    if parsed.hostname in (
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com"
    ):
        if parsed.path.startswith("/shorts/"):
            return parsed.path.split("/")[2]
        return parse_qs(parsed.query).get("v", [None])[0]
    return None

if st.button("Extract Transcript"):
    try:
        video_id = get_video_id(url)

        if not video_id:
            raise ValueError("Please enter a valid YouTube URL.")

        with st.spinner("Extracting transcript..."):
            transcript = YouTubeTranscriptApi().fetch(video_id)

            lines = []

            for item in transcript:
                minutes, seconds = divmod(int(item.start), 60)
                time = f"{minutes:02d}:{seconds:02d}"

                if timestamps:
                    lines.append(f"{time} - {item.text}")
                else:
                    lines.append(item.text)

            st.session_state["transcript"] = "\n".join(lines)

    except Exception as e:
        st.session_state.pop("transcript", None)
        st.error(str(e))

if "transcript" in st.session_state:
    st.success("Transcript extracted successfully!")

    st.text_area(
        "Transcript",
        st.session_state["transcript"],
        height=400
    )

    st.download_button(
        "Download Transcript",
        st.session_state["transcript"],
        file_name="transcript.txt"
    )
