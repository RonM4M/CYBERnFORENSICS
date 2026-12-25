const $ = id => document.getElementById(id);
const video = document.createElement("video");
let stream, data, index = 0, live = false, answers = {}, timers = [], endAt, submitAt;

function form(fields) {
  const f = new FormData();
  for (const [k, v] of Object.entries(fields)) f.append(k, v);
  return f;
}
async function post(url, fields) {
  const r = await fetch(url, { method: "POST", body: form(fields) });
  const body = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(body.detail || "Request failed. Log in again if needed.");
  return body;
}

$("share").disabled = false;
$("share").onclick = async () => {
  try {
    stream = await navigator.mediaDevices.getDisplayMedia({ video: { displaySurface: "monitor" } });
    const track = stream.getVideoTracks()[0];
    if (track.getSettings().displaySurface !== "monitor") {
      track.stop();
      throw new Error("Choose your entire screen, not a tab or window (use Chrome or Edge).");
    }
    track.onended = () => { violate("Stopped screen sharing"); $("start").disabled = true; };
    video.srcObject = stream;
    video.muted = true;
    await video.play();
    $("start").disabled = false;
    $("note").textContent = "Screen shared. Now start the exam.";
  } catch (e) { $("note").textContent = e.message; }
};

$("start").onclick = async () => {
  $("start").disabled = true;
  try {
    await document.documentElement.requestFullscreen();
    data = await post("/api/start", { subject: $("intro").dataset.subject });
  } catch (e) {
    $("note").textContent = e.message;
    if (document.fullscreenElement) document.exitFullscreen();
    return;
  }
  live = true;
  endAt = Date.now() + data.remaining * 1000;
  submitAt = Date.now() + data.submit_after * 1000;
  $("intro").hidden = true;
  $("paper").hidden = false;
  if (!document.fullscreenElement || document.hidden) return violate("Left the exam while it was starting");
  show(0);
  capture();
  timers = [
    setInterval(capture, 60000),
    setInterval(() => post("/api/heartbeat", { token: data.token }).catch(e => close(e.message)), 10000),
    setInterval(tick, 500)
  ];
};

function show(i) {
  index = i;
  const q = data.questions[i];
  $("question").textContent = `${i + 1}. ${q.text}`;
  $("options").replaceChildren(...["a", "b", "c", "d"].map(k => {
    const label = document.createElement("label"), input = document.createElement("input");
    label.style.display = "block";
    input.type = "radio";
    input.name = "choice";
    input.checked = answers[q.id] === k;
    input.onchange = async () => {
      answers[q.id] = k;
      nav();
      try { await post("/api/answer", { token: data.token, qid: q.id, choice: k }); }
      catch (e) { $("hint").textContent = "Answer not saved: " + e.message; }
    };
    label.append(input, ` ${q[k]}`);
    return label;
  }));
  $("prev").disabled = i === 0;
  $("next").disabled = i === data.questions.length - 1;
  nav();
  tick();
}

function nav() {
  $("nav").replaceChildren(...data.questions.map((q, i) => {
    const b = document.createElement("button");
    b.textContent = (i + 1) + (answers[q.id] ? " ✓" : "");
    b.disabled = i === index;
    b.onclick = () => show(i);
    return b;
  }));
}
$("prev").onclick = () => show(index - 1);
$("next").onclick = () => show(index + 1);

function tick() {
  if (!live) return;
  const left = Math.max(0, Math.ceil((endAt - Date.now()) / 1000));
  $("timer").textContent = `Time left ${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}`;
  const last = index === data.questions.length - 1, half = Date.now() >= submitAt;
  $("submit").hidden = !(last && half);
  $("hint").textContent = last && !half ? "The submit button appears after 50% of the exam time." : "";
  if (left === 0) send("Time is over. Your exam was submitted.");
}

async function send(message) {
  if (!live) return;
  try {
    await post("/api/submit", { token: data.token });
    close(message);
  } catch (e) { $("hint").textContent = e.message; }
}
$("submit").onclick = () => send("Your exam was submitted.");

function capture() {
  if (!live || !video.videoWidth) return;
  const canvas = document.createElement("canvas");
  canvas.width = Math.min(1280, video.videoWidth);
  canvas.height = video.videoHeight * canvas.width / video.videoWidth;
  canvas.getContext("2d").drawImage(video, 0, 0, canvas.width, canvas.height);
  canvas.toBlob(blob => {
    if (blob) post("/api/screenshot", { token: data.token, file: blob }).catch(() => {});
  }, "image/jpeg", 0.7);
}

function close(message) {
  live = false;
  timers.forEach(clearInterval);
  if (stream) stream.getTracks().forEach(t => t.stop());
  if (document.fullscreenElement) document.exitFullscreen();
  $("paper").hidden = true;
  $("intro").hidden = false;
  $("share").disabled = $("start").disabled = true;
  $("timer").textContent = "";
  $("note").textContent = message;
}

function violate(reason) {
  if (!live) return;
  navigator.sendBeacon("/api/violation", form({ token: data.token, reason }));
  close(`Exam closed: ${reason}. The admin has been informed.`);
}
document.addEventListener("visibilitychange", () => { if (document.hidden) violate("Switched tab or minimised the window"); });
window.addEventListener("blur", () => violate("Switched to another window or application"));
window.addEventListener("pagehide", () => violate("Closed, refreshed or left the exam page"));
document.addEventListener("fullscreenchange", () => { if (!document.fullscreenElement) violate("Exited full screen"); });
document.addEventListener("contextmenu", e => { if (live) e.preventDefault(); });
