"""Runs the prompts through Claude (all at once, answers are kept in answers/), then films Claude's own pages, unchanged, frame by frame.
Weak answer? Change the words in prompts.json and run again. Never touch an answer."""
import json, pathlib, sys; H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[3] / ".agents/skills/daily-carousels/kit"))
from concurrent.futures import ProcessPoolExecutor
from claude import Claude, html_of
from record import Film
P = json.loads((H / "prompts.json").read_text())

def film(k):
    page = html_of((H / "answers" / f"{k}.md").read_text().split("ANSWER:\n", 1)[1])
    with Film(H) as f: f.page(k, html=page, **(dict(seconds=6.9, keys=[(t, "ArrowRight") for t in (.8, 1.9, 3.0, 3.9, 4.8)]) if k == "join" else dict(seconds=6)))

if __name__ == "__main__":
    six = {k: v for k, v in P.items() if k != "join"}
    with Claude(H) as c: A = c.ask_all(six)
    f = H / "answers" / "join.md"
    if not f.exists():  # the last prompt needs the six pages in the same chat
        with Claude(H) as c: c.ask("join", "Here are the 6 slides you made for me in this chat.\n\n" + "\n\n".join(f"Slide {i}:\n```html\n{html_of(a)}```" for i, a in enumerate(A.values(), 1)) + "\n\n" + P["join"])
    with ProcessPoolExecutor(7) as ex: list(ex.map(film, sys.argv[1:] or P))
