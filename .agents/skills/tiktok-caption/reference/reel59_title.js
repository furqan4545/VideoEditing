// OPTIONAL companion, only when Ali asks for it: the TikTok "Classic" title box reel 59 paired with its captions.
// Copied verbatim from downloads/reel59/comp/comp.html (drawTitle). Black TikTok Sans 600 at 76 px on one merged white
// box at the top of the 1080 x 1920 frame (a wide line over a narrow line, concave fillets where they meet), measured
// on the reference frame. The box corners and text x / y are hand-set for reel 59's two lines ("Avoid AI detection" /
// "method"): for new words, re-measure the line widths and move X0 / X1 / x0 / x1 and the fillText x values.
//
// What the page needs (as in reel 59):
//   @font-face { font-family: "TTS"; src: url(fonts/TikTokSansVF.ttf); font-weight: 300 900; font-stretch: 75% 150%; }
//     (the font file: downloads/reel59/comp/fonts/TikTokSansVF.ttf, SIL OFL 1.1, Copyright 2024 TikTok Inc.)
//   #title { position: absolute; z-index: 8; left: 0; top: 0; width: 1080px; height: 520px; pointer-events: none; }
//   <canvas id="title" width="2160" height="1040"></canvas>          (drawn at 2x)
//   const $ = s => document.querySelector(s);
//   call drawTitle() once after document.fonts.load('600 76px TTS').

function drawTitle() {
  const c = $('#title').getContext('2d'); c.setTransform(2, 0, 0, 2, 0, 0); c.clearRect(0, 0, 1080, 520);
  const r = 14, f = 12, X0 = 192, X1 = 896, Y0 = 274, YM = 389, x0 = 374, x1 = 714, Y1 = 477;
  c.beginPath();
  c.moveTo(X0 + r, Y0); c.lineTo(X1 - r, Y0); c.quadraticCurveTo(X1, Y0, X1, Y0 + r);
  c.lineTo(X1, YM - r); c.quadraticCurveTo(X1, YM, X1 - r, YM);
  c.lineTo(x1 + f, YM); c.quadraticCurveTo(x1, YM, x1, YM + f);                     // concave fillet
  c.lineTo(x1, Y1 - r); c.quadraticCurveTo(x1, Y1, x1 - r, Y1);
  c.lineTo(x0 + r, Y1); c.quadraticCurveTo(x0, Y1, x0, Y1 - r);
  c.lineTo(x0, YM + f); c.quadraticCurveTo(x0, YM, x0 - f, YM);                     // concave fillet
  c.lineTo(X0 + r, YM); c.quadraticCurveTo(X0, YM, X0, YM - r);
  c.lineTo(X0, Y0 + r); c.quadraticCurveTo(X0, Y0, X0 + r, Y0); c.closePath();
  c.fillStyle = '#fff'; c.fill();
  c.fillStyle = '#000'; c.font = '600 76px TTS'; c.textAlign = 'center'; c.textBaseline = 'alphabetic';
  c.fillText('Avoid AI detection', 538.3, 353); c.fillText('method', 539.6, 444);
}
