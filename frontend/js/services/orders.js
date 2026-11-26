import { api } from "./api.js";
export const listOrders = () => api("/orders");
export const getOrder = (id) => api(`/orders/${id}`);
export const createOrder = (order) => api("/orders", { method: "POST", body: JSON.stringify(order) });
