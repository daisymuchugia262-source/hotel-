// frontend/js/pages/menu.js
import { api } from "../config/api-config.js";
import { showToast } from "../utils/notifications.js";
import { money } from "../utils/formatter.js";

export async function init() {
  try {
    const items = await api("/menu?available=true");
    const grid = document.getElementById("menu-grid");
    grid.innerHTML = items.map(i => `
      <div class="bg-white rounded shadow p-4 flex flex-col justify-between">
        <div>
          <h3 class="font-semibold">${i.name}</h3>
          <p class="text-gray-500 text-sm">${i.category}</p>
          <p class="text-blue-600 font-bold mt-2">${money(i.price)}</p>
        </div>
        <button data-id="${i.id}" data-name="${i.name}" data-price="${i.price}"
                class="add-btn mt-3 bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded text-sm">
          Add to order
        </button>
      </div>`).join("");

    grid.querySelectorAll(".add-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const item = {
          id: Number(btn.dataset.id),
          name: btn.dataset.name,
          price: Number(btn.dataset.price),
        };
        addToCart(item);
        showToast(`Added ${item.name}`, "success");
      });
    });
  } catch (e) {
    showToast(`Failed to load menu: ${e.message}`, "error");
  }
}

function addToCart(item) {
  const cart = JSON.parse(localStorage.getItem("cart") || "[]");
  const existing = cart.find(c => c.menu_item_id === item.id);
  if (existing) existing.quantity += 1;
  else cart.push({ menu_item_id: item.id, name: item.name,
                   price: item.price, quantity: 1 });
  localStorage.setItem("cart", JSON.stringify(cart));
}
