// Same origin as the API, so relative URLs work locally and when deployed.
const $ = (id) => document.getElementById(id);
const fmt = (n) => "Rs " + n.toLocaleString("en-PK");
const set = (id, v) => { if ($(id)) $(id).textContent = v; };

function showResult(html) {
  $("placeholder").hidden = true;
  const r = $("result"); r.hidden = false; r.innerHTML = html;
}
const showError = (msg) => $("result") && showResult(`<p class="error-msg">${msg}</p>`);

async function loadOptions() {
  let options;
  try {
    const res = await fetch("/options");
    if (!res.ok) throw new Error();
    options = await res.json();
  } catch {
    showError("Could not load car choices. Please refresh the page.");
    if ($("cars-grid")) $("cars-grid").innerHTML = '<p class="note">Could not load cars. Please refresh.</p>';
    return;
  }
  set("stat-r2", options.metrics.test_r2);
  set("stat-mae", options.metrics.test_mae_lakh + " lakh");

  if ($("car-form")) {                                   // Estimate page
    $("model").innerHTML = options.models.map((m) => `<option value="${m.name}">${m.name}</option>`).join("");
    $("fuel").innerHTML = options.fuels.map((f) => `<option>${f}</option>`).join("");
    const pick = new URLSearchParams(location.search).get("model");   // from the Popular cars page
    if (pick && options.models.some((m) => m.name === pick)) $("model").value = pick;
    $("year").min = options.year.min; $("year").max = options.year.max; $("year").value = 2016;
    $("km").min = options.km.min;     $("km").max = options.km.max;     $("km").value = 60000;
    set("year-hint", `${options.year.min} to ${options.year.max}`);
    set("km-hint", `${options.km.min.toLocaleString()} to ${options.km.max.toLocaleString()} km`);
  }

  if ($("cars-grid")) {                                  // Popular cars page
    $("cars-grid").innerHTML = options.models.map((m) => `
      <article class="card car-card">
        <h3>${m.name}</h3>
        <p class="price">${m.median_price_lakh} lakh</p>
        <p class="meta">Typical asking price · ${m.ads.toLocaleString()} ads · ${m.min_year}–${m.max_year}</p>
        <a class="btn" href="/estimate?model=${encodeURIComponent(m.name)}">Estimate this car</a>
      </article>`).join("");
  }
}

if ($("car-form")) $("car-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const body = { model: $("model").value, year: Number($("year").value),
                 km: Number($("km").value), fuel: $("fuel").value };
  if (!body.year || !body.km) return showError("Please fill in the year and the mileage.");

  const btn = $("go");
  btn.disabled = true; btn.textContent = "Estimating…";
  try {
    const res = await fetch("/predict", { method: "POST",
      headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const data = await res.json();
    if (!res.ok) {
      const detail = Array.isArray(data.detail)
        ? data.detail.map((d) => `${d.loc.slice(-1)[0]}: ${d.msg}`).join("; ") : data.detail;
      return showError(detail || "Please check the details and try again.");
    }
    showResult(`
      <p class="res-label">Estimated value · ${body.model} ${body.year}</p>
      <p class="price">${fmt(data.estimate_pkr)}</p>
      <p class="lakh">${data.estimate_lakh} lakh</p>
      <div class="bar"><i></i></div>
      <div class="bar-labels"><span>${fmt(data.range_pkr.low)}</span><span>${fmt(data.range_pkr.high)}</span></div>
      ${data.warning ? `<p class="warn">⚠️ ${data.warning}</p>` : ""}`);
  } catch {
    showError("Could not reach the server. Check your connection and try again.");
  } finally {
    btn.disabled = false; btn.textContent = "Estimate price";
  }
});

loadOptions();
