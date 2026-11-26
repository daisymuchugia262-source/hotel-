// frontend/js/components/navbar.js
export async function mountNavbar() {
  const res = await fetch("/components/navbar.html");
  if (!res.ok) throw new Error("Could not load navigation");
  document.getElementById("navbar-mount").innerHTML = await res.text();
}
