import sys
import os

# Add workspace path to python path
sys.path.append(r"c:\Users\Beautiful\Desktop\Everyday coding\20260611skill_test")
import utils

def test_url_parser():
    test_cases = [
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://www.youtube.com/embed/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://www.youtube.com/shorts/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://m.youtube.com/watch?v=dQw4w9WgXcQ&t=10s", "dQw4w9WgXcQ"),
        ("  https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ  ", "dQw4w9WgXcQ")
    ]
    
    print("Running URL Parser Tests...")
    for idx, (url, expected) in enumerate(test_cases):
        result = utils.get_video_id(url)
        assert result == expected, f"Case {idx} failed: got {result}, expected {expected} for URL: {url}"
    print("All URL parser tests passed!")

def test_storage():
    print("Running Storage Tests...")
    # Add dummy history
    utils.add_to_history("dQw4w9WgXcQ", "Test Rickroll")
    
    # Load storage and verify
    data = utils.load_storage()
    assert len(data["history"]) > 0, "History was not saved!"
    assert data["history"][0]["video_id"] == "dQw4w9WgXcQ"
    
    # Add playlist item
    utils.add_to_playlist("Test Playlist", "dQw4w9WgXcQ", "Test Rickroll")
    data_playlist = utils.load_storage()
    assert "Test Playlist" in data_playlist["playlists"], "Playlist was not created!"
    assert len(data_playlist["playlists"]["Test Playlist"]) == 1
    
    # Cleanup storage file
    if os.path.exists("storage.json"):
        os.remove("storage.json")
    print("All storage tests passed!")

if __name__ == "__main__":
    try:
        test_url_parser()
        test_storage()
        print("Verification script executed successfully with ZERO issues!")
    except AssertionError as e:
        print(f"Assertion Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected Error: {e}", file=sys.stderr)
        sys.exit(1)
