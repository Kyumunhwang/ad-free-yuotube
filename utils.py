import os
import json
import re
import urllib.parse
from typing import Dict, List, Any, Optional
import requests
from bs4 import BeautifulSoup

# File path for local storage
STORAGE_FILE = "storage.json"

def get_video_id(url: str) -> Optional[str]:
    """
    Extracts the YouTube Video ID from a given URL.
    Supports standard, short, embed, and mobile URLs.
    
    Args:
        url: The YouTube URL string.
        
    Returns:
        The 11-character Video ID or None if not found.
    """
    if not url:
        return None
        
    # Clean whitespace
    url = url.strip()
    
    # Regular expressions for different YouTube URL formats
    patterns = [
        r"(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})",
        r"(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]{11})",
        r"(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]{11})",
        r"(?:https?://)?(?:www\.)?youtube\.com/shorts/([a-zA-Z0-9_-]{11})",
        r"(?:https?://)?(?:www\.)?youtube-nocookie\.com/embed/([a-zA-Z0-9_-]{11})",
        r"(?:https?://)?(?:m\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})"
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
            
    # Try parsing query parameters manually as fallback
    try:
        parsed = urllib.parse.urlparse(url)
        if parsed.hostname in ('youtube.com', 'www.youtube.com', 'm.youtube.com'):
            query = urllib.parse.parse_qs(parsed.query)
            if 'v' in query and len(query['v']) > 0:
                return query['v'][0]
    except Exception:
        pass
        
    return None

def load_storage() -> Dict[str, Any]:
    """
    Loads user storage data (history and playlists) from a local JSON file.
    
    Returns:
        A dictionary containing 'history' and 'playlists'.
    """
    default_data = {
        "history": [],
        "playlists": {}
    }
    
    if not os.path.exists(STORAGE_FILE):
        return default_data
        
    try:
        with open(STORAGE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Ensure keys exist
            if "history" not in data:
                data["history"] = []
            if "playlists" not in data:
                data["playlists"] = {}
            return data
    except Exception:
        return default_data

def save_storage(data: Dict[str, Any]) -> bool:
    """
    Saves user storage data to the local JSON file.
    
    Args:
        data: The storage dictionary to serialize.
        
    Returns:
        True if save was successful, False otherwise.
    """
    try:
        with open(STORAGE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return True
    except Exception:
        return False

def add_to_history(video_id: str, title: str) -> None:
    """
    Adds a video to the recently played history. Limits history to 50 items.
    
    Args:
        video_id: The YouTube 11-char Video ID.
        title: The title of the video.
    """
    data = load_storage()
    history = data["history"]
    
    # Remove existing entry to move it to the top
    history = [item for item in history if item["video_id"] != video_id]
    
    # Prepend new item
    history.insert(0, {
        "video_id": video_id,
        "title": title,
        "thumbnail": f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"
    })
    
    # Keep only the last 50 entries
    data["history"] = history[:50]
    save_storage(data)

def add_to_playlist(playlist_name: str, video_id: str, title: str) -> None:
    """
    Adds a video to a specific bookmark playlist. Creates the playlist if it doesn't exist.
    
    Args:
        playlist_name: Name of the playlist.
        video_id: YouTube Video ID.
        title: Title of the video.
    """
    data = load_storage()
    playlists = data["playlists"]
    
    if playlist_name not in playlists:
        playlists[playlist_name] = []
        
    # Prevent duplicates
    if not any(item["video_id"] == video_id for item in playlists[playlist_name]):
        playlists[playlist_name].append({
            "video_id": video_id,
            "title": title,
            "thumbnail": f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"
        })
        
    data["playlists"] = playlists
    save_storage(data)

def remove_from_playlist(playlist_name: str, video_id: str) -> None:
    """
    Removes a video from a playlist.
    
    Args:
        playlist_name: Name of the playlist.
        video_id: YouTube Video ID.
    """
    data = load_storage()
    playlists = data["playlists"]
    
    if playlist_name in playlists:
        playlists[playlist_name] = [item for item in playlists[playlist_name] if item["video_id"] != video_id]
        data["playlists"] = playlists
        save_storage(data)

def delete_playlist(playlist_name: str) -> None:
    """
    Deletes a playlist entirely.
    
    Args:
        playlist_name: Name of the playlist to delete.
    """
    data = load_storage()
    playlists = data["playlists"]
    
    if playlist_name in playlists:
        del playlists[playlist_name]
        data["playlists"] = playlists
        save_storage(data)

def search_youtube(query: str, sort_by: str = "upload_date") -> List[Dict[str, Any]]:
    """
    Performs a lightweight scrape of YouTube search results without an API key.
    Extracts video metadata from initial HTML payload data.
    
    Args:
        query: Search keywords.
        sort_by: Sorting parameter (upload_date, view_count, relevance). Default is upload_date.
        
    Returns:
        A list of dictionaries representing search results, containing:
        video_id, title, thumbnail, duration, channel, views, and publish_time.
    """
    results: List[Dict[str, Any]] = []
    if not query:
        return results
        
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/119.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9"
    }
    
    sp_mapping = {
        "upload_date": "CAI%3D",
        "view_count": "CAM%3D",
        "relevance": "qgY%3D"
    }
    sp_val = sp_mapping.get(sort_by, "CAI%3D")
    
    encoded_query = urllib.parse.quote_plus(query)
    search_url = f"https://www.youtube.com/results?search_query={encoded_query}&sp={sp_val}"
    
    try:
        response = requests.get(search_url, headers=headers, timeout=10)
        if response.status_code != 200:
            return results
            
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Locate the script tag holding the initial page rendering data
        script_tag = None
        for script in soup.find_all("script"):
            if script.string and "var ytInitialData =" in script.string:
                script_tag = script.string
                break
                
        if not script_tag:
            return results
            
        # Parse the JSON out of the script tag
        start_idx = script_tag.find("var ytInitialData =") + len("var ytInitialData =")
        end_idx = script_tag.find("};", start_idx) + 1
        json_str = script_tag[start_idx:end_idx].strip()
        
        data = json.loads(json_str)
        
        # Dig into the search results contents block
        # Path: contents -> twoColumnSearchResultsRenderer/twoColumnSearchResultRenderer -> primaryContents -> sectionListRenderer -> contents
        two_column = (
            data.get("contents", {}).get("twoColumnSearchResultsRenderer") or 
            data.get("contents", {}).get("twoColumnSearchResultRenderer") or 
            {}
        )
        section_list = two_column.get("primaryContents", {}).get("sectionListRenderer", {})
        sections = section_list.get("contents", [])
        
        item_section = None
        for section in sections:
            if "itemSectionRenderer" in section:
                item_section = section["itemSectionRenderer"]
                break
                
        if not item_section:
            return results
            
        contents = item_section.get("contents", [])
        
        for item in contents:
            if "videoRenderer" not in item:
                continue
                
            renderer = item["videoRenderer"]
            
            video_id = renderer.get("videoId")
            if not video_id:
                continue
                
            # Parse title text safely
            title_obj = renderer.get("title", {})
            title = ""
            if "runs" in title_obj and len(title_obj["runs"]) > 0:
                title = title_obj["runs"][0].get("text", "")
            elif "simpleText" in title_obj:
                title = title_obj["simpleText"]
                
            # Thumbnail URL
            thumbnail = f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"
            
            # Duration/Length
            duration = "Unknown"
            length_obj = renderer.get("lengthText", {})
            if "simpleText" in length_obj:
                duration = length_obj["simpleText"]
            elif "runs" in length_obj and len(length_obj["runs"]) > 0:
                duration = length_obj["runs"][0].get("text", "")
                
            # Channel Name
            channel = "Unknown"
            owner_obj = renderer.get("ownerText", {})
            if "runs" in owner_obj and len(owner_obj["runs"]) > 0:
                channel = owner_obj["runs"][0].get("text", "")
                
            # Views count
            views = "0 views"
            views_obj = renderer.get("viewCountText", {})
            if "simpleText" in views_obj:
                views = views_obj["simpleText"]
            elif "runs" in views_obj and len(views_obj["runs"]) > 0:
                views = views_obj["runs"][0].get("text", "")
                
            # Published Time
            publish_time = "Recently"
            publish_obj = renderer.get("publishedTimeText", {})
            if "simpleText" in publish_obj:
                publish_time = publish_obj["simpleText"]
                
            results.append({
                "video_id": video_id,
                "title": title,
                "thumbnail": thumbnail,
                "duration": duration,
                "channel": channel,
                "views": views,
                "publish_time": publish_time
            })
            
            # Limit to top 20 search results
            if len(results) >= 20:
                break
                
    except Exception as e:
        # Logging error silently, returning what has been parsed
        print(f"Scraper Error: {e}")
        
    return results

def generate_summary(video_id: str, api_key: str) -> str:
    """
    Fetches the YouTube transcript and generates a timeline-based summary using Gemini Pro.
    
    Args:
        video_id: The YouTube 11-char Video ID.
        api_key: The Gemini API Key.
        
    Returns:
        A formatted markdown string of the summary, or an error message.
    """
    if not api_key:
        return "⚠️ Please enter your Gemini API Key in the sidebar to generate a summary."
        
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        api = YouTubeTranscriptApi()
        
        # Try fetching in Korean first, fallback to English, then translate
        transcript_data = None
        try:
            transcript_data = api.fetch(video_id, languages=['ko'])
        except Exception:
            try:
                transcript_data = api.fetch(video_id, languages=['en'])
            except Exception:
                try:
                    # Get list of transcripts and find/translate
                    transcript_list = api.list(video_id)
                    try:
                        transcript_data = transcript_list.find_transcript(['ko', 'en'])
                    except Exception:
                        # Fallback to translating any available transcript
                        for t in transcript_list:
                            transcript_data = t.translate('ko')
                            break
                except Exception:
                    pass
                    
        if not transcript_data:
            return "❌ No transcript or subtitles available for this video."

        cues = list(transcript_data)
        if not cues:
            return "❌ No transcript text could be retrieved."

        # Chunk transcripts to fit prompt comfortably (e.g. 90-second chunks)
        blocks = []
        current_block = []
        current_start = 0.0
        
        for cue in cues:
            if cue.start - current_start >= 90.0:
                if current_block:
                    blocks.append({
                        "start": current_start,
                        "text": " ".join(current_block)
                    })
                current_block = [cue.text]
                current_start = cue.start
            else:
                current_block.append(cue.text)
                
        if current_block:
            blocks.append({
                "start": current_start,
                "text": " ".join(current_block)
            })

        # Format transcript text with timestamps
        formatted_text = []
        for b in blocks:
            minutes = int(b["start"] // 60)
            seconds = int(b["start"] % 60)
            timestamp = f"{minutes:02d}:{seconds:02d}"
            formatted_text.append(f"[{timestamp}] {b['text']}")
            
        transcript_text = "\n".join(formatted_text)
        
        # Configure Gemini Generative AI SDK
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        prompt = (
            "You are a YouTube video summarizer.\n"
            "Create a structured, timeline-based summary (e.g., 00:00 - 01:30: Summary text) "
            "breaking down the video's content into logical paragraphs with time ranges. "
            "Explain what is happening in each time segment in a detailed but concise manner.\n"
            "All output must be written in Korean.\n"
            "Do not write any introductory or concluding text, only return the markdown timeline summary.\n\n"
            f"Transcript:\n{transcript_text}"
        )
        
        response = model.generate_content(prompt)
        return response.text
        
    except Exception as e:
        return f"❌ Error generating summary: {str(e)}"

