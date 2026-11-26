import { api } from "../config/api-config.js";
import { money } from "../utils/formatter.js";
import { showToast } from "../utils/notifications.js";

const escapeHtml = (value) => String(value ?? "").replace(/[&<>'"]/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", "'":"&#39;", '"':"&quot;" }[c]));
const label = (key) => key.replaceAll("_", " ").replace(/\b\w/g, c => c.toUpperCase());

export async function init() {
  const config = document.querySelector("script[data-resource]")?.dataset;
  if (!config) return;
  const target = document.getElementById("resource-content");
  target.innerHTML = '<p class="text-sm text-slate-500">Loading…</p>';
  try {
    const records = await api(config.endpoint);
    if (!records.length) {
      target.innerHTML = '<p class="rounded bg-white p-4 text-sm text-slate-500 shadow">No records available.</p>';
      return;
    }
    const fields = config.fields.split(",");
    target.innerHTML = `<div class="overflow-x-auto rounded-lg bg-white shadow"><table class="w-full text-left text-sm"><thead class="bg-slate-50 text-slate-600"><tr>${fields.map(f => `<th class="px-4 py-3 font-medium">${label(f)}</th>`).join("")}</tr></thead><tbody>${records.map(record => `<tr class="border-t border-slate-100">${fields.map(field => `<td class="px-4 py-3">${format(field, record[field])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
  } catch (error) {
    target.innerHTML = `<p class="rounded bg-red-50 p-4 text-sm text-red-700">${escapeHtml(error.message)}</p>`;
    showToast(`Could not load ${config.title}`, "error");
  }
}

function format(field, value) {
  if (field.includes("price") || field === "amount" || field === "unit_cost") return money(value);
  return escapeHtml(value);
}
