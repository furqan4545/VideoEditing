PROMPT: Make one full-screen slide as a web page. Title, very big: Quick Drip. Under it, big: Your building, dry by tonight. A huge drop of water falls, hits the title and throws rings across the screen. Deep blue. Repeat every 3 seconds.

ANSWER:
I couldn't save or run the page. The only tool that could write a local file was refused permission, and I have no file-writing tool here. So it is not deployed and nothing has been run.

Save this as `index.html` and open it:

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Quick Drip</title>
<style>
  :root { --t: 3s; --hit: 1.05s; }
  * { margin: 0; box-sizing: border-box; }
  html, body { height: 100%; overflow: hidden; }
  body {
    background: radial-gradient(120% 90% at 50% 40%, #0a3a9e 0%, #04195a 45%, #010a28 100%);
    font-family: "SF Pro Display", -apple-system, "Helvetica Neue", Inter, system-ui, sans-serif;
    color: #fff;
  }
  .stage { position: fixed; inset: 0; }
  .center { position: absolute; left: 50%; top: 42%; width: 0; height: 0; }

  .ring {
    position: absolute; left: 0; top: 0;
    width: 150vmax; height: 150vmax; margin: -75vmax 0 0 -75vmax;
    border-radius: 50%;
    border: max(3px, .7vmin) solid rgba(140,200,255,.85);
    box-shadow: 0 0 3vmin rgba(90,170,255,.55), inset 0 0 3vmin rgba(90,170,255,.35);
    opacity: 0; transform: scale(.01);
    animation: ring var(--t) cubic-bezier(.16,.7,.3,1) infinite;
    animation-delay: calc(var(--hit) + var(--i) * .16s);
  }
  @keyframes ring {
    0%   { transform: scale(.01); opacity: .95; }
    62%  { transform: scale(1);   opacity: 0; }
    100% { transform: scale(1);   opacity: 0; }
  }

  .flash {
    position: absolute; left: 0; top: 0; width: 70vmax; height: 70vmax; margin: -35vmax 0 0 -35vmax;
    background: radial-gradient(closest-side, rgba(120,190,255,.55), rgba(120,190,255,0));
    opacity: 0; animation: flash var(--t) ease-out infinite;
  }
  @keyframes flash {
    0%, 34%  { opacity: 0; transform: scale(.3); }
    36%      { opacity: 1; transform: scale(.6); }
    60%,100% { opacity: 0; transform: scale(1.1); }
  }

  .drop {
    position: absolute; left: 0; top: 0; width: 24vmin; height: 33.6vmin;
    margin: -16.8vmin 0 0 -12vmin; transform-origin: 50% 100%;
    animation: fall var(--t) infinite;
    filter: drop-shadow(0 0 2.5vmin rgba(90,170,255,.7));
  }
  .drop svg { width: 100%; height: 100%; display: block; }
  @keyframes fall {
    0%   { transform: translateY(-62vh) scale(.92,1.05); opacity: 0; animation-timing-function: linear; }
    4%   { opacity: 1; animation-timing-function: cubic-bezier(.55,0,.9,.6); }
    33%  { transform: translateY(-5vmin) scale(.82,1.22); opacity: 1; }
    35%  { transform: translateY(-1vmin) scale(1.25,.45); opacity: 1; }
    38%  { transform: translateY(1vmin) scale(1.5,.06); opacity: 0; }
    100% { transform: translateY(1vmin) scale(1.5,.06); opacity: 0; }
  }

  .copy { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 0 4vw; text-align: center; }
  h1 {
    font-size: min(21vw, 38vh); font-weight: 800; line-height: .9; letter-spacing: -.045em;
    margin-top: -4vh; text-wrap: balance;
    background: linear-gradient(180deg, #fff 30%, #9fd2ff 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
    transform-origin: 50% 60%;
    animation: hit var(--t) infinite;
  }
  @keyframes hit {
    0%, 35%  { transform: none; }
    38%      { transform: translateY(2.2vmin) scale(1.02,.92); }
    43%      { transform: translateY(-.9vmin) scale(.995,1.03); }
    49%      { transform: translateY(.4vmin) scale(1,.99); }
    56%,100% { transform: none; }
  }
  p {
    margin-top: 3.2vh; font-size: min(5.2vw, 9vh); font-weight: 600; letter-spacing: -.02em;
    color: #cfe6ff; text-wrap: balance;
    animation: hit2 var(--t) infinite;
  }
  @keyframes hit2 {
    0%, 37%  { transform: none; }
    41%      { transform: translateY(1.2vmin); }
    47%      { transform: translateY(-.5vmin); }
    54%,100% { transform: none; }
  }

  @media (prefers-reduced-motion: reduce) {
    .ring, .flash, .drop, h1, p { animation: none; }
    .drop { opacity: 0; }
    .ring { opacity: .35; transform: scale(calc(var(--i) * .15 + .1)); }
  }
</style>
</head>
<body>
<main class="stage">
  <div class="center">
    <div class="flash"></div>
    <div class="ring" style="--i:0"></div>
    <div class="ring" style="--i:1"></div>
    <div class="ring" style="--i:2"></div>
    <div class="ring" style="--i:3"></div>
    <div class="ring" style="--i:4"></div>
  </div>
  <div class="copy">
    <h1>Quick Drip</h1>
    <p>Your building, dry by tonight.</p>
  </div>
  <div class="center">
    <div class="drop">
      <svg viewBox="0 0 100 140" aria-hidden="true">
        <defs>
          <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stop-color="#d6ecff"/>
            <stop offset=".45" stop-color="#5fb0ff"/>
            <stop offset="1" stop-color="#1558d6"/>
          </linearGradient>
        </defs>
        <path d="M50 3 C50 3 7 62 7 93 a43 43 0 0 0 86 0 C93 62 50 3 50 3Z" fill="url(#g)"/>
        <path d="M30 88 C30 74 38 62 46 52" stroke="#fff" stroke-opacity=".75" stroke-width="6" stroke-linecap="round" fill="none"/>
      </svg>
    </div>
  </div>
</main>
</body>
</html>
```

The drop falls for about a second, flattens into "Quick Drip", and five rings spread across the screen. The title and subtitle dip and spring back, and the whole thing repeats every 3 seconds. If you grant the Playwright permission, I can write the file and run it once.