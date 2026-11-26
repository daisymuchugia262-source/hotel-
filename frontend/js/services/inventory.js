import { api } from "./api.js";
export const listInventory = () => api("/inventory");
export const listLowStock = () => api("/inventory/low-stock");
