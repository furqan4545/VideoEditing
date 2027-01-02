# The daily run

Every morning at about 7:10 a scheduled task in the Claude desktop app makes five posts and puts them in `~/Downloads/carousels_<date>/`, each with its caption. It never posts anything. Ali posts them himself.

| | |
|---|---|
| Task | `daily-seo-carousels`, "5 Instagram posts every morning" |
| When | `0 7 * * *`, local time, every day |
| Folder | this repo |
| What it does | [daily-task.md](daily-task.md). To change the daily run, change that file, not the task |
| The text inside the task | "Make today's five Instagram posts. Go to the VideoEditing repo, read `.agents/skills/daily-carousels/automation/daily-task.md` in full and follow it exactly", plus the list of things it must never do |

History: three slideshows a day since 25 Dec 2026, five posts a day since 2 Jan 2027 (slot 4 moves, slot 5 is one picture).

## Set it up on another Mac

1. Run `./setup.sh` in this repo. It installs the Python with Playwright that draws the slides, and ffmpeg.
2. Connect Monid in Claude. The searches on TikTok and Instagram cost about $0.02 a day.
3. Open this repo in the Claude desktop app and say: "create the scheduled task from automation/README.md".
4. Blender is only needed for a new 3D object in slot 5. The magnifying glass is ready made.

The list of topics, what was already made and the log live in `downloads/carousels/` and stay on the Mac. With an empty list, the first run fills it from that day's searches.
