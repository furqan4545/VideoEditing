PROMPT: (the six pages above, in the same chat) Join the 6 slides into one page. The right arrow key goes to the next slide. Every slide starts from zero when it opens.

ANSWER:
I couldn't save the file: the Write tool is disabled in this session, and I have no shell. Here is the full page. Save it as `index.html` and open it. I haven't run it.

The right arrow goes to the next slide, and the left arrow goes back. Each slide is its own iframe, rebuilt every time it opens, so every animation and timer starts from zero.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Quick Drip</title>
<style>
  *{margin:0;box-sizing:border-box}
  html,body{height:100%;overflow:hidden;background:#000}
  iframe{position:fixed;inset:0;width:100%;height:100%;border:0;display:none;pointer-events:none}
  iframe.on{display:block}
</style>
</head>
<body>
<iframe id="f0" title="Slide 1"></iframe>
<iframe id="f1" title="Slide 2"></iframe>
<iframe id="f2" title="Slide 3"></iframe>
<iframe id="f3" title="Slide 4"></iframe>
<iframe id="f4" title="Slide 5"></iframe>
<iframe id="f5" title="Slide 6"></iframe>

<script type="text/html" id="s0">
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
</script>

<script type="text/html" id="s1">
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
  }
  .wave path { fill: #2b9cf2; }
  @keyframes drift { to { transform: translateX(-50%); } }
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
  const ease = t => 1 - Math.pow(1 - t, 3);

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
<\/script>
</body>
</html>
</script>

<script type="text/html" id="s2">
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Leaks per month</title>
<style>
  *{box-sizing:border-box;margin:0}
  html,body{height:100vh}
  body{
    background:#fff;color:#111;
    font-family:-apple-system,"SF Pro Display",Inter,system-ui,sans-serif;
    display:grid;grid-template-rows:auto minmax(0,1fr);
    padding:5vh 6vw;gap:4vh;overflow:hidden;
  }
  h1{font-size:clamp(28px,5.2vw,84px);font-weight:700;letter-spacing:-.025em;line-height:1.1}
  .chart{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));grid-template-rows:minmax(0,1fr);gap:4vw}
  .col{display:grid;grid-template-rows:minmax(0,1fr) auto;gap:2vh;min-height:0}
  .plot{container-type:size;display:flex;align-items:flex-end;justify-content:center;min-height:0}
  .stack{display:flex;flex-direction:column;align-items:center;width:100%}
  .num{
    --nh:clamp(40px,8vw,130px);
    font-size:var(--nh);height:var(--nh);line-height:1;margin-bottom:1.5vh;
    font-weight:700;font-variant-numeric:tabular-nums;
    opacity:0;animation:show .5s ease-out forwards;animation-delay:var(--d);
  }
  .bar{
    width:100%;max-width:220px;height:0;background:#0a6cff;border-radius:14px 14px 0 0;
    --h:calc(var(--v)/41*(100cqh - clamp(40px,8vw,130px) - 1.5vh));
    animation:grow .9s cubic-bezier(.2,.8,.2,1) forwards;animation-delay:var(--d);
  }
  .bar.g{background:#1fa35a}
  .mo{font-size:clamp(28px,5vw,80px);font-weight:600;text-align:center;line-height:1.1}
  @keyframes grow{to{height:var(--h)}}
  @keyframes show{to{opacity:1}}
  @media (prefers-reduced-motion:reduce){.bar,.num{animation-duration:.01s}}
</style>
<body>
  <h1>Leaks per month in your building</h1>
  <main class="chart">
    <div class="col"><div class="plot"><div class="stack"><div class="num" style="--d:.4s">41</div><div class="bar" style="--v:41;--d:.4s"></div></div></div><div class="mo">Jan</div></div>
    <div class="col"><div class="plot"><div class="stack"><div class="num" style="--d:1.6s">36</div><div class="bar" style="--v:36;--d:1.6s"></div></div></div><div class="mo">Feb</div></div>
    <div class="col"><div class="plot"><div class="stack"><div class="num" style="--d:2.8s">22</div><div class="bar" style="--v:22;--d:2.8s"></div></div></div><div class="mo">Mar</div></div>
    <div class="col"><div class="plot"><div class="stack"><div class="num" style="--d:4s">9</div><div class="bar g" style="--v:9;--d:4s"></div></div></div><div class="mo">Apr</div></div>
  </main>
</body>
</html>
</script>

<script type="text/html" id="s3">
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>You call, we drive</title>
<style>
*{box-sizing:border-box;margin:0}
html,body{height:100%;overflow:hidden}
body{background:#0B5CFF;color:#fff;font-family:-apple-system,"SF Pro Rounded","Segoe UI",system-ui,sans-serif;display:grid;place-items:center}
.row{--d:min(19vw,34vh);--t:3.2s;position:relative;width:100vw;display:grid;grid-template-columns:repeat(4,1fr)}
.line{position:absolute;left:0;top:calc(var(--d)/2 - 9px);height:18px;width:0;background:#FFD60A;border-radius:0 9px 9px 0;box-shadow:0 0 28px rgba(255,214,10,.7);transition:width var(--t) linear}
.step{position:relative;display:flex;flex-direction:column;align-items:center;gap:clamp(16px,4vh,44px)}
.circle{width:var(--d);height:var(--d);border-radius:50%;background:#062C9E;border:8px solid rgba(255,255,255,.22);display:grid;place-items:center;transition:transform .5s cubic-bezier(.34,1.56,.64,1),border-color .3s,box-shadow .4s}
.circle svg{width:48%;height:48%;stroke:#fff;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;opacity:.55;transition:opacity .3s}
.step h2{font-size:clamp(28px,5.2vw,96px);font-weight:800;letter-spacing:-.02em;white-space:nowrap;opacity:.55;transition:opacity .3s}
.step.on .circle{transform:scale(1.08);border-color:#FFD60A;box-shadow:0 0 0 10px rgba(255,214,10,.25),0 0 60px rgba(255,214,10,.65)}
.step.on svg,.step.on h2{opacity:1}
@media (prefers-reduced-motion:reduce){.line{width:100%;transition:none}.circle,.step h2,.circle svg{transition:none}.step .circle{border-color:#FFD60A}.step svg,.step h2{opacity:1}}
</style></head><body>
<main class="row">
<div class="line" id="line"></div>
<div class="step"><div class="circle"><svg viewBox="0 0 24 24"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A15 15 0 0 1 3 6a2 2 0 0 1 2-2z"/></svg></div><h2>You call</h2></div>
<div class="step"><div class="circle"><svg viewBox="0 0 24 24"><path d="M3 16v-4l2-5h14l2 5v4M3 16h18M3 16v2h3v-2M21 16v2h-3v-2"/><circle cx="7.5" cy="13" r=".6"/><circle cx="16.5" cy="13" r=".6"/></svg></div><h2>We drive</h2></div>
<div class="step"><div class="circle"><svg viewBox="0 0 24 24"><path d="M14.7 6.3a4 4 0 0 0-5.4 5.1L3 17.7 6.3 21l6.3-6.3a4 4 0 0 0 5.1-5.4l-2.7 2.7-2.4-.6-.6-2.4z"/></svg></div><h2>We fix</h2></div>
<div class="step"><div class="circle"><svg viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5z"/></svg></div><h2>You sleep</h2></div>
</main>
<script>
const line=document.getElementById('line'),steps=[...document.querySelectorAll('.step')];
if(!matchMedia('(prefers-reduced-motion:reduce)').matches){
const T=3200;
function run(){
 steps.forEach(s=>s.classList.remove('on'));
 line.style.transition='none';line.style.width='0';line.offsetWidth;
 line.style.transition='';line.style.width='100%';
 [.125,.375,.625,.875].forEach((p,i)=>setTimeout(()=>steps[i].classList.add('on'),p*T));
 setTimeout(run,T+3000);
}
setTimeout(run,300);
}
<\/script></body></html>
</script>

<script type="text/html" id="s4">
<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Before / With us</title>
<style>
*{margin:0;box-sizing:border-box}
html,body{height:100%;overflow:hidden;color:#fff;
  font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","Helvetica Neue",Arial,sans-serif}
.slide{display:flex;width:100vw;height:100vh}
.half{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;
  gap:2.2vh;text-align:center;transition:background-color .7s ease}
.left{background:#5a0d14}
.right{background:#0a4dd8}
.right.done{background:#0f9d4a}
.label{font-size:min(3.4vw,6vh);font-weight:800;letter-spacing:.02em;opacity:.8}
.big{font-size:min(11vw,19vh);font-weight:900;line-height:1;letter-spacing:-.03em;white-space:nowrap}
.clock{width:min(32vw,44vh);height:min(32vw,44vh)}
.hand{transform-box:view-box;transform-origin:100px 100px}
@keyframes spin{to{transform:rotate(360deg)}}
#lm{animation:spin .5s linear infinite}
#lh{animation:spin 3s linear infinite}
</style></head><body>
<div class="slide">

<section class="half left">
  <div class="label">Before</div>
  <div class="big">3 days</div>
  <svg class="clock" viewBox="0 0 200 200" aria-hidden="true">
    <circle cx="100" cy="100" r="96" fill="rgba(255,255,255,.08)" stroke="#fff" stroke-width="6"/>
    <g stroke="#fff" stroke-linecap="round">
      <line x1="100" y1="14" x2="100" y2="30" stroke-width="5"/>
      <line x1="100" y1="14" x2="100" y2="30" stroke-width="5" transform="rotate(90 100 100)"/>
      <line x1="100" y1="14" x2="100" y2="30" stroke-width="5" transform="rotate(180 100 100)"/>
      <line x1="100" y1="14" x2="100" y2="30" stroke-width="5" transform="rotate(270 100 100)"/>
    </g>
    <g class="hand" id="lh"><line x1="100" y1="100" x2="100" y2="54" stroke="#fff" stroke-width="9" stroke-linecap="round"/></g>
    <g class="hand" id="lm"><line x1="100" y1="100" x2="100" y2="28" stroke="#fff" stroke-width="6" stroke-linecap="round"/></g>
    <circle cx="100" cy="100" r="8" fill="#fff"/>
  </svg>
</section>

<section class="half right" id="right">
  <div class="label">With us</div>
  <div class="big">3 hours</div>
  <svg class="clock" viewBox="0 0 200 200" aria-hidden="true">
    <circle cx="100" cy="100" r="96" fill="rgba(255,255,255,.08)" stroke="#fff" stroke-width="6"/>
    <g stroke="#fff" stroke-linecap="round">
      <line x1="100" y1="14" x2="100" y2="30" stroke-width="5"/>
      <line x1="100" y1="14" x2="100" y2="30" stroke-width="5" transform="rotate(90 100 100)"/>
      <line x1="100" y1="14" x2="100" y2="30" stroke-width="5" transform="rotate(180 100 100)"/>
      <line x1="100" y1="14" x2="100" y2="30" stroke-width="5" transform="rotate(270 100 100)"/>
    </g>
    <g class="hand" id="rh"><line x1="100" y1="100" x2="100" y2="54" stroke="#fff" stroke-width="9" stroke-linecap="round"/></g>
    <g class="hand" id="rm"><line x1="100" y1="100" x2="100" y2="28" stroke="#fff" stroke-width="6" stroke-linecap="round"/></g>
    <circle cx="100" cy="100" r="8" fill="#fff"/>
  </svg>
</section>

</div>
<script>
(function(){
  var right=document.getElementById('right');
  var m=document.getElementById('rm'), h=document.getElementById('rh');
  if(matchMedia('(prefers-reduced-motion: reduce)').matches){
    m.style.transform='rotate(0deg)'; h.style.transform='rotate(90deg)';
    right.classList.add('done'); return;
  }
  var ease='cubic-bezier(.15,.75,.25,1)';
  m.animate([{transform:'rotate(0deg)'},{transform:'rotate(2160deg)'}],
            {duration:2000,easing:ease,fill:'forwards'});
  h.animate([{transform:'rotate(-630deg)'},{transform:'rotate(90deg)'}],
            {duration:2000,easing:ease,fill:'forwards'});
  setTimeout(function(){right.classList.add('done');},2000);
})();
<\/script>
</body></html>
</script>

<script type="text/html" id="s5">
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Which tap is dripping right now?</title>
<style>
  html,body{margin:0;height:100%;background:#FFD60A;color:#000;overflow:hidden}
  body{font-family:"Arial Black","Helvetica Neue",Arial,sans-serif;font-weight:900;text-transform:uppercase}
  #stage{position:fixed;inset:0;display:grid;place-items:center;padding:2vmin;box-sizing:border-box}
  #word{white-space:nowrap;line-height:.85;text-align:center;letter-spacing:-.02em}
  #static{display:none;position:fixed;inset:0;flex-direction:column;justify-content:center;align-items:center;gap:4vh;padding:4vw;text-align:center;font-size:9vw;line-height:1}
  #static b{font-size:12vw}
  .tap{position:fixed;top:0;right:0;width:clamp(56px,14vmin,120px);height:clamp(56px,14vmin,120px);pointer-events:none}
  .drop{transform-origin:50% 0;animation:drip 2.4s cubic-bezier(.5,0,1,.6) infinite}
  @keyframes drip{
    0%{transform:translateY(0) scale(.2);opacity:1}
    25%{transform:translateY(0) scale(1);opacity:1}
    85%{transform:translateY(60vh) scale(1);opacity:1}
    100%{transform:translateY(60vh) scale(1);opacity:0}
  }
  @media (prefers-reduced-motion:reduce){
    #stage{display:none}#static{display:flex}.drop{animation:none}
  }
</style>
</head>
<body>
<div id="stage"><div id="word" aria-live="polite"></div></div>
<div id="static"><span>Which tap is dripping right now?</span><b>503-555-0142</b></div>
<svg class="tap" viewBox="0 0 100 100" aria-hidden="true">
  <rect x="0" y="0" width="100" height="22" fill="#000"/>
  <rect x="58" y="0" width="42" height="40" fill="#000"/>
  <path class="drop" d="M79 46 C79 46 70 58 70 64 a9 9 0 0 0 18 0 C88 58 79 46 79 46Z" fill="#000"/>
</svg>
<script>
(function(){
  var seq=["Which","tap","is","dripping","right","now?","503-555-0142"];
  var el=document.getElementById('word'),i=0,hold=[750,650,500,900,750,900];
  function fit(){
    el.style.fontSize='100px';
    var s=document.getElementById('stage'),cs=getComputedStyle(s);
    var w=s.clientWidth-parseFloat(cs.paddingLeft)*2,h=s.clientHeight-parseFloat(cs.paddingTop)*2;
    var r=el.getBoundingClientRect();
    el.style.fontSize=Math.floor(100*Math.min(w/r.width,h/r.height))+'px';
  }
  function show(){
    el.textContent=seq[i];fit();
    if(i<seq.length-1){var d=hold[i];i++;setTimeout(show,d);}
  }
  addEventListener('resize',fit);
  (document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve()).then(show);
})();
<\/script>
</body>
</html>
</script>

<script>
(function () {
  var N = 6, cur = 0, frames = [];
  for (var k = 0; k < N; k++) frames.push(document.getElementById('f' + k));

  function src(k) {
    return document.getElementById('s' + k).textContent.replace(/<\\\/script/g, '</script').trim();
  }

  // Opening a slide rebuilds its iframe, so every animation and timer starts at zero.
  function open(k) {
    cur = k;
    for (var j = 0; j < N; j++) {
      frames[j].classList.toggle('on', j === k);
      if (j !== k) frames[j].srcdoc = '';
    }
    frames[k].srcdoc = src(k);
  }

  addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight' && cur < N - 1) { e.preventDefault(); open(cur + 1); }
    else if (e.key === 'ArrowLeft' && cur > 0) { e.preventDefault(); open(cur - 1); }
  });

  open(0);
})();
</script>
</body>
</html>
```

The slide code is unchanged from yours. Each slide sits in a `<script type="text/html">` block, with `</script>` written as `<\/script>` so the browser doesn't cut the block short. The loader turns it back before use.