const listEl = document.getElementById("list");
const titleEl = document.getElementById("title");
const bodyEl = document.getElementById("body");
const metaEl = document.getElementById("meta");
const saveBtn = document.getElementById("save");
const deleteBtn = document.getElementById("delete");
const newBtn = document.getElementById("new");

let notes = [];
let currentId = null;
let dirty = false;

async function api(path, options) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  if (res.status === 204) return null;
  return res.json();
}

function markDirty() {
  if (currentId == null && !titleEl.value && !bodyEl.value) {
    dirty = false;
    saveBtn.disabled = true;
    return;
  }
  dirty = true;
  saveBtn.disabled = false;
}

function renderList() {
  listEl.innerHTML = "";
  for (const n of notes) {
    const li = document.createElement("li");
    if (n.id === currentId) li.classList.add("active");
    li.innerHTML = `<strong></strong><span></span>`;
    li.querySelector("strong").textContent = n.title || "Untitled";
    li.querySelector("span").textContent = new Date(n.updated_at).toLocaleString();
    li.addEventListener("click", () => selectNote(n.id));
    listEl.appendChild(li);
  }
}

function selectNote(id) {
  if (dirty && !confirm("Discard unsaved changes?")) return;
  const n = notes.find((x) => x.id === id);
  if (!n) return;
  currentId = id;
  titleEl.value = n.title;
  bodyEl.value = n.body;
  metaEl.textContent = `Updated ${new Date(n.updated_at).toLocaleString()}`;
  dirty = false;
  saveBtn.disabled = true;
  deleteBtn.disabled = false;
  renderList();
}

function blankEditor() {
  currentId = null;
  titleEl.value = "";
  bodyEl.value = "";
  metaEl.textContent = "New note";
  dirty = false;
  saveBtn.disabled = true;
  deleteBtn.disabled = true;
  renderList();
  titleEl.focus();
}

async function refresh() {
  notes = await api("/api/notes");
  renderList();
}

async function save() {
  const payload = {
    title: titleEl.value.trim() || "Untitled",
    body: bodyEl.value,
  };
  if (currentId == null) {
    const created = await api("/api/notes", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    currentId = created.id;
  } else {
    await api(`/api/notes/${currentId}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  }
  dirty = false;
  saveBtn.disabled = true;
  deleteBtn.disabled = false;
  await refresh();
  const n = notes.find((x) => x.id === currentId);
  if (n) metaEl.textContent = `Updated ${new Date(n.updated_at).toLocaleString()}`;
  renderList();
}

async function remove() {
  if (currentId == null) return;
  if (!confirm("Delete this note?")) return;
  await api(`/api/notes/${currentId}`, { method: "DELETE" });
  blankEditor();
  await refresh();
}

titleEl.addEventListener("input", markDirty);
bodyEl.addEventListener("input", markDirty);
saveBtn.addEventListener("click", () => save().catch((e) => alert(e.message)));
deleteBtn.addEventListener("click", () => remove().catch((e) => alert(e.message)));
newBtn.addEventListener("click", blankEditor);

window.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") {
    e.preventDefault();
    if (!saveBtn.disabled) save().catch((err) => alert(err.message));
  }
});

refresh()
  .then(() => {
    if (notes[0]) selectNote(notes[0].id);
    else blankEditor();
  })
  .catch((err) => {
    metaEl.textContent = `API error: ${err.message}`;
  });
