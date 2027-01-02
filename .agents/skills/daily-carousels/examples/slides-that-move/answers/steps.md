PROMPT: Make one full-screen slide as a web page. Four big circles in a row, each with a white icon in the middle and big text under it: You call, We drive, We fix, You sleep. A thick yellow line runs from left to right and lights them up, one by one. Bright blue background.

ANSWER:
I couldn't save or run the slide. Playwright and the file-write route were both blocked for lack of permission, so **I haven't opened it once**, and the design-skill step was skipped because there's no Skill tool here.

Save this as `index.html` and open it:

```html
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
</script></body></html>
```

The slide is one self-contained file with a bright blue background. It has four big circles with white icons and big text under them: You call, We drive, We fix, You sleep. A thick yellow line runs left to right and lights each circle as it passes. It loops every few seconds.

If you grant Playwright, or tell me which folder to write to, I'll save it and open it once to check.