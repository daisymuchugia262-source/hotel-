// frontend/js/router.js — hash-based page router
const routes = {
  "/":              "/pages/dashboard/dashboard.html",
  "/dashboard":     "/pages/dashboard/dashboard.html",
  "/menu":          "/pages/menu/food-menu.html",
  "/menu/drinks":   "/pages/menu/drinks-menu.html",
  "/orders/new":    "/pages/orders/new-order.html",
  "/orders":        "/pages/orders/live-orders.html",
  "/billing":       "/pages/billing/billing.html",
  "/receipts":      "/pages/billing/receipts.html",
  "/invoices":      "/pages/billing/invoices.html",
  "/payments":      "/pages/billing/payments.html",
  "/customers":     "/pages/customers/customer-list.html",
  "/tables":        "/pages/tables/table-management.html",
  "/rooms":         "/pages/rooms/room-management.html",
  "/inventory":     "/pages/inventory/stock-dashboard.html",
  "/customers/check-in": "/pages/customers/check-in.html",
  "/customers/check-out": "/pages/customers/check-out.html",
  "/customers/history": "/pages/customers/customer-history.html",
  "/tables/pricing": "/pages/tables/table-pricing.html",
  "/rooms/bookings": "/pages/rooms/room-bookings.html",
  "/rooms/pricing": "/pages/rooms/room-pricing.html",
  "/inventory/levels": "/pages/inventory/stock-levels.html",
  "/inventory/low-stock": "/pages/inventory/stock-out.html",
  "/inventory/expiry": "/pages/inventory/stock-expiry.html",
  "/inventory/suppliers": "/pages/inventory/suppliers.html",
  "/reports/sales": "/pages/reports/sales-reports.html",
  "/reports/financial": "/pages/reports/financial-reports.html",
  "/reports/stock": "/pages/reports/stock-reports.html",
};

export async function loadPage() {
  const path = (location.hash.replace(/^#/, "").split("?")[0]) || "/";
  const htmlPath = routes[path];

  const app = document.getElementById("app");
  if (!htmlPath) {
    app.innerHTML = `<div class="p-8 text-center">
      <h1 class="text-2xl font-bold text-red-600">404 — Page not found</h1>
      <p class="text-gray-500 mt-2">Path: ${path}</p>
      <a href="#/" class="text-blue-600 hover:underline mt-4 inline-block">Go home</a>
    </div>`;
    return;
  }

  try {
    const res = await fetch(htmlPath);
    if (!res.ok) throw new Error(`Page request failed (${res.status})`);
    const html = await res.text();
    app.innerHTML = html;

    // Extract module path from <script data-page> if present
    const scriptTag = app.querySelector("script[data-page-module]");
    if (scriptTag) {
      const modPath = scriptTag.getAttribute("data-page-module");
      const mod = await import(`../${modPath}`);
      if (mod.init) mod.init();
    }
  } catch (e) {
    app.innerHTML = `<div class="p-8 text-red-600">Error loading page: ${e.message}</div>`;
  }
}
