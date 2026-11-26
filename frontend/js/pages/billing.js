// frontend/js/pages/billing.js
import { api } from "../config/api-config.js";
import { showToast } from "../utils/notifications.js";
import { money } from "../utils/formatter.js";

let orderId = null;

export async function init() {
  // Determine order id from URL query or latest order
  const params = new URLSearchParams(location.hash.split("?")[1] || "");
  orderId = Number(params.get("order"));

  if (!orderId) {
    try {
      const orders = await api("/orders");
      if (orders.length === 0) {
        document.getElementById("order-summary").innerHTML =
          '<p class="text-gray-500">No orders yet. <a href="#/menu" class="text-blue-600">Create one</a>.</p>';
        return;
      }
      orderId = orders[orders.length - 1].id;
    } catch (e) {
      showToast(`Error: ${e.message}`, "error");
      return;
    }
  }

  await refresh();
  document.getElementById("pay-btn").addEventListener("click", submitPayment);
}

async function refresh() {
  try {
    const receipt = await api(`/billing/receipt/${orderId}`);
    document.getElementById("order-summary").innerHTML = `
      <p class="mb-2 text-base font-semibold">Order #${receipt.order_id}</p>
      ${receipt.items.map(i => `
        <div class="flex justify-between border-b py-1">
          <span>${i.name} × ${i.qty}</span>
          <span>${money(i.subtotal)}</span>
        </div>`).join("")}
      <div class="flex justify-between mt-2 font-bold">
        <span>Total</span><span>${money(receipt.total)}</span>
      </div>
      <div class="flex justify-between text-sm">
        <span>Paid</span><span>${money(receipt.total_paid)}</span>
      </div>
      <div class="flex justify-between text-sm ${receipt.is_fully_paid ? 'text-green-600' : 'text-red-600'}">
        <span>${receipt.is_fully_paid ? 'Change' : 'Balance'}</span>
        <span>${receipt.is_fully_paid ? money(receipt.change) : money(receipt.balance)}</span>
      </div>`;

    document.getElementById("balance-info").innerHTML = receipt.is_fully_paid
      ? `<div class="text-green-600 font-semibold">✓ Fully paid. Change: ${money(receipt.change)}</div>
         <a href="#/receipts?order=${receipt.order_id}" class="text-blue-600 text-sm">View receipt →</a>`
      : `<div class="text-orange-600">Balance remaining: ${money(receipt.balance)}</div>`;
  } catch (e) {
    document.getElementById("order-summary").innerHTML = `<p class="text-red-600">${e.message}</p>`;
  }
}

async function submitPayment() {
  const amount = document.getElementById("pay-amount").value;
  const method = document.getElementById("pay-method").value;
  if (!amount || Number(amount) <= 0) {
    showToast("Enter a valid amount", "error");
    return;
  }
  try {
    const res = await api("/payments", {
      method: "POST",
      body: JSON.stringify({ order_id: orderId, amount, method }),
    });
    showToast(`Payment received. ${res.is_fully_paid ? 'Fully paid!' : 'Balance: ' + money(res.balance)}`, "success");
    document.getElementById("pay-amount").value = "";
    await refresh();
  } catch (e) {
    showToast(`Error: ${e.message}`, "error");
  }
}
