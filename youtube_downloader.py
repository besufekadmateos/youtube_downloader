import os
import time
import yt_dlp

# DYNAMIC PATH: Automatically gets the directory where this script is saved
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# Creates a "downloads" folder inside the script's directory
DOWNLOAD_DIR = os.path.join(SCRIPT_DIR, "downloads")

# Ensure the downloads directory exists
if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)

# Setup output template inside the dynamic folder
SAVE_PATH = os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s")

# OPTIONAL: put cookies file here if you have it
COOKIES_FILE = None


def progress_hook(d):
    if d["status"] == "downloading":
        percent = d.get("_percent_str", "...")
        speed = d.get("_speed_str", "...")
        print(f"\rDownloading: {percent} at {speed}", end="")
    elif d["status"] == "finished":
        print("\nProcessing and finalizing file...")


def format_duration(seconds):
    if not seconds:
        return "Unknown"

    seconds = int(seconds)
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60

    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def search_youtube(query, max_results=10):
    ydl_opts = {"quiet": True, "extract_flat": True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        result = ydl.extract_info(
            f"ytsearch{max_results}:{query}", download=False
        )
    return result.get("entries", [])


def show_results(videos):
    print("\n" + "=" * 40)
    print("📺 YouTube Search Results:")
    print("=" * 40)
    for i, v in enumerate(videos, 1):
        title = v.get("title", "No title")
        duration = format_duration(v.get("duration"))
        print(f"{i}. {title} [{duration}]")
    print("=" * 40)


def download_video(url, mode="v"):
    base_opts = {
        "outtmpl": SAVE_PATH,
        "progress_hooks": [progress_hook],
        "retries": 10,
        "fragment_retries": 10,
        "sleep_interval": 2,
        "max_sleep_interval": 5,
        "concurrent_fragment_downloads": 1,
    }

    if COOKIES_FILE and os.path.exists(COOKIES_FILE):
        base_opts["cookiefile"] = COOKIES_FILE

    if mode == "a":
        base_opts["format"] = "bestaudio/best"
    else:
        # Downloads best video and audio separately and merges them
        base_opts["format"] = "bestvideo+bestaudio/best"

    for attempt in range(3):
        try:
            with yt_dlp.YoutubeDL(base_opts) as ydl:
                ydl.download([url])
            return True
        except Exception as e:
            print(f"\n⚠️ Attempt {attempt+1} failed: {e}")
            time.sleep(3)

    return False


def main():
    query = input("🔎 Search YouTube: ").strip()
    if not query:
        print("Search query cannot be empty.")
        return

    max_results = 10

    while True:
        videos = search_youtube(query, max_results)
        if not videos:
            print("No results found.")
            return

        show_results(videos)

        print("-> Type a number to select a video")
        print("-> Press ENTER to load 10 more results")

        choice = input("\nYour choice: ").strip()

        if choice == "":
            max_results += 10
            print("\n🔄 Loading more results...")
            continue

        try:
            choice_idx = int(choice)
            if 1 <= choice_idx <= len(videos):
                video = videos[choice_idx - 1]
                break
        except ValueError:
            pass

        print("❌ Invalid choice. Please try again.")

    url = video.get("url") or video.get("webpage_url")
    if not url and "id" in video:
        url = f"https://www.youtube.com/watch?v={video['id']}"

    if not url:
        print("❌ Could not resolve video URL.")
        return

    mode = input("\nDownload (v)ideo or (a)udio: ").strip().lower()
    if mode not in ["v", "a"]:
        mode = "v"

    print(f"\n⬇️ Starting download for: {video.get('title')}")
    print(f"📁 Saving to: {DOWNLOAD_DIR}\n")

    success = download_video(url, mode)

    if success:
        print("\n✅ Done!")
    else:
        print("\n❌ Download failed after multiple retries.")


if __name__ == "__main__":
    main()