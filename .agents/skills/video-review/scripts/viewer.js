const elements = Object.fromEntries([...document.querySelectorAll("[id]")].map(node => [node.id, node]));
const controls = [elements.play, elements.previous, elements.next, elements.seek, elements["note-text"], elements.add];
const audio = new Audio();
audio.preload = "auto";
let video;
let lastFrame;
let seconds = 0;
let pendingTime;
let painting = false;
let playing = false;
let playRun = 0;
let rendering = false;
let sending = false;
let region = null;
let dragStart = null;
let notes = [];

function show(message, error = false) {
  elements.status.textContent = message;
  elements.status.toggleAttribute("data-error", error);
}

async function request(route, data) {
  const options = data === undefined ? {} : {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data),
  };
  const response = await fetch(route, options);
  const body = await response.json();
  if (!response.ok) throw new Error(body.message || response.statusText);
  return body;
}

function formatTime(t) {
  const milliseconds = Math.round(t * 1000);
  const rest = milliseconds % 60000;
  return `${Math.floor(milliseconds / 60000)}:${String(Math.floor(rest / 1000)).padStart(2, "0")}.${String(rest % 1000).padStart(3, "0")}`;
}

function sceneAt(t) {
  return video.scenes?.find(beat => beat.start <= t && t < beat.end)
    || {id: "timeline", label: "Timeline"};
}

function updateButtons() {
  elements.send.disabled = !notes.length || rendering || sending;
  elements.approve.disabled = !video || !!notes.length || rendering || sending || sending;
}

function drawRegion(box) {
  elements.region.style.display = box ? "block" : "none";
  if (box) {
    const [x, y, width, height] = box;
    Object.assign(elements.region.style, {
      left: `${100 * x}%`, top: `${100 * y}%`,
      width: `${100 * width}%`, height: `${100 * height}%`,
    });
  }
}

function clearRegion() {
  region = null;
  drawRegion(null);
}

function fit() {
  if (!video) return;
  const scale = Math.min(elements.stage.clientWidth / video.width, elements.stage.clientHeight / video.height);
  elements.picture.style.width = `${video.width * scale}px`;
  elements.picture.style.height = `${video.height * scale}px`;
  elements.composition.style.transform = `scale(${scale})`;
}

async function paint() {
  if (painting) return;
  painting = true;
  try {
    while (pendingTime !== undefined) {
      const time = pendingTime;
      pendingTime = undefined;
      await video.seek(time);
    }
  } catch (error) {
    stop();
    show(error.message, true);
  } finally {
    painting = false;
  }
}

function seek(t) {
  seconds = Math.max(0, Math.min(lastFrame, Math.round(t * video.fps) / video.fps));
  elements.seek.value = seconds;
  elements.time.textContent = `${formatTime(seconds)} / ${formatTime(video.duration)}`;
  elements.stamp.textContent = formatTime(seconds);
  const scene = sceneAt(seconds);
  elements.scene.textContent = scene.label || scene.id;
  pendingTime = seconds;
  void paint();
}

function stop() {
  playing = false;
  playRun++;
  audio.pause();
  elements.play.textContent = "Play";
  elements["select-region"].classList.add("selectable");
}

async function play() {
  if (playing) return stop();
  clearRegion();
  playing = true;
  const run = ++playRun;
  elements["select-region"].classList.remove("selectable");
  elements.play.textContent = "Pause";
  if (seconds >= lastFrame) seek(0);
  if (audio.src) {
    try {
      audio.currentTime = seconds;
      await audio.play();
    } catch (error) {
      if (playing && run === playRun) show(`Soundtrack preview failed: ${error.message}`, true);
    }
  }
  const start = performance.now() - seconds * 1000;
  function frame(now) {
    if (!playing || run !== playRun) return;
    const t = (now - start) / 1000;
    seek(t);
    if (t >= video.duration) stop();
    else requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

function move(t) {
  stop();
  clearRegion();
  seek(t);
}

function relativePoint(event) {
  const box = elements["select-region"].getBoundingClientRect();
  const clamp = number => Math.min(1, Math.max(0, number));
  return [clamp((event.clientX - box.left) / box.width), clamp((event.clientY - box.top) / box.height)];
}

const marker = elements["select-region"];
marker.addEventListener("pointerdown", event => {
  if (!video || playing || event.button !== 0) return;
  marker.setPointerCapture(event.pointerId);
  dragStart = relativePoint(event);
  clearRegion();
});
marker.addEventListener("pointermove", event => {
  if (!dragStart) return;
  const [x, y] = relativePoint(event);
  const [x0, y0] = dragStart;
  region = [Math.min(x, x0), Math.min(y, y0), Math.abs(x - x0), Math.abs(y - y0)];
  drawRegion(region);
});
marker.addEventListener("pointerup", () => {
  dragStart = null;
  if (region && (region[2] < .005 || region[3] < .005)) clearRegion();
});
marker.addEventListener("pointercancel", () => {
  dragStart = null;
  clearRegion();
});

function listNotes() {
  elements.notes.replaceChildren();
  for (const note of notes) {
    const item = document.createElement("li");
    const row = document.createElement("div");
    row.className = "note-top";
    const jump = document.createElement("button");
    jump.className = "small";
    jump.textContent = `${formatTime(note.seconds)} · ${note.scene}`;
    jump.onclick = () => {
      move(note.seconds);
      region = note.region;
      drawRegion(region);
    };
    const remove = document.createElement("button");
    remove.className = "small";
    remove.textContent = "Remove";
    remove.onclick = () => {
      notes = notes.filter(other => other !== note);
      listNotes();
    };
    const text = document.createElement("p");
    text.className = "note-text";
    text.textContent = note.text;
    row.append(jump, remove);
    item.append(row, text);
    elements.notes.append(item);
  }
  updateButtons();
}

elements.note.addEventListener("submit", event => {
  event.preventDefault();
  const text = elements["note-text"].value.trim();
  if (!text || !video) return;
  if (notes.length >= 200) {
    show("Send this round before adding more notes.", true);
    return;
  }
  stop();
  const whole = elements.whole.checked;
  const scene = sceneAt(seconds);
  notes.push({
    seconds,
    scene: whole ? "Whole video" : scene.label || scene.id,
    sceneId: whole ? null : scene.id,
    region: whole ? null : region,
    text,
  });
  elements.note.reset();
  clearRegion();
  listNotes();
});

elements.send.addEventListener("click", async () => {
  const batch = notes.slice();
  sending = true;
  updateButtons();
  try {
    const result = await request("/api/notes", batch);
    notes = notes.filter(note => !batch.includes(note));
    show(`Sent ${result.count} ${result.count === 1 ? "note" : "notes"} · ${result.path}`);
  } catch (error) {
    show(error.message, true);
  } finally {
    sending = false;
    listNotes();
  }
});

async function watchRender(state) {
  rendering = state.state === "rendering";
  updateButtons();
  if (rendering) {
    show("Rendering the approved cut…");
    await new Promise(resolve => setTimeout(resolve, 900));
    await watchRender(await request("/api/render"));
  } else if (state.state === "done") {
    show(`Saved ${state.path}`);
  } else if (state.state === "error") {
    show(state.message, true);
  }
}

elements.approve.addEventListener("click", async () => {
  stop();
  rendering = true;
  updateButtons();
  try {
    await watchRender(await request("/api/render", {approved: true}));
  } catch (error) {
    rendering = false;
    updateButtons();
    show(error.message, true);
  }
});

elements.play.onclick = play;
elements.previous.onclick = () => move(seconds - 1 / video.fps);
elements.next.onclick = () => move(seconds + 1 / video.fps);
elements.seek.oninput = event => move(Number(event.currentTarget.value));
elements.mute.onclick = () => {
  audio.muted = !audio.muted;
  elements.mute.textContent = audio.muted ? "Unmute" : "Mute";
};
elements["note-text"].onfocus = stop;
document.addEventListener("keydown", event => {
  if (!video || event.altKey || event.metaKey || event.ctrlKey || /^(INPUT|TEXTAREA|BUTTON)$/.test(event.target.tagName)) return;
  if (event.code === "Space") { event.preventDefault(); void play(); }
  if (event.key === "ArrowLeft") { event.preventDefault(); move(seconds - 1 / video.fps); }
  if (event.key === "ArrowRight") { event.preventDefault(); move(seconds + 1 / video.fps); }
});
new ResizeObserver(fit).observe(elements.stage);

try {
  const {entry} = await request("/api/project");
  const loaded = new Promise(resolve => elements.composition.addEventListener("load", resolve, {once: true}));
  elements.composition.src = entry;
  await loaded;
  const frame = elements.composition.contentWindow;
  const api = frame.__video;
  if (typeof api?.seek !== "function" || !["duration", "width", "height", "fps"].every(key => Number.isFinite(api[key]) && api[key] > 0)) {
    throw new Error("The composition needs a window.__video with duration, width, height, fps and seek(seconds).");
  }
  await api.ready;
  await frame.document.fonts.ready;
  video = api;
  lastFrame = (Math.ceil(video.duration * video.fps - 1e-9) - 1) / video.fps;
  elements.seek.max = lastFrame;
  elements.composition.style.width = `${video.width}px`;
  elements.composition.style.height = `${video.height}px`;
  if (video.audio) {
    audio.src = new URL(video.audio, frame.document.baseURI).href;
    elements.mute.hidden = false;
  }
  fit();
  stop();
  seek(0);
  controls.forEach(node => { node.disabled = false; });
  updateButtons();
  show("");
  await watchRender(await request("/api/render"));
} catch (error) {
  show(error.message, true);
}
