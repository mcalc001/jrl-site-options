/* ------------------------------------------------------------------
   SETTINGS: the two things you'll want to edit
------------------------------------------------------------------- */

// 1. The email address quote requests are sent to (via formsubmit.co, free,
//    no account needed). Put Jose's email between the quotes.
//    The very first request triggers a one-off confirmation email to that
//    address; click the link in it and every request after that arrives
//    as a normal email with the photos attached.
//    While this is empty the form runs in preview mode and sends nothing.
const QUOTE_EMAIL = "";

// 2. The gallery. Drop photos into the "images" folder and list them here.
//    category must be "kitchens", "furniture" or "other".
//    "tone" is just the placeholder colour shown until the photo exists.
const PROJECTS = [
  { title: "Shaker kitchen",      detail: "Sage green, satin",  category: "kitchens",  img: "images/kitchen-1.jpg",   tone: "#5f7466" },
  { title: "Kitchen island",      detail: "Deep navy, matt",    category: "kitchens",  img: "images/kitchen-2.jpg",   tone: "#2c3e50" },
  { title: "Oak kitchen respray", detail: "Soft white, satin",  category: "kitchens",  img: "images/kitchen-3.jpg",   tone: "#b9b4a6" },
  { title: "Fitted wardrobes",    detail: "Warm grey, matt",    category: "furniture", img: "images/furniture-1.jpg", tone: "#7d7a74" },
  { title: "Welsh dresser",       detail: "Dusky blue, satin",  category: "furniture", img: "images/furniture-2.jpg", tone: "#5d7285" },
  { title: "Internal doors",      detail: "Charcoal, satin",    category: "other",     img: "images/other-1.jpg",     tone: "#3a3f42" },
];

const MAX_PHOTOS = 6;
const MAX_PHOTO_MB = 20;     // per photo, before shrinking
const MAX_TOTAL_MB = 9.5;    // all photos together, after shrinking
const PHOTO_MAX_EDGE = 1600; // longest side in pixels after shrinking

/* ------------------------------------------------------------------ */

const $ = (sel, root = document) => root.querySelector(sel);

$("#year").textContent = new Date().getFullYear();

/* Mobile menu */
const nav = $("#nav");
const toggle = $(".nav-toggle");
toggle.addEventListener("click", () => {
  const open = nav.classList.toggle("is-open");
  toggle.setAttribute("aria-expanded", open);
});
nav.addEventListener("click", (e) => {
  if (e.target.tagName === "A") {
    nav.classList.remove("is-open");
    toggle.setAttribute("aria-expanded", "false");
  }
});

/* Before / after slider */
const compare = $("#compare");
$("input", compare).addEventListener("input", (e) => {
  compare.style.setProperty("--pos", e.target.value + "%");
});

/* Gallery */
const gallery = $("#gallery");
const lightbox = $("#lightbox");

function renderGallery(filter = "all") {
  gallery.innerHTML = "";
  PROJECTS.filter((p) => filter === "all" || p.category === filter).forEach((p) => {
    const tile = document.createElement("button");
    tile.className = "tile";
    tile.type = "button";
    tile.innerHTML = `
      <div class="photo" style="--tone:${p.tone}">
        <img src="${p.img}" alt="${p.title}, ${p.detail}" loading="lazy">
        <span class="photo-note">Your photo here</span>
      </div>
      <div class="tile-caption"><span>${p.title}</span><span>${p.detail}</span></div>`;
    $("img", tile).addEventListener("error", (e) => e.target.remove());
    tile.addEventListener("click", () => openLightbox(p));
    gallery.appendChild(tile);
  });
}

function openLightbox(p) {
  const box = $(".lightbox-photo", lightbox);
  box.style.setProperty("--tone", p.tone);
  box.innerHTML = `<img src="${p.img}" alt="${p.title}"><span class="photo-note">Your photo here</span>`;
  $("img", box).addEventListener("error", (e) => e.target.remove());
  $(".lightbox-caption", lightbox).textContent = `${p.title} · ${p.detail}`;
  lightbox.showModal();
}
$(".lightbox-close").addEventListener("click", () => lightbox.close());
lightbox.addEventListener("click", (e) => { if (e.target === lightbox) lightbox.close(); });

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    document.querySelectorAll(".chip").forEach((c) => c.classList.remove("is-active"));
    chip.classList.add("is-active");
    renderGallery(chip.dataset.filter);
  });
});
renderGallery();

/* Quote form: photo picking */
const form = $("#quote-form");
const fileInput = $("#photos");
const dropzone = $("#dropzone");
const thumbs = $("#thumbs");
const statusEl = $("#form-status");
let photos = [];

function setStatus(msg, kind = "") {
  statusEl.textContent = msg;
  statusEl.className = "form-status " + kind;
}

function addPhotos(fileList) {
  let note = "";
  for (const file of fileList) {
    if (!file.type.startsWith("image/")) { note = "Only image files can be added."; continue; }
    if (file.size > MAX_PHOTO_MB * 1024 * 1024) { note = `Photos must be under ${MAX_PHOTO_MB}MB each.`; continue; }
    if (photos.length >= MAX_PHOTOS) { note = `You can add up to ${MAX_PHOTOS} photos.`; break; }
    photos.push(file);
  }
  setStatus(note, note ? "err" : "");
  renderThumbs();
}

function renderThumbs() {
  thumbs.innerHTML = "";
  photos.forEach((file, i) => {
    const li = document.createElement("li");
    const img = document.createElement("img");
    img.src = URL.createObjectURL(file);
    img.alt = file.name;
    img.onload = () => URL.revokeObjectURL(img.src);
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = "×";
    btn.setAttribute("aria-label", `Remove ${file.name}`);
    btn.addEventListener("click", () => { photos.splice(i, 1); renderThumbs(); });
    li.append(img, btn);
    thumbs.appendChild(li);
  });
}

fileInput.addEventListener("change", () => { addPhotos(fileInput.files); fileInput.value = ""; });
["dragenter", "dragover"].forEach((ev) =>
  dropzone.addEventListener(ev, (e) => { e.preventDefault(); dropzone.classList.add("is-over"); }));
["dragleave", "drop"].forEach((ev) =>
  dropzone.addEventListener(ev, (e) => { e.preventDefault(); dropzone.classList.remove("is-over"); }));
dropzone.addEventListener("drop", (e) => addPhotos(e.dataTransfer.files));

/* Quote form: sending */
form.addEventListener("submit", async (e) => {
  e.preventDefault();

  let firstBad = null;
  form.querySelectorAll("[required]").forEach((el) => {
    const bad = !el.checkValidity();
    el.classList.toggle("invalid", bad);
    if (bad && !firstBad) firstBad = el;
  });
  if (firstBad) {
    setStatus("Please fill in the highlighted fields.", "err");
    firstBad.focus();
    return;
  }
  if (form._honey.value) return; // spam bot
  const btn = form.querySelector("button[type=submit]");
  btn.disabled = true;
  setStatus(photos.length ? "Preparing your photos…" : "Sending…");
  try {
    const total = await attachPhotos();
    if (total > MAX_TOTAL_MB * 1024 * 1024) {
      setStatus("Those photos are too large to send together. Please remove one or two and try again.", "err");
      return;
    }
    if (!QUOTE_EMAIL) {
      const n = photos.length;
      setStatus(`Preview mode: the form works, but no email address is set yet so nothing was sent (${n} photo${n === 1 ? "" : "s"}, ${(total / 1048576).toFixed(1)}MB after shrinking).`, "ok");
      return;
    }
    setHidden("_subject", `Quote request: ${form.type.value} (${form.name.value})`);
    setHidden("_template", "table");
    setHidden("_next", new URL("thanks.html", location.href).href);
    form.action = "https://formsubmit.co/" + QUOTE_EMAIL;
    setStatus("Sending…");
    form.submit(); // leaves the page; lands on thanks.html when done
  } catch {
    setStatus("Sorry, something went wrong. Please try again, or call or email us instead.", "err");
  } finally {
    btn.disabled = false;
  }
});

function setHidden(name, value) {
  let el = form.querySelector(`input[type=hidden][name="${name}"]`);
  if (!el) {
    el = document.createElement("input");
    el.type = "hidden";
    el.name = name;
    form.appendChild(el);
  }
  el.value = value;
}

/* Phone photos are often 5MB+ each and the form service allows 10MB in
   total, so each photo is shrunk to a sensible size before sending. */
async function shrink(file) {
  try {
    const bmp = await createImageBitmap(file);
    const scale = Math.min(1, PHOTO_MAX_EDGE / Math.max(bmp.width, bmp.height));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(bmp.width * scale);
    canvas.height = Math.round(bmp.height * scale);
    canvas.getContext("2d").drawImage(bmp, 0, 0, canvas.width, canvas.height);
    const blob = await new Promise((r) => canvas.toBlob(r, "image/jpeg", 0.8));
    if (!blob || blob.size >= file.size) return file;
    return new File([blob], file.name.replace(/\.\w+$/, "") + ".jpg", { type: "image/jpeg" });
  } catch {
    return file; // a format this browser can't read: send it as it is
  }
}

// Puts the shrunk photos into real file fields on the form. Returns total bytes.
async function attachPhotos() {
  form.querySelectorAll(".photo-field").forEach((el) => el.remove());
  let total = 0;
  for (const [i, original] of photos.entries()) {
    const file = await shrink(original);
    total += file.size;
    const input = document.createElement("input");
    input.type = "file";
    input.name = `photo${i + 1}`;
    input.className = "photo-field hp";
    const dt = new DataTransfer();
    dt.items.add(file);
    input.files = dt.files;
    form.appendChild(input);
  }
  return total;
}
