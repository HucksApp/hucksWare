const plate = document.querySelector(".plate");
if (plate) {
  const switcher = plate.querySelector(".switcher");
  switcher.hidden = false;
  const mesh = plate.querySelector(".mesh");
  switcher.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-view]");
    if (!button) return;
    if (button.dataset.view === "mesh" && !mesh.getAttribute("src")) {
      mesh.src = mesh.dataset.src;
    }
    plate.dataset.view = button.dataset.view;
    for (const choice of switcher.querySelectorAll("button")) {
      choice.setAttribute("aria-pressed", String(choice === button));
    }
    plate.querySelector("figcaption .figlabel").textContent = button.dataset.view === "mesh"
      ? "Surface study / wire mesh" : "Surface study / solid relief";
  });
  const motion = matchMedia("(prefers-reduced-motion: no-preference) and (pointer: fine)");
  const scene = plate.querySelector(".scene");
  scene.addEventListener("pointermove", (event) => {
    if (!motion.matches) return;
    const bounds = scene.getBoundingClientRect();
    scene.style.setProperty("--dx", (3 * ((event.clientX - bounds.left) / bounds.width - .5)) + "px");
    scene.style.setProperty("--dy", (3 * ((event.clientY - bounds.top) / bounds.height - .5)) + "px");
  });
  scene.addEventListener("pointerleave", () => {
    scene.style.removeProperty("--dx");
    scene.style.removeProperty("--dy");
  });
}
const filters = document.querySelector(".filters");
if (filters) {
  filters.hidden = false;
  filters.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-filter]");
    if (!button) return;
    for (const choice of filters.querySelectorAll("button")) {
      choice.setAttribute("aria-pressed", String(choice === button));
    }
    let visible = 0;
    for (const app of document.querySelectorAll(".app-index details")) {
      app.hidden = button.dataset.filter !== "all" && app.dataset.group !== button.dataset.filter;
      if (!app.hidden) visible++;
    }
    document.querySelector("#filter-status").textContent = visible + " projects shown";
  });
}

const identityCard = document.querySelector(".identity-card");
if (identityCard) {
  const controls = identityCard.querySelector(".persona-controls");
  const buttons = controls.querySelectorAll("button[data-side]");
  const notes = identityCard.querySelectorAll("[data-note]");

  function showSide(side) {
    identityCard.dataset.side = side;
    for (const button of buttons) {
      button.setAttribute("aria-pressed", String(button.dataset.side === side));
    }
    for (const note of notes) {
      note.hidden = note.dataset.note !== side;
    }
  }

  for (const button of buttons) {
    button.addEventListener("click", () => showSide(button.dataset.side));
  }
  showSide(identityCard.dataset.side);
  controls.hidden = false;
}
