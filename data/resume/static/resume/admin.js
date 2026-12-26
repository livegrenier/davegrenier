const W = {
  saved: "The new order is on your website",
  saving: "Saving the new order",
  notSaved: "The new order was not saved. Reload this page and try again.",
  ready: " is ready. Press Save to put it on your website.",
  notPdf: "That is not a PDF.",
  notPicture: "That is not a picture.",
};
const one = (s, box = document) => box.querySelector(s);

const side = one(".side");
if (side)
  one(".open-menu").onclick = (e) => e.currentTarget.setAttribute("aria-expanded", side.classList.toggle("open"));

// drag an item by its handle, or use the arrow keys on it
function sortable(list, changed) {
  let li = null,
    y = 0,
    x = 0,
    frame;
  const place = () => {
    const over = document.elementFromPoint(x, y)?.closest("li");
    if (!over || over === li || over.parentNode !== list) return;
    const all = [...list.children],
      down = all.indexOf(over) > all.indexOf(li);
    const a = over.getBoundingClientRect(),
      grid = list.classList.contains("logos");
    const past = grid
      ? down
        ? x > a.left + a.width * 0.3
        : x < a.left + a.width * 0.7
      : down
        ? y > a.top + a.height * 0.4
        : y < a.top + a.height * 0.6;
    if (past) down ? over.after(li) : over.before(li);
  };
  const scroll = () => {
    const edge = 90,
      d = y < edge ? y - edge : y > innerHeight - edge ? y - innerHeight + edge : 0;
    if (d) {
      scrollBy(0, d / 5);
      place();
    }
    frame = requestAnimationFrame(scroll);
  };
  const move = (e) => {
    x = e.clientX;
    y = e.clientY;
    place();
  };
  const drop = () => {
    if (!li) return;
    li.classList.remove("moving");
    document.body.classList.remove("dragging");
    li = null;
    cancelAnimationFrame(frame);
    removeEventListener("pointermove", move);
    changed();
  };
  addEventListener("pointerup", drop);
  addEventListener("pointercancel", drop);
  list.addEventListener("pointerdown", (e) => {
    const grip = e.target.closest(".grip");
    if (!grip || e.button) return;
    e.preventDefault();
    grip.focus({ preventScroll: true });
    grip.releasePointerCapture?.(e.pointerId);
    li = grip.closest("li");
    x = e.clientX;
    y = e.clientY;
    li.classList.add("moving");
    document.body.classList.add("dragging");
    addEventListener("pointermove", move);
    frame = requestAnimationFrame(scroll);
  });
  list.addEventListener("keydown", (e) => {
    const grip = e.target.closest(".grip"),
      up = e.key === "ArrowUp" || e.key === "ArrowLeft",
      down = e.key === "ArrowDown" || e.key === "ArrowRight";
    if (!grip || (!up && !down)) return;
    e.preventDefault();
    const me = grip.closest("li"),
      next = up ? me.previousElementSibling : me.nextElementSibling;
    if (next) {
      up ? next.before(me) : next.after(me);
      grip.focus();
      changed();
    }
  });
}

// lists: a new order is saved right away
const list = one("[data-order]");
if (list) {
  const toast = one(".toast.live"),
    order = () => [...list.children].map((li) => +li.dataset.pk);
  let saved = order().join(),
    timer,
    queue = Promise.resolve();
  const say = (text, bad) => {
    toast.textContent = text;
    toast.classList.toggle("bad", !!bad);
    toast.hidden = false;
    clearTimeout(timer);
    if (!bad) timer = setTimeout(() => (toast.hidden = true), 2500);
  };
  addEventListener("beforeunload", (e) => {
    if (order().join() !== saved) e.preventDefault();
  });
  const save = () =>
    (queue = queue.then(async () => {
      const now = order();
      if (now.join() === saved) return;
      say(W.saving);
      try {
        const r = await fetch(list.dataset.order, {
          method: "POST",
          keepalive: true,
          body: JSON.stringify(now),
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": one("[name=csrfmiddlewaretoken]", one("#content")).value,
          },
        });
        if (!r.ok || !(await r.json()).saved) throw 0;
        saved = now.join();
        say(W.saved);
      } catch {
        say(W.notSaved, true);
      }
    }));
  sortable(list, save);
}

// show the file that was chosen before it is saved
document.querySelectorAll(".file").forEach((box) => {
  const input = one("input[type=file]", box),
    shown = one(".shown", box),
    note = one(".chosen", box),
    pdf = box.classList.contains("is-pdf");
  input.addEventListener("change", () => {
    const f = input.files[0];
    if (!f) return;
    note.classList.remove("bad");
    note.textContent = f.name + W.ready;
    const remove = one(".drop input", box);
    if (remove) remove.checked = false;
    if (pdf) return shown.replaceChildren();
    const el = new Image();
    el.alt = "";
    el.src = URL.createObjectURL(f);
    shown.replaceChildren(el);
  });
  for (const t of ["dragenter", "dragover", "dragleave", "drop"])
    box.addEventListener(t, (e) => {
      e.preventDefault();
      box.classList.toggle("over", t === "dragenter" || t === "dragover");
    });
  box.addEventListener("drop", (e) => {
    const f = e.dataTransfer.files[0];
    if (!f) return;
    if (pdf ? f.type !== "application/pdf" : !f.type.startsWith("image/")) {
      note.classList.add("bad");
      note.textContent = pdf ? W.notPdf : W.notPicture;
      return;
    }
    const d = new DataTransfer();
    d.items.add(f);
    input.files = d.files;
    input.dispatchEvent(new Event("change", { bubbles: true }));
  });
});

// a text with one item per line, shown as a list of boxes
document.querySelectorAll(".items").forEach((box) => {
  const text = one("textarea", box),
    row = one("template", box).content.firstElementChild,
    add = one(".add", box),
    list = document.createElement("ol");
  const save = () => {
    text.value = [...list.querySelectorAll("input")]
      .map((i) => i.value.trim())
      .filter(Boolean)
      .join("\n");
    text.dispatchEvent(new Event("change", { bubbles: true }));
  };
  const insert = (value, after) => {
    const li = document.importNode(row, true);
    one("input", li).value = value;
    after ? after.after(li) : list.append(li);
    return li;
  };
  const focus = (li) => one("input", li).focus();
  const remove = (li) => {
    const next = li.nextElementSibling || li.previousElementSibling;
    li.remove();
    next ? focus(next) : add.focus();
    save();
  };
  text.value
    .split("\n")
    .filter((v) => v.trim())
    .forEach((v) => insert(v.trim()));
  if (!list.children.length) insert("");
  text.hidden = true;
  text.required = false; // the browser cannot point at a hidden box, the server checks it
  text.after(list);
  add.hidden = false;
  add.onclick = () => focus(insert(""));
  sortable(list, save);
  list.addEventListener("input", save);
  list.addEventListener("click", (e) => {
    const button = e.target.closest(".remove");
    if (button) remove(button.closest("li"));
  });
  list.addEventListener("keydown", (e) => {
    if (e.target.tagName !== "INPUT") return;
    const li = e.target.closest("li");
    if (e.key === "Enter") {
      e.preventDefault();
      focus(insert("", li));
    } else if (e.key === "Backspace" && !e.target.value && list.children.length > 1) {
      e.preventDefault();
      remove(li);
    }
  });
  list.addEventListener("paste", (e) => {
    const lines = e.clipboardData
      .getData("text")
      .split(/[\n•]/)
      .map((v) => v.trim())
      .filter(Boolean);
    if (e.target.tagName !== "INPUT" || lines.length < 2) return;
    e.preventDefault();
    let li = e.target.closest("li");
    if (!e.target.value) e.target.value = lines.shift();
    lines.forEach((v) => (li = insert(v, li)));
    focus(li);
    save();
  });
});

// do not lose what was typed
const form = one(".change-form #content-main form");
if (form) {
  let dirty = false;
  form.addEventListener("input", () => (dirty = true));
  form.addEventListener("change", () => (dirty = true));
  form.addEventListener("submit", () => {
    dirty = false;
    setTimeout(() => form.classList.add("busy"));
  });
  addEventListener("pageshow", () => form.classList.remove("busy"));
  addEventListener("beforeunload", (e) => {
    if (dirty) e.preventDefault();
  });
}
