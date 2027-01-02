PROMPT: Make one full-screen slide as a web page. Split it in two halves. Left, dark red: Before: 3 days. Right, blue: With us: 3 hours. Very big text. Huge round clocks with fast hands. The right clock stops after two seconds and its half turns green.

ANSWER:
I couldn't create the slide file. I have no file-writing tool in this session, and the browser tools were denied permission. So nothing is on disk, and I haven't opened or run it. The full page is below, and it should work once you save it as `index.html`.

```html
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
  var ease='cubic-bezier(.15,.75,.25,1)';           // fast start, settles to a stop
  m.animate([{transform:'rotate(0deg)'},{transform:'rotate(2160deg)'}],
            {duration:2000,easing:ease,fill:'forwards'});   // minute hand ends at 12
  h.animate([{transform:'rotate(-630deg)'},{transform:'rotate(90deg)'}],
            {duration:2000,easing:ease,fill:'forwards'});   // hour hand ends at 3
  setTimeout(function(){right.classList.add('done');},2000); // right half turns green
})();
</script>
</body></html>
```

- **Layout:** The slide is a 50/50 split, dark red on the left and blue on the right. Each half has a label, a huge number (`3 days` or `3 hours`), and a big clock.
- **Left clock:** Its hands spin forever. The minute hand does a turn in 0.5 seconds.
- **Right clock:** Its hands spin fast, then slow down and stop at exactly 3:00 after 2 seconds. The half then fades from blue to green.
- **Reduced motion:** If the viewer has reduced motion turned on, the right half skips the spinning and shows the final 3:00 green state straight away.
- **Design skills:** I couldn't load the design skills from your `CLAUDE.md` because there was no Skill tool here. The type, colors and motion are my own choices, not checked against them.