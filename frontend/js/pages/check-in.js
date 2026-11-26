import { createCustomer } from "../services/customer.js";
import { showToast } from "../utils/notifications.js";
export function init() { document.getElementById("customer-form")?.addEventListener("submit", async event => { event.preventDefault(); const form = new FormData(event.currentTarget); try { await createCustomer(Object.fromEntries(form)); showToast("Customer saved", "success"); location.hash = "#/customers"; } catch (error) { showToast(error.message, "error"); } }); }
