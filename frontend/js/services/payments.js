import { api } from "./api.js";
export const pay = (payment) => api("/payments", { method: "POST", body: JSON.stringify(payment) });
export const listPayments = (orderId) => api(`/payments/order/${orderId}`);
