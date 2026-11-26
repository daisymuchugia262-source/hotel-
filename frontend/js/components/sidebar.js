// frontend/js/components/sidebar.js
export async function mountSidebar() {
  const res = await fetch("/components/sidebar.html");
  if (!res.ok) throw new Error("Could not load sidebar");
  document.getElementById("sidebar-mount").innerHTML = await res.text();
}
