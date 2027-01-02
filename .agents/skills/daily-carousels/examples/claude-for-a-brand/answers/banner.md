PROMPT: Design a sale banner for my clothing shop as one HTML page. It says: 20% off linen dresses, this weekend. Show it in 3 shapes: square, story and wide. Use cream, green and black.

ANSWER:
I couldn't save the banner as a file. The permission to write it to your folder and preview it in the browser was denied, and I have no other way to write local files. That means the layout below is **not rendered or checked**, so spacing may need a small tweak.

Save this as `sale-banner.html` and open it in any browser:

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Linen dresses sale banner</title>
<style>
:root{
  --cream:#F3ECDB; --green:#23503A; --ink:#15130F;
  --serif:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;
  --sans:-apple-system,"SF Pro Text",system-ui,"Helvetica Neue",sans-serif;
}
*{box-sizing:border-box;margin:0}
body{background:var(--ink);color:var(--cream);font-family:var(--sans);padding:clamp(20px,4vw,56px);-webkit-font-smoothing:antialiased}
.page{max-width:1560px;margin:0 auto}
.page>h1{font:500 13px/1 var(--sans);letter-spacing:.16em;text-transform:uppercase;opacity:.7;margin-bottom:28px}
.row{display:flex;flex-wrap:wrap;gap:clamp(20px,3vw,40px);align-items:flex-end}
figure{display:flex;flex-direction:column;gap:12px;flex:0 1 auto;min-width:0}
figcaption{font:500 13px/1.3 var(--sans);letter-spacing:.04em;opacity:.7}
figcaption b{font-weight:600}

/* banner base: everything inside is sized in cqmin so each shape scales as one piece */
.banner{
  container-type:size;position:relative;overflow:hidden;
  aspect-ratio:var(--r);width:min(100%,calc(var(--r) * 440px));
  background:var(--cream);color:var(--ink);
  background-image:
    repeating-linear-gradient(0deg,rgba(35,80,58,.055) 0 .25cqmin,transparent .25cqmin .9cqmin),
    repeating-linear-gradient(90deg,rgba(35,80,58,.045) 0 .25cqmin,transparent .25cqmin .9cqmin);
}
.banner>*{position:absolute}
.label{display:flex;align-items:center;gap:2cqmin;font:600 2.7cqmin/1 var(--sans);letter-spacing:.2em;text-transform:uppercase}
.label::before{content:"";width:6cqmin;height:.45cqmin;background:var(--green)}
.arch{background:var(--green);border-radius:50cqmin 50cqmin 0 0;display:grid;place-items:center;overflow:hidden}
.arch::after{content:"";position:absolute;inset:0;
  background:
    repeating-linear-gradient(0deg,rgba(243,236,219,.06) 0 .25cqmin,transparent .25cqmin .9cqmin),
    repeating-linear-gradient(90deg,rgba(243,236,219,.05) 0 .25cqmin,transparent .25cqmin .9cqmin)}
.arch svg{position:relative;z-index:1;width:64%;height:auto;margin-top:8%;fill:none;stroke:var(--cream);stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
.deal{display:flex;align-items:baseline;gap:2.2cqmin;line-height:.84;white-space:nowrap}
.num{font:400 var(--n)/.84 var(--serif);letter-spacing:-.045em;color:var(--green)}
.off{font:italic 400 var(--o)/1 var(--serif)}
.name{font:400 var(--m)/1.05 var(--serif);letter-spacing:-.01em;margin-top:2.6cqmin}

/* square */
.sq{--r:1;--n:33cqmin;--o:11cqmin;--m:10cqmin}
.sq .label{left:7cqmin;top:7cqmin}
.sq .arch{right:7cqmin;top:7cqmin;width:31cqmin;height:50cqmin}
.sq .copy{left:7cqmin;bottom:8cqmin}

/* story: text kept out of the top 13% and bottom 20% UI zones */
.st{--r:.5625;--n:38cqmin;--o:12cqmin;--m:11.5cqmin}
.st .label{left:8cqmin;top:25cqmin}
.st .arch{left:14cqmin;right:14cqmin;top:33cqmin;height:56cqmin}
.st .copy{left:8cqmin;top:95cqmin}

/* wide */
.wd{--r:1.7778;--n:46cqmin;--o:13cqmin;--m:12cqmin}
.wd .label{left:9cqmin;top:11cqmin}
.wd .arch{right:9cqmin;bottom:0;width:48cqmin;height:84cqmin}
.wd .copy{left:9cqmin;top:50%;transform:translateY(-46%)}
</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="dress" viewBox="0 0 200 300">
    <path d="M100 46V36a9 9 0 1 0-9-9"/>
    <path d="M100 46 40 76h120z"/>
    <path d="M82 76l4 26M118 76l-4 26"/>
    <path d="M86 102q14 18 28 0"/>
    <path d="M86 102l-9 50M114 102l9 50"/>
    <path d="M77 152h46"/>
    <path d="M77 152C69 202 40 252 28 286q72 14 144 0C160 252 131 202 123 152"/>
    <path d="M93 152 84 289M107 152l9 137M100 152v140" opacity=".55"/>
  </symbol>
</svg>

<main class="page">
  <h1>Linen dresses · weekend sale</h1>
  <div class="row">

    <figure>
      <div class="banner sq">
        <p class="label">This weekend</p>
        <div class="arch"><svg viewBox="0 0 200 300" aria-hidden="true"><use href="#dress"/></svg></div>
        <div class="copy">
          <h2 class="deal"><span class="num">20%</span><span class="off">off</span></h2>
          <p class="name">Linen dresses</p>
        </div>
      </div>
      <figcaption><b>Square</b> · 1080 × 1080</figcaption>
    </figure>

    <figure>
      <div class="banner st">
        <p class="label">This weekend</p>
        <div class="arch"><svg viewBox="0 0 200 300" aria-hidden="true"><use href="#dress"/></svg></div>
        <div class="copy">
          <h2 class="deal"><span class="num">20%</span><span class="off">off</span></h2>
          <p class="name">Linen dresses</p>
        </div>
      </div>
      <figcaption><b>Story</b> · 1080 × 1920</figcaption>
    </figure>

    <figure>
      <div class="banner wd">
        <p class="label">This weekend</p>
        <div class="arch"><svg viewBox="0 0 200 300" aria-hidden="true"><use href="#dress"/></svg></div>
        <div class="copy">
          <h2 class="deal"><span class="num">20%</span><span class="off">off</span></h2>
          <p class="name">Linen dresses</p>
        </div>
      </div>
      <figcaption><b>Wide</b> · 1920 × 1080</figcaption>
    </figure>

  </div>
</main>
</body>
</html>
```

**What you get**
- **Colours:** cream background, green "20%" and arch, black for everything else, on a black page so the cream banners stand out.
- **Shapes:** square (1:1), story (9:16) and wide (16:9) side by side. Each one scales as a single unit, so the pixel sizes in the captions are the export sizes.
- **Story:** the text sits clear of the top and bottom areas that Instagram and TikTok cover with their interface.
- **Look:** a faint woven texture and a line-drawn dress on a hanger inside a green arch. I left out a shop name and dates, since you didn't give me any.

**Things to check when you open it**
- The "20%" in the square is sized to stop just short of the arch, so look at that gap first.
- The font is a system serif (Iowan Old Style, then Palatino, then Georgia). Tell me your brand font and I'll swap it in.

If you'd like me to try saving the file and screenshotting it again, grant the browser permission and I'll tighten the layout from what I see.