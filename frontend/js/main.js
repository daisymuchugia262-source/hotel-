// frontend/js/main.js — app bootstrap
import { mountNavbar } from "./components/navbar.js";
import { mountSidebar } from "./components/sidebar.js";
import { mountFooter } from "./components/footer.js";
import { loadPage } from "./router.js";
import { initModal } from "./components/modal.js";

(async function bootstrap() {
  await mountNavbar();
  await mountSidebar();
  await mountFooter();
  await initModal();
  await loadPage();
  window.addEventListener("hashchange", loadPage);
})();
