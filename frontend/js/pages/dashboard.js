// frontend/js/pages/dashboard.js
import { api } from "../config/api-config.js";
import { showToast } from "../utils/notifications.js";

export async function init() {
  try {
    const [menu, orders] = await Promise.all([
      api("/menu"),
      api("/orders"),
    ]);
    document.getElementById("stats").innerHTML = `
      <div class="bg-white rounded shadow p-4">
        <div class="text-gray-500 text-sm">Menu Items</div>
        <div class="text-2xl font-bold">${menu.length}</div>
      </div>
      <div class="bg-white rounded shadow p-4">
        <div class="text-gray-500 text-sm">Orders</div>
        <div class="text-2xl font-bold">${orders.length}</div>
      </div>
      <div class="bg-white rounded shadow p-4">
        <div class="text-gray-500 text-sm">Status</div>
        <div class="text-2xl font-bold text-green-600">Online</div>
      </div>
    `;
    const recent = document.getElementById("recent");
    if (orders.length === 0) {
      recent.innerHTML = '<p class="text-gray-500 text-sm">No orders yet.</p>';
    } else {
      recent.innerHTML = '<h2 class="font-semibold mb-2">Recent Orders</h2>' +
        orders.slice(-5).reverse().map(o => `
          <div class="flex justify-between border-b py-2 text-sm">
            <span>#${o.id} — ${o.items.length} items</span>
            <span class="font-semibold">KES ${o.total}</span>
          </div>`).join("");
    }
  } catch (e) {
    showToast(`Failed to load dashboard: ${e.message}`, "error");
  }
}
