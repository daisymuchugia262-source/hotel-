// frontend/js/pages/receipts.js
import { api } from "../config/api-config.js";
import { money, date } from "../utils/formatter.js";

export async function init() {
  const params = new URLSearchParams(location.hash.split("?")[1] || "");
  let orderId = Number(params.get("order"));

  if (!orderId) {
    const orders = await api("/orders");
    if (orders.length === 0) {
      document.getElementById("receipt-box").innerHTML =
        '<p class="text-gray-500">No orders yet.</p>';
      return;
    }
    orderId = orders[orders.length - 1].id;
  }

  try {
    const r = await api(`/billing/receipt/${orderId}`);
    document.getElementById("receipt-box").innerHTML = `
      <div class="text-center mb-4">
        <h2 class="text-xl font-bold">HOTEL BILLING</h2>
        <p class="text-sm text-gray-500">Receipt #${r.order_id} — ${date(new Date())}</p>
      </div>
      <table class="w-full text-sm">
        <thead class="border-b">
          <tr><th class="text-left py-1">Item</th><th class="text-center">Qty</th><th class="text-right">Subtotal</th></tr>
        </thead>
        <tbody>
          ${r.items.map(i => `
            <tr class="border-b">
              <td class="py-1">${i.name}</td>
              <td class="text-center">${i.qty}</td>
              <td class="text-right">${money(i.subtotal)}</td>
            </tr>`).join("")}
        </tbody>
      </table>
      <div class="mt-4 text-sm">
        <div class="flex justify-between font-bold text-base border-t pt-2">
          <span>TOTAL</span><span>${money(r.total)}</span>
        </div>
        <div class="flex justify-between mt-1"><span>Paid</span><span>${money(r.total_paid)}</span></div>
        ${r.is_fully_paid
          ? `<div class="flex justify-between text-green-600 font-semibold"><span>CHANGE</span><span>${money(r.change)}</span></div>`
          : `<div class="flex justify-between text-red-600 font-semibold"><span>BALANCE</span><span>${money(r.balance)}</span></div>`}
      </div>
      <div class="mt-4 text-xs text-gray-500 text-center">
        Payments: ${r.payments.length} record(s)
      </div>
      <div class="mt-6 text-center text-xs text-gray-400">Thank you for dining with us!</div>`;
  } catch (e) {
    document.getElementById("receipt-box").innerHTML = `<p class="text-red-600">${e.message}</p>`;
  }
}
