import streamlit as st
import streamlit.components.v1 as components
import utils

# Set Page Configuration with premium title and icon
st.set_page_config(
    page_title="Ad-Free YouTube Viewer",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium CSS Styling (Glassmorphism & Cinema Theme)
st.markdown("""
<style>
    /* Dark Theme Base Adjustments */
    .stApp {
        background-color: #0F0F0F;
        color: #FFFFFF;
    }
    
    /* Global Card styling */
    .video-card {
        background: rgba(31, 31, 31, 0.6);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 12px;
        margin-bottom: 15px;
        transition: transform 0.2s ease, border 0.2s ease;
    }
    
    .video-card:hover {
        transform: translateY(-3px);
        border: 1px solid #E50914;
    }
    
    .video-title {
        font-size: 14px;
        font-weight: 600;
        margin-top: 8px;
        color: #FFFFFF;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
        height: 40px;
    }
    
    .video-meta {
        font-size: 12px;
        color: #AAAAAA;
        margin-top: 4px;
    }
    
    /* Sidebar styling */
    .css-1542z7w {
        background-color: #1F1F1F !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State variables
if "active_video_id" not in st.session_state:
    st.session_state.active_video_id = "AQvLMgtsTx8"  # Default video requested by user
if "active_video_title" not in st.session_state:
    st.session_state.active_video_title = "Welcome Video (AQvLMgtsTx8)"
if "search_results" not in st.session_state:
    st.session_state.search_results = []
if "search_query" not in st.session_state:
    st.session_state.search_query = ""

# Sidebar - Watch History & Playlists
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/e/e1/Logo_of_YouTube_%282015-2017%29.svg", width=120)
    st.title("Ad-Free Cinema")
    st.markdown("---")
    
    # Storage loading
    storage = utils.load_storage()
    
    # Section: Playlists
    st.subheader("📚 My Playlists")
    
    # Create Playlist Form
    with st.expander("➕ Create New Playlist"):
        new_playlist_name = st.text_input("Playlist Name", key="new_playlist_name", placeholder="Favorites, Study...")
        if st.button("Create", use_container_width=True):
            if new_playlist_name.strip():
                # Write placeholder dictionary key to initialize
                storage["playlists"][new_playlist_name.strip()] = []
                utils.save_storage(storage)
                st.success(f"Playlist '{new_playlist_name}' created!")
                st.rerun()
            else:
                st.error("Name cannot be empty!")
                
    playlists = storage.get("playlists", {})
    if playlists:
        selected_playlist = st.selectbox("Select Playlist", list(playlists.keys()))
        if selected_playlist:
            playlist_videos = playlists[selected_playlist]
            
            # Action: Delete Playlist
            if st.button("🗑️ Delete Selected Playlist", use_container_width=True):
                utils.delete_playlist(selected_playlist)
                st.toast(f"Deleted playlist: {selected_playlist}")
                st.rerun()
                
            st.markdown(f"**Videos in {selected_playlist}:**")
            if not playlist_videos:
                st.caption("No videos in this playlist yet.")
            else:
                for idx, v in enumerate(playlist_videos):
                    col_p1, col_p2 = st.columns([4, 1])
                    with col_p1:
                        if st.button(f"▶️ {v['title']}", key=f"pl_{selected_playlist}_{v['video_id']}_{idx}", use_container_width=True):
                            st.session_state.active_video_id = v["video_id"]
                            st.session_state.active_video_title = v["title"]
                            utils.add_to_history(v["video_id"], v["title"])
                            st.rerun()
                    with col_p2:
                        if st.button("❌", key=f"del_pl_{selected_playlist}_{v['video_id']}_{idx}"):
                            utils.remove_from_playlist(selected_playlist, v["video_id"])
                            st.toast(f"Removed from {selected_playlist}")
                            st.rerun()
    else:
        st.caption("No playlists created yet.")
        
    st.markdown("---")
    
    # Section: Watch History
    st.subheader("🕒 Watch History")
    history = storage.get("history", [])
    if history:
        if st.button("Clear History", use_container_width=True):
            storage["history"] = []
            utils.save_storage(storage)
            st.toast("Watch history cleared!")
            st.rerun()
            
        for idx, h in enumerate(history[:10]):  # Limit sidebar history to top 10
            if st.button(f"🎬 {h['title']}", key=f"hist_{h['video_id']}_{idx}", use_container_width=True):
                st.session_state.active_video_id = h["video_id"]
                st.session_state.active_video_title = h["title"]
                utils.add_to_history(h["video_id"], h["title"])
                st.rerun()
    else:
        st.caption("Your watch history is empty.")

# Main Screen Layout
col_main, col_search = st.columns([3, 2])

# Column 1: Active Video Player
with col_main:
    st.subheader("📺 Now Playing")
    
    # Render No-Cookie YouTube Embed Iframe
    iframe_src = f"https://www.youtube-nocookie.com/embed/{st.session_state.active_video_id}?autoplay=1&rel=0&modestbranding=1"
    
    # Embed the iframe inside streamlit component
    components.iframe(iframe_src, height=450)
    
    # Display Title
    st.markdown(f"### {st.session_state.active_video_title}")
    
    # Playback options / Save to playlist
    col_opt1, col_opt2 = st.columns([3, 2])
    with col_opt1:
        # Save active video to a playlist
        if playlists:
            target_pl = st.selectbox("Add currently playing to playlist:", list(playlists.keys()), key="add_to_pl_select")
            if st.button("💾 Save to Playlist", use_container_width=True):
                utils.add_to_playlist(target_pl, st.session_state.active_video_id, st.session_state.active_video_title)
                st.success(f"Added to {target_pl}!")
        else:
            st.caption("Create a playlist in the sidebar to bookmark this video.")
            
    with col_opt2:
        # Quick Copy Link
        watch_link = f"https://www.youtube.com/watch?v={st.session_state.active_video_id}"
        st.text_input("Original YouTube Link", value=watch_link, disabled=True)


# Column 2: Video Search & URL Input
with col_search:
    st.subheader("🔍 Search & Play")
    
    # Option 1: Direct URL Playback
    direct_url = st.text_input("Paste YouTube URL directly to play:", placeholder="https://www.youtube.com/watch?v=...", key="direct_url_input")
    if st.button("🚀 Play Direct Link", use_container_width=True):
        extracted_id = utils.get_video_id(direct_url)
        if extracted_id:
            # Add to play history (Retrieve basic title placeholder or fetch)
            video_title = f"Direct Link Video ({extracted_id})"
            st.session_state.active_video_id = extracted_id
            st.session_state.active_video_title = video_title
            utils.add_to_history(extracted_id, video_title)
            st.success("Video loaded successfully!")
            st.rerun()
        else:
            st.error("Invalid YouTube URL! Please verify.")
            
    st.markdown("<h4 style='text-align: center; color: #555555; margin: 15px 0;'>- OR -</h4>", unsafe_allow_html=True)
    
    # Option 2: Search Box
    search_q = st.text_input("Search YouTube videos:", placeholder="Enter keywords...", key="search_query_input")
    
    # Sorting Filter
    sort_options = {
        "Latest (Default)": "upload_date",
        "Most Viewed": "view_count",
        "Channel Popularity (Most Subscribers)": "relevance"
    }
    selected_sort_label = st.selectbox("Sort by:", list(sort_options.keys()), key="search_sort_selectbox")
    selected_sort = sort_options[selected_sort_label]
    
    if "search_sort" not in st.session_state:
        st.session_state.search_sort = "upload_date"
        
    search_triggered = st.button("🔍 Search", use_container_width=True)
    
    if search_triggered or (search_q and search_q != st.session_state.search_query) or (selected_sort != st.session_state.search_sort):
        if search_q.strip():
            st.session_state.search_query = search_q
            st.session_state.search_sort = selected_sort
            # Spinner feedback for API / Scrape delay
            with st.spinner("Searching YouTube (ad-free data)..."):
                st.session_state.search_results = utils.search_youtube(search_q, sort_by=selected_sort)
                
            if not st.session_state.search_results:
                st.warning("No videos found. Try different keywords.")
                
    # Display Search Results
    if st.session_state.search_results:
        st.markdown("##### Search Results:")
        for idx, item in enumerate(st.session_state.search_results):
            # Formulate card container
            with st.container():
                # Grid for thumbnail and info
                c_thumb, c_info = st.columns([1, 2])
                with c_thumb:
                    st.image(item["thumbnail"], use_container_width=True)
                with c_info:
                    st.markdown(f"<div class='video-title'>{item['title']}</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='video-meta'>🎬 {item['channel']} | ⏳ {item['duration']}<br>👁️ {item['views']} | 📅 {item['publish_time']}</div>", unsafe_allow_html=True)
                    if st.button("Play Video", key=f"play_search_{item['video_id']}_{idx}", use_container_width=True):
                        st.session_state.active_video_id = item["video_id"]
                        st.session_state.active_video_title = item["title"]
                        utils.add_to_history(item["video_id"], item["title"])
                        st.success(f"Playing: {item['title']}")
                        st.rerun()
            st.markdown("<hr style='margin: 10px 0; border-color: rgba(255,255,255,0.05);'>", unsafe_allow_html=True)
