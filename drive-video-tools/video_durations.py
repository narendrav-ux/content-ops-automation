"""Write the length of every video in a Drive folder to a Google Sheet tab.

python video_durations.py <folder> <sheet ID> --tab Durations

The tab is cleared first, so use a tab made for this report.
"""
import argparse

from drive_tools import connect, find_videos, folder_id, run


def fmt(seconds):
    h, rest = divmod(round(seconds), 3600)
    m, s = divmod(rest, 60)
    return f"{h:02}:{m:02}:{s:02}" if h else f"{m:02}:{s:02}"


def report(videos):
    rows = [["No.", "File", "Folder", "Duration", "Link"]]
    for i, v in enumerate(videos, 1):
        ms = v.get("videoMediaMetadata", {}).get("durationMillis")
        rows.append([i, v["name"], "/".join(v["path"]) or "/", fmt(int(ms) / 1000) if ms else "not ready in Drive",
                     v.get("webViewLink", "")])
    return rows


def main():
    ap = argparse.ArgumentParser(description="List video lengths from Google Drive in a Google Sheet.")
    ap.add_argument("folder")
    ap.add_argument("sheet_id")
    ap.add_argument("--tab", default="Durations")
    a = ap.parse_args()
    drive, sheets = connect(("drive", "v3"), ("sheets", "v4"))
    rows = report(find_videos(drive, folder_id(a.folder)))
    values = sheets.spreadsheets().values()
    run(values.clear(spreadsheetId=a.sheet_id, range=a.tab))
    # RAW keeps 05:32 as text instead of turning it into a time of day
    run(values.update(spreadsheetId=a.sheet_id, range=f"{a.tab}!A1", valueInputOption="RAW", body={"values": rows}))
    print(f"{len(rows) - 1} videos written")


if __name__ == "__main__":
    main()
