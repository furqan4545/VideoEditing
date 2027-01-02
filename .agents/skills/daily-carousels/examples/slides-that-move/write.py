import sys, pathlib, json; H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[3] / ".agents/skills/daily-carousels/kit"))
from slides import wall, loop, save
P = json.loads((H / "prompts.json").read_text()); D = "2027-01-02"
def p(n, title, k, **x): return loop(f"Prompt {n} of 7", title, k, **{**dict(prompt=P[k], where="Paste this in claude.ai", get="You get this slide", label="Made by Claude"), **x})
save(H, {"title": "Seven Claude prompts that make slides that move", "icon": "claude",
         "idea": "@agy_duah, 'Goodbye PowerPoint' (175,900 views on 783 followers): prompts only. Ours shows what each prompt really makes, moving.",
         "proof": "Every prompt was run through Claude (Sonnet) on 2 Jan 2027. The pages are Claude's own answers, unchanged, filmed frame by frame. Weak answers were fixed by changing the prompt, never the answer. The last prompt was run with the six pages in the same chat.",
         "facts": [{"says": "Artifacts are on the free plan; Slides exports to PowerPoint; the setting that must be on", "url": "https://support.claude.com/en/articles/9487310-what-are-artifacts-and-how-do-i-use-them", "checked": D},
                   {"says": "One drip a second wastes more than 3,000 gallons a year", "url": "https://www.epa.gov/watersense/fix-leak-week", "checked": D}]},
     [wall(["Close PowerPoint.", "7 Claude prompts make", "==slides that move.=="], ["open", "number", "chart", "steps", "versus", "close"], best={"open": 2.3, "close": 2.1}),
      p(1, "The __opening__ slide", "open", to=5.6),
      p(2, "A number that __counts__", "number", to=3.6),
      p(3, "A chart that __grows__", "chart", to=4.6),
      p(4, "A plan in __4 steps__", "steps", to=4.6),
      p(5, "Before and __after__", "versus", to=4.6),
      p(6, "The __last__ slide", "close", to=5.4),
      p(7, "All 6 in __one deck__", "join", get="You get one deck", key="→", where="Same chat, paste this", follow="Follow for more like this.")])
