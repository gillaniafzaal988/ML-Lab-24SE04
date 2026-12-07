// Shared header + footer for every page, plus small scroll reveals.
document.documentElement.classList.add("js");
const links = [["/", "Home"], ["/estimate", "Estimate"], ["/cars", "Popular cars"],
               ["/how-it-works", "How it works"], ["/about", "About"]];
const here = location.pathname.replace(/\/$/, "") || "/";

document.getElementById("site-header").innerHTML = `
  <header class="nav">
    <a class="logo" href="/">Car<span>Worth</span> PK</a>
    <button class="menu-btn" id="menu-btn" aria-label="Menu" aria-expanded="false">☰</button>
    <nav id="menu">
      ${links.map(([h, t]) => `<a href="${h}" ${h === here ? 'class="active" aria-current="page"' : ""}>${t}</a>`).join("")}
      <a class="btn btn-small" href="/estimate">Get a price</a>
    </nav>
  </header>`;
document.getElementById("site-footer").innerHTML = `
  <footer>
    <div class="foot-grid">
      <div><a class="logo" href="/">Car<span>Worth</span> PK</a>
        <p>Quick used-car price estimates for Pakistan, powered by a machine-learning model.</p></div>
      <div><h4>Pages</h4>${links.map(([h, t]) => `<a href="${h}">${t}</a>`).join("")}</div>
      <div><h4>For developers</h4><a href="/docs">API docs</a><a href="/health">Service status</a></div>
    </div>
    <p class="legal">Estimates are a guide, not a guaranteed selling price. · ML Lab 07 · Afzal Ali Ahmed (2024-SE-04)</p>
  </footer>`;

const btn = document.getElementById("menu-btn"), menu = document.getElementById("menu");
btn.addEventListener("click", () => {
  const open = menu.classList.toggle("open");
  btn.setAttribute("aria-expanded", open);
});

// fade-up on scroll (skipped for people who prefer reduced motion)
const reveal = [...document.querySelectorAll(".reveal")];
if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
  }), { threshold: .15 });
  reveal.forEach((el) => io.observe(el));
} else reveal.forEach((el) => el.classList.add("in"));
