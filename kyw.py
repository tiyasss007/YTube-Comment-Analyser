import streamlit as st
import json
import streamlit as st
import os
from googleapiclient.discovery import build
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()


# ==========================================
# 1. API CONFIGURATION (Insert your keys here)
# ==========================================
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Initialize Gemini Client
os.environ["GEMINI_API_KEY"] = GEMINI_API_KEY
client = genai.Client()

# ==========================================
# 2. DATA ARCHITECTURE (Pydantic Schema)
# ==========================================
class VideoAnalytics(BaseModel):
    positive_percentage: int = Field(description="Percentage of comments that are positive (0-100)")
    negative_percentage: int = Field(description="Percentage of comments that are negative (0-100)")
    top_topics: list[str] = Field(description="List of the top 3 most discussed topics or entities with their context")

# ==========================================
# 3. BACKEND ENGINE LOGIC
# ==========================================
def get_youtube_comments(video_url):
    """Extracts the Video ID from the URL and fetches the top 100 comments."""
    try:
        # Basic URL parsing to extract the video ID
        if "v=" in video_url:
            video_id = video_url.split("v=")[1][:11]
        elif "youtu.be/" in video_url:
            video_id = video_url.split("youtu.be/")[1][:11]
        else:
            return None
            
        youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)
        request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=100
        )
        response = request.execute()
        
        comments = []
        for item in response['items']:
            comments.append(item['snippet']['topLevelComment']['snippet']['textOriginal'])
        return comments
    except Exception as e:
        return None

def analyze_comments(comments_list):
    """Passes the raw comments to Gemini and forces a structured JSON return."""
    prompt = "Analyze the overall sentiment and main topics of these YouTube comments:\n\n"
    prompt += "\n".join(comments_list)
    
    response = client.models.generate_content(
        model='gemini-3.5-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=VideoAnalytics,
            temperature=0.2, # Low temperature for more factual extraction
        ),
    )
    # The SDK automatically parses the JSON into our Pydantic object
    return response.parsed

# ==========================================
# 4. FRONTEND UI & CSS
# ==========================================
st.set_page_config(page_title="LINK_ANALYZER.EXE", layout="centered")

custom_css = """
<style>
.stApp { background-color: #EFE6CD; color: #000000; }
header {visibility: hidden;}
h1 { font-family: 'Arial Black', sans-serif; font-weight: 900; text-align: center; color: #1a1a1a; font-size: 3rem !important; margin-bottom: 0px !important; }
.subtitle { text-align: center; font-family: 'Georgia', serif; font-weight: bold; font-size: 18px; margin-bottom: 30px; color: #1a1a1a; }
.stTextInput label { font-family: 'Courier New', monospace; font-weight: bold; text-transform: uppercase; color: #000; font-size: 14px; }
.stTextInput input { background-color: #E8D5B5; border: 2px solid #000 !important; border-radius: 0px; color: #000; padding: 10px; }
.stButton button { background-color: #DEB887; border: 2px solid #000; border-radius: 0px; box-shadow: 6px 6px 0px #000; color: #000; font-weight: 900; font-family: sans-serif; font-size: 24px; width: 100%; margin-top: 15px; transition: all 0.1s ease; }
.stButton button:active { box-shadow: 0px 0px 0px #000; transform: translate(6px, 6px); }
.terminal-box { border: 2px dashed #000; padding: 20px; font-family: 'Courier New', monospace; font-weight: bold; text-align: center; margin-top: 40px; background-color: transparent; }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

st.markdown("<h1>KNOW YOUR PEOPLE</h1>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Paste your YouTube url here & know your people thanks to me your friend Tiyas</div>", unsafe_allow_html=True)

video_url = st.text_input("ENTER YOUTUBE VIDEO URL", placeholder="https://youtube.com/watch?v=...")

if st.button("ANALYZE COMMENTS 🚀"):
    if not video_url:
        st.error("SYSTEM ERROR: Please enter a URL first.")
    else:
        terminal_placeholder = st.empty()
        
        # Step 1: Scrape
        terminal_placeholder.markdown("<div class='terminal-box'>> Establishing connection...<br>> Scraping data matrix...</div>", unsafe_allow_html=True)
        comments = get_youtube_comments(video_url)
        
        if not comments:
            terminal_placeholder.markdown("<div class='terminal-box'>> ERROR: Could not retrieve comments. Check URL or API Key.</div>", unsafe_allow_html=True)
        else:
            # Step 2: Analyze
            terminal_placeholder.markdown(f"<div class='terminal-box'>> {len(comments)} comments acquired.<br>> Initializing AI structural parsing...</div>", unsafe_allow_html=True)
            try:
                analytics = analyze_comments(comments)
                
                # Step 3: Display Results
                terminal_placeholder.markdown("<div class='terminal-box'>> SCAN COMPLETE.<br>> Outputting metrics below.</div>", unsafe_allow_html=True)
                st.success("✅ Process Executed.")
           	# Save the analytics to a local file
                with open("youtube_analytics_log.json", "a") as file:
                    file.write(analytics.model_dump_json() + "\n")
		     
                st.subheader("Data Matrix Output")
                col1, col2, col3 = st.columns(3)
                col1.metric("Comments Scanned", len(comments))
                col2.metric("Positive", f"{analytics.positive_percentage}%")
                col3.metric("Negative", f"{analytics.negative_percentage}%")
                
                # Format the topics array into a numbered list
                topics_display = "Top Entities Detected:\n"
                for i, topic in enumerate(analytics.top_topics):
                    topics_display += f"{i+1}. {topic}\n"
                
                st.code(topics_display, language="bash")
                
            except Exception as e:
                terminal_placeholder.markdown(f"<div class='terminal-box'>> AI ENGINE ERROR: {e}</div>", unsafe_allow_html=True)

else:
    st.markdown("<div class='terminal-box'>> Ready for input ...<br>> System standing by.</div>", unsafe_allow_html=True)

st.markdown("<hr style='border: 1px solid #000;'>", unsafe_allow_html=True)
col_a, col_b = st.columns([1, 1])
with col_a:
    st.markdown("**Status:** Idle")
with col_b:
    st.markdown("<div style='text-align: right;'>**Memory:** 64MB</div>", unsafe_allow_html=True)
