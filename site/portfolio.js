const plate = document.querySelector(".plate");
if (plate) {
  const switcher = plate.querySelector(".switcher");
  switcher.hidden = false;
  switcher.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-view]");
    if (!button) return;
    plate.dataset.view = button.dataset.view;
    for (const choice of switcher.querySelectorAll("button")) {
      choice.setAttribute("aria-pressed", String(choice === button));
    }
    plate.querySelector("figcaption .figlabel").textContent = button.dataset.view === "mesh"
      ? "Wire mesh" : "Solid relief";
  });
  const motion = matchMedia("(prefers-reduced-motion: no-preference) and (pointer: fine)");
  const scene = plate.querySelector(".scene");
  scene.addEventListener("pointermove", (event) => {
    if (!motion.matches) return;
    const bounds = scene.getBoundingClientRect();
    scene.style.setProperty("--dx", (14 * ((event.clientX - bounds.left) / bounds.width - .5)) + "px");
    scene.style.setProperty("--dy", (10 * ((event.clientY - bounds.top) / bounds.height - .5)) + "px");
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
  const slider = identityCard.querySelector(".reveal-input");
  const toolbar = identityCard.querySelector(".portrait-toolbar");
  const buttons = toolbar.querySelectorAll("button[data-side]");
  const notes = identityCard.querySelectorAll("[data-note]");

  function reveal(amount) {
    const side = amount >= 50 ? "hacker" : "coder";
    identityCard.style.setProperty("--reveal", amount + "%");
    slider.value = String(amount);
    slider.setAttribute("aria-valuetext", amount + "% hacker illustration");
    identityCard.dataset.side = side;
    for (const button of buttons) {
      const endpoint = button.dataset.side === "hacker" ? 100 : 0;
      button.setAttribute("aria-pressed", String(amount === endpoint));
    }
    for (const note of notes) {
      const shouldHide = note.dataset.note !== side;
      if (note.hidden !== shouldHide) note.hidden = shouldHide;
    }
  }

  for (const button of buttons) {
    button.addEventListener("click", () => {
      identityCard.classList.add("animate-reveal");
      reveal(button.dataset.side === "hacker" ? 100 : 0);
    });
  }
  slider.addEventListener("input", () => {
    identityCard.classList.remove("animate-reveal");
    reveal(slider.valueAsNumber);
  });
  reveal(slider.valueAsNumber);
  slider.hidden = false;
  toolbar.hidden = false;
}
