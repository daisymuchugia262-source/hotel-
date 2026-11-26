// frontend/js/components/footer.js
export async function mountFooter() {
  const res = await fetch("/components/footer.html");
  if (!res.ok) throw new Error("Could not load footer");
  document.getElementById("footer-mount").innerHTML = await res.text();
}
