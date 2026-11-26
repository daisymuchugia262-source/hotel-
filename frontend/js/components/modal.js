let modal;

export async function initModal() {
  if (modal) return modal;
  const root = document.getElementById("modal-root");
  const response = await fetch("/components/modal.html");
  if (!response.ok) throw new Error("Could not load modal component");
  root.innerHTML = await response.text();
  modal = root.querySelector("#app-modal");
  modal.addEventListener("click", (event) => {
    if (event.target === modal || event.target.closest("[data-modal-close]")) closeModal();
  });
  return modal;
}

export async function showModal(title, content) {
  const element = await initModal();
  element.querySelector("#modal-title").textContent = title;
  const body = element.querySelector("#modal-content");
  if (typeof content === "string") body.textContent = content;
  else { body.replaceChildren(content); }
  element.classList.remove("hidden");
  element.classList.add("flex");
}

export function closeModal() {
  if (!modal) return;
  modal.classList.add("hidden");
  modal.classList.remove("flex");
}
