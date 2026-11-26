import { api } from "./api.js";
export const getReceipt = (orderId) => api(`/billing/receipt/${orderId}`);
export const createInvoice = (orderId, invoice_number) => api(`/billing/invoice/${orderId}`, { method: "POST", body: JSON.stringify({ invoice_number }) });
