PROMPT: Make one full-screen slide as a web page. Yellow background, black text. Write Which tap is dripping right now? one word at a time, each word so big that it fills the screen. Then show 503-555-0142, very big. A tap in the corner keeps dripping.

ANSWER:
I couldn't save the file or open it in a browser. The tool I needed to write it to disk was denied, so nothing has been created or run. Here is the page. Save it as `index.html` and open it:

```html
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
</script>
</body>
</html>
```

- **Words:** Each one hard-cuts in and is sized to fill the screen.
- **Number:** 503-555-0142 is the last frame and stays up.
- **Tap:** A small black tap sits in the top-right corner, and a drop keeps forming and falling.
- **Reduced motion:** With reduced motion on, it shows the question and the number as static text instead.

I couldn't load the skills in your `CLAUDE.md`, since this session has no tool for them. If you grant file-write access I'll save it and run it once.