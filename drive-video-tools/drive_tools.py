"""Shared Google Drive helpers. `drive` is a Drive v3 service, passed in so it can be faked in tests."""
import re
import time

FOLDER = "application/vnd.google-apps.folder"
VIDEO_EXTENSIONS = (".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".wmv", ".flv", ".mts", ".3gp")
RETRY_STATUS = {429, 500, 502, 503, 504}


def connect(*apis):
    """Google services from your own login. In Colab, run google.colab.auth.authenticate_user() first."""
    import google.auth
    from googleapiclient.discovery import build

    creds, _ = google.auth.default(scopes=[
        "https://www.googleapis.com/auth/drive", "https://www.googleapis.com/auth/spreadsheets"])
    return [build(name, version, credentials=creds, cache_discovery=False) for name, version in apis]


def run(request, tries=5, sleep=time.sleep):
    """Run a Google API request. Retry only errors that go away on their own."""
    for attempt in range(tries):
        try:
            return request.execute()
        except Exception as e:
            status = getattr(getattr(e, "resp", None), "status", None)
            if status not in RETRY_STATUS or attempt == tries - 1:
                raise
            sleep(min(2 ** attempt, 30))


def folder_id(link):
    """Accept a full Drive link or a plain ID."""
    m = re.search(r"/folders/([\w-]+)", link) or re.search(r"[?&]id=([\w-]+)", link)
    return m[1] if m else link.strip()


def natural_key(text):
    """Sort Episode 2 before Episode 10."""
    return [(0, int(t), "") if t.isdigit() else (1, 0, t.lower()) for t in re.split(r"(\d+)", text) if t]


def children(drive, parent):
    items, token = [], None
    while True:
        page = run(drive.files().list(
            q=f"'{parent}' in parents and trashed=false", pageSize=1000, pageToken=token,
            supportsAllDrives=True, includeItemsFromAllDrives=True,
            fields="nextPageToken,incompleteSearch,files(id,name,mimeType,webViewLink,description,"
                   "videoMediaMetadata(durationMillis))"))
        if page.get("incompleteSearch"):
            raise RuntimeError("Drive returned an incomplete list. Stopped so that no video is missed.")
        items += page.get("files", [])
        token = page.get("nextPageToken")
        if not token:
            return items


def find_videos(drive, root):
    """Every video under a folder. Each one gets `path`, the list of folder names above it."""
    queue, seen, videos = [(root, [])], set(), []
    while queue:
        current, path = queue.pop(0)
        if current in seen:
            continue
        seen.add(current)
        for f in children(drive, current):
            if f["mimeType"] == FOLDER:
                queue.append((f["id"], path + [f["name"]]))
            elif f["mimeType"].startswith("video/") or f["name"].lower().endswith(VIDEO_EXTENSIONS):
                videos.append({**f, "path": path})
    return sorted(videos, key=lambda v: (natural_key("/".join(v["path"])), natural_key(v["name"])))
