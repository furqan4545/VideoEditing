// config.js : everything that changes from film to film. story.js and zoom.js stay as they are.
// A = the moment the camera leaves him (the end of his hook). Write plain seconds once the voice is there; here everything counts from A.
window.HOOK = { join: 'clips/me/join_284', from: 0.66, speed: 1.1 };      // his clip: starts at `from`, runs 1.1x, ends on the join frame (human-to-3d finds it)
window.FILM = A => ({
  object: 'macbook16',                    // the thing he points at; its screen is the door into the workflow
  first: { units: 1600, top: 100, shows: A + 0.35 },      // step 1 is what the laptop shows: how many of its units are one screen wide, the bar above it, when it slides in
  light: { run: 1.0, pulse: 2.5 },        // the line of light round the real laptop while he talks; null = none
  flight: 1.25,                           // from him to the laptop
  handover: A + 1.82,                     // the screen fills the whole picture: from here on it is the flat, endless zoom
  steps: ['s1.js'],                       // film/steps/*.js, in the order of the story
  // the way home: one zoom-out back through the pages, out of the laptop, and only then him
  home: { start: A + 9.0, laptop: A + 9.7, land: A + 10.6, end: A + 11.0, pages: [A + 8.9, A + 6.9, A + 4.6, A + 2.5] },      // pages = moments of the film seen again on the way out; the last one lies in step 1
  quiet: [276, 315],                      // frames of his clip with the mouth closed, for the last half second
  captions: t => t < A + .9 ? 1395 : t < A + 9 ? 1330 : 1545,      // y of the captions: hook, zoom, and under his mouth at the end
  glow: t => 0,                           // 0..1 = the orange edge of a page Claude works in
  fonts: [['Google Sans', 'fonts/GoogleSans.ttf'], ['Google Sans Text', 'fonts/GoogleSansText.ttf']],      // only for parts of Google pages that are set again larger
});
