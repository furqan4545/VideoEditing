import sys, pathlib; H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[3] / ".agents/skills/daily-carousels/kit"))
from pack import group, pack, save
D = "2027-01-02"; HELP = "https://support.google.com/websearch/answer/2466433"; DEV = "https://developers.google.com/search/docs/monitor-debug/search-operators"
save(H, {"title": "27 things to type into Google", "icon": "google",
         "idea": "@cyber_mind_space, 'Google like a hacker' (5,974 likes, 36 times what that account gets): 13 filters for security people. Ours is for people with a business, with ready lines for a rival and for your own site.",
         "proof": "On 2 Jan 2027: star, numbers, minus, site, minus site, filetype, intitle, before, after, timer and color picker were typed into google.com and the results read. The rest is word for word from Google's own help pages (exact words, dates, file types, imagesize, calculator, units).",
         "facts": [{"says": "exact words, minus, site, before, after, both dates, filetype", "url": HELP, "checked": D},
                   {"says": "filetype, imagesize only in Google Images, site takes a domain or the start of an address", "url": DEV, "checked": D},
                   {"says": "Excel and PDF are file types Google can search", "url": "https://developers.google.com/search/docs/crawling-indexing/indexable-file-types", "checked": D},
                   {"says": "the search box does maths and converts units", "url": "https://support.google.com/websearch/answer/3284611", "checked": D}]},
     pack(["Google like", "a ==detective.=="], "27 things to type. Change the [blue words].",
          left=[group("The filters", [['"[dripping tap]"', "these exact words"], ["jaguar -[car]", "without this word"], ['"fix a * tap"', "any word at the star"],
                                      ["laptop [$300]..[$500]", "numbers in between"], ["after:[2026]", "newer pages"], ["before:[2012]", "older pages"], ["after:[2024] before:[2026]", "between dates"],
                                      ["site:[reddit.com]", "one website"], ["-site:[reddit.com]", "all but this website"], ["filetype:pdf", "PDF files"], ["filetype:xlsx", "Excel files"],
                                      ['intitle:"[price list]"', "words in the title"], ["imagesize:[800x600]", "picture size (Images)"]]),
                group("Tools inside the box", [["timer [10 minutes]", "starts a timer"], ["color picker", "any color's code"], ["[15% of 340]", "does the math"], ["[45 miles in km]", "converts it"]])],
          right=[group("Watch a rival", [["site:[rival.com] after:[2026-12-01]", "new or changed since that day"], ["site:[rival.com] filetype:pdf", "their PDFs, like price lists"],
                                         ['"[Rival Name]" -site:[rival.com]', "who writes about them"], ['site:reddit.com "[Rival Name]"', "what buyers say about them"],
                                         ['site:[rival.com] "[free delivery]"', "every page with that promise"]], long=True),
                 group("Check your own site", [["site:[yoursite.com]", "your pages that Google shows"], ['"[Your Name]" -site:[yoursite.com]', "who talks about you"],
                                               ['"[your sentence]" -site:[yoursite.com]', "who copied your words"], ['site:[yoursite.com] "[old price]"', "pages you forgot to change"],
                                               ['"[your old phone number]"', "sites that still show it"]], long=True)],
          source="Source: Google Help and live searches, 2 Jan 2027", box={"icon": "google", "text": "site:[rival.com] filetype:pdf"}, hero="magnifier"))
