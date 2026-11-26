import { api } from "./api.js";
export const listCustomers = () => api("/customers");
export const createCustomer = (customer) => api("/customers", { method: "POST", body: JSON.stringify(customer) });
