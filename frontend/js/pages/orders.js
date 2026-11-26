// frontend/js/pages/orders.js
import { api } from "../config/api-config.js";
import { showToast } from "../utils/notifications.js";
import { money } from "../utils/formatter.js";

export function init() {
  renderCart();

  document.getElementById("clear-cart").addEventListener("click", () => {
    localStorage.removeItem("cart");
    renderCart();
  });

  document.getElementById("submit-order").addEventListener("click", async () => {
    const cart = JSON.parse(localStorage.getItem("cart") || "[]");
    if (cart.length === 0) {
      showToast("Cart is empty", "error");
      return;
    }
    try {
      const order = await api("/orders", {
        method: "POST",
        body: JSON.stringify({
          items: cart.map(c => ({ menu_item_id: c.menu_item_id, quantity: c.quantity })),
        }),
      });
      localStorage.removeItem("cart");
      showToast(`Order #${order.id} created`, "success");
      location.hash = `#/billing?order=${order.id}`;
    } catch (e) {
      showToast(`Error: ${e.message}`, "error");
    }
  });
}

function renderCart() {
  const cart = JSON.parse(localStorage.getItem("cart") || "[]");
  const list = document.getElementById("cart-list");
  if (cart.length === 0) {
    list.innerHTML = '<p class="text-gray-500 text-sm">Cart is empty. Add items from Menu.</p>';
    document.getElementById("cart-total").textContent = "KES 0.00";
    return;
  }
  list.innerHTML = cart.map(c => `
    <div class="flex justify-between border-b py-2 text-sm">
      <span>${c.name} × ${c.quantity}</span>
      <span class="font-semibold">${money(c.price * c.quantity)}</span>
    </div>`).join("");
  const total = cart.reduce((s, c) => s + c.price * c.quantity, 0);
  document.getElementById("cart-total").textContent = money(total);
}
