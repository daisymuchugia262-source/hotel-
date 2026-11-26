import { api } from "./api.js";
export const login = (credentials) => api("/auth/login", { method: "POST", body: JSON.stringify(credentials) });
export const register = (details) => api("/auth/register", { method: "POST", body: JSON.stringify(details) });
