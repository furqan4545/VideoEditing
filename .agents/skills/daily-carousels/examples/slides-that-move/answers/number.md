PROMPT: Make one full-screen slide as a web page. The screen fills with blue water in two seconds, from the bottom to the top. At the same time a giant white number counts from zero to 3,000. Big text under it: gallons a year, lost to one dripping tap.

ANSWER:
I can't write files in this session (no file or shell tool), so nothing has been saved or run. Here is the whole slide. Save it as `index.html` and open it in a browser.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>One dripping tap</title>
<style>
  :root { --ink: #fff; }
  * { box-sizing: border-box; margin: 0; }
  html, body { height: 100%; overflow: hidden; background: #07131f; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
    color: var(--ink);
  }

  /* Water: rises from bottom to top, driven by --p (0 to 1) */
  .water {
    position: fixed; inset: 0;
    transform: translate3d(0, calc((1 - var(--p, 0)) * 100%), 0);
    background: linear-gradient(180deg, #2b9cf2 0%, #1473d6 45%, #0a4aa8 100%);
    will-change: transform;
  }
  .wave {
    position: absolute; left: 0; bottom: calc(100% - 1px);
    width: 200%; height: clamp(24px, 5vh, 56px);
    animation: drift 2.4s linear infinite;
    opacity: calc(1 - var(--p, 0) * 0.0); /* stays until full */
  }
  .wave path { fill: #2b9cf2; }
  @keyframes drift { to { transform: translateX(-50%); } }

  /* Slide */
  .slide {
    position: fixed; inset: 0;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    text-align: center;
    padding: 4vh 6vw;
    text-shadow: 0 2px 40px rgba(4, 30, 70, .35);
  }
  .num {
    font-size: clamp(7rem, 32vw, 30rem);
    font-weight: 800;
    letter-spacing: -0.045em;
    line-height: .9;
    font-variant-numeric: tabular-nums;
  }
  .label {
    margin-top: 3vh;
    max-width: 18ch;
    font-size: clamp(1.8rem, 5.2vw, 5rem);
    font-weight: 600;
    letter-spacing: -0.02em;
    line-height: 1.1;
    text-wrap: balance;
  }

  @media (prefers-reduced-motion: reduce) {
    .wave { animation: none; }
  }
</style>
</head>
<body>
  <div class="water" id="water" aria-hidden="true">
    <svg class="wave" viewBox="0 0 1200 40" preserveAspectRatio="none">
      <path d="M0 40 V20 Q75 0 150 20 T300 20 T450 20 T600 20 T750 20 T900 20 T1050 20 T1200 20 V40 Z"/>
    </svg>
  </div>

  <main class="slide">
    <div class="num" id="num" aria-label="3,000">0</div>
    <p class="label">gallons a year, lost to one dripping tap</p>
  </main>

<script>
  const DURATION = 2000, TARGET = 3000;
  const water = document.getElementById('water');
  const num = document.getElementById('num');
  const fmt = new Intl.NumberFormat('en-US');
  const ease = t => 1 - Math.pow(1 - t, 3); // easeOutCubic, shared by water and number

  const set = p => {
    water.style.setProperty('--p', p);
    num.textContent = fmt.format(Math.round(TARGET * p));
  };

  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    set(1);
  } else {
    set(0);
    let start;
    const tick = now => {
      start ??= now;
      const t = Math.min((now - start) / DURATION, 1);
      set(ease(t));
      if (t < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
</script>
</body>
</html>
```

- **Same clock:** the water and the number share one timer and one easing curve. Both start at the same moment, both finish at 2 seconds, and the number lands exactly on 3,000.
- **Wave edge:** a drifting wave edge sits on top of the water as it rises.
- **Reduced motion:** with reduced motion turned on, the slide shows the finished state straight away.

I haven't opened it, so the result is untested.