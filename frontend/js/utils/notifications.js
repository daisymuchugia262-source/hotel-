// frontend/js/utils/notifications.js
export function showToast(message, type = "info") {
  const colors = { info: "bg-blue-600", success: "bg-green-600", error: "bg-red-600" };
  const root = document.getElementById("toast-root");
  if (!root) return;
  const el = document.createElement("div");
  el.className = `${colors[type]} text-white px-4 py-2 rounded shadow-lg`;
  el.textContent = message;
  root.appendChild(el);
  setTimeout(() => el.remove(), 3000);
}
