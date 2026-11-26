import { showToast } from "../utils/notifications.js";

export function init() {
  const button = document.querySelector("[data-check-out]");
  button?.addEventListener("click", () => showToast("Complete payment before checking out.", "info"));
}
