import os

from dotenv import load_dotenv

# override=True: .env must win over a stale value already sitting in the
# process environment (an old shell export, a hardcoded IDE run-config
# variable, etc.) -- otherwise load_dotenv() silently keeps the old one.
load_dotenv(override=True)

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is not set. Copy .env.example to .env and fill it in.")

# Telegram Bot API refuses to download files larger than this via getFile.
MAX_DOWNLOAD_SIZE_BYTES = 20 * 1024 * 1024

# Telegram Bot API refuses to upload files larger than this via send* methods.
MAX_UPLOAD_SIZE_BYTES = 50 * 1024 * 1024

VIDEO_NOTE_SIZE = 480
FFMPEG_TIMEOUT_SECONDS = 120

# Cap resolution for link downloads so they don't drag in oversized files.
YTDLP_MAX_HEIGHT = 720
YTDLP_SOCKET_TIMEOUT_SECONDS = 20
YTDLP_RETRIES = 3
DOWNLOAD_TIMEOUT_SECONDS = 180

# Optional Netscape-format cookies file (see README) used to authenticate
# yt-dlp requests when a post requires a logged-in session. Only used if the
# file actually exists.
YTDLP_COOKIES_FILE = os.getenv("YTDLP_COOKIES_FILE", "cookies.txt")
