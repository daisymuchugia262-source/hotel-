import { login } from "../services/auth.js";
import { showToast } from "../utils/notifications.js";
export function init() { document.getElementById("login-form")?.addEventListener("submit", async event => { event.preventDefault(); try { const result = await login(Object.fromEntries(new FormData(event.currentTarget))); localStorage.setItem("auth", JSON.stringify(result)); showToast("Signed in", "success"); location.hash = "#/dashboard"; } catch (error) { showToast(error.message, "error"); } }); }
