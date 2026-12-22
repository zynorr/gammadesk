/* GammaDesk console — p1: header, tabs, services explorer, detail. */
(function () {
  const D = window.GAMMADESK_DATA;
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  window.GD = { D, $, esc, fmtTime: (s) => (s ? String(s).replace("T", " ").replace("Z", " UTC") : "—") };
  if (!D) {
    document.querySelector("main").innerHTML = '<div class="empty">data.js not found. Run <code>gammadesk console export --out web/console</code> first.</div>';
    return;
  }
  const { fmtTime } = window.GD;
  const VERIFY_CLASS = { manifest_ok: "ok", manifest_partial: "warn", manifest_stale_cache: "warn", html_not_manifest: "err", unparseable_not_json: "err", json_parse_error: "err", json_not_object: "err", rejected_oversize: "err", unreachable: "err" };
  const verifyBadge = (v) => `<span class="badge ${VERIFY_CLASS[v] || "muted"}">${esc(v)}</span>`;
  const yesNo = (b) => (b ? '<span class="badge ok">yes</span>' : '<span class="badge muted">no</span>');

  const snap = D.snapshot || {};
  $("snapshot-meta").innerHTML =
    `<span class="badge accent">${esc(D.network || "finney")}</span> ` +
    `<span class="badge warn">cached snapshot · NOT live</span><br>` +
    `block ${esc(snap.block ?? "—")} · scanned ${esc(fmtTime(snap.scanned_at))} · ${esc((D.services || []).length)} services`;
  $("generated").textContent = `data generated ${fmtTime(D.generated_at)}`;
  $("disclaimers").innerHTML = "<ul>" + (D.disclaimers || []).map((x) => `<li>${esc(x)}</li>`).join("") + "</ul>";

  const tabs = Array.from(document.querySelectorAll(".tab"));
  window.GD.activate = function (name) {
    tabs.forEach((t) => t.classList.toggle("active", t.dataset.tab === name));
    document.querySelectorAll(".panel").forEach((p) => p.classList.toggle("active", p.id === `tab-${name}`));
  };
  tabs.forEach((t) => t.addEventListener("click", () => window.GD.activate(t.dataset.tab)));

  const searchEl = $("svc-search"), verifyEl = $("svc-verify");
  Array.from(new Set((D.services || []).map((s) => s.verification))).sort()
    .forEach((v) => { verifyEl.innerHTML += `<option value="${esc(v)}">${esc(v)}</option>`; });

  function servicesTable() {
    const q = searchEl.value.trim().toLowerCase();
    const vf = verifyEl.value;
    const rows = (D.services || []).filter((s) => {
      const hay = `${s.netuid} ${s.subnet_name || ""} ${s.service_name || ""} ${s.category || ""}`.toLowerCase();
      return (!q || hay.includes(q)) && (!vf || s.verification === vf);
    });
    const head = "<thead><tr><th>SN</th><th>Service</th><th>Category</th><th>Manifest</th><th>gamma</th><th>btauth</th><th>balance url</th><th>checked</th></tr></thead>";
    const body = rows.map((s) =>
      `<tr data-netuid="${s.netuid}"><td class="num">${s.netuid}</td><td>${esc(s.service_name || s.subnet_name)}</td>` +
      `<td>${esc(s.category || "—")}</td><td>${verifyBadge(s.verification)}</td><td>${yesNo(s.gamma)}</td><td>${yesNo(s.btauth)}</td>` +
      `<td>${yesNo(!!s.balance_url)}</td><td>${esc(fmtTime(s.last_checked))}</td></tr>`).join("");
    $("services-table").innerHTML = head + `<tbody>${body}</tbody>`;
    $("services-table").querySelectorAll("tbody tr").forEach((tr) =>
      tr.addEventListener("click", () => { showDetail(Number(tr.dataset.netuid)); window.GD.activate("detail"); }));
    const counts = {};
    (D.services || []).forEach((s) => { counts[s.verification] = (counts[s.verification] || 0) + 1; });
    $("services-summary").innerHTML = Object.entries(counts).sort().map(([k, n]) => `<span class="pill">${esc(k)}: ${n}</span>`).join("") + `<span class="pill">showing ${rows.length}/${(D.services || []).length}</span>`;
  }
  searchEl.addEventListener("input", servicesTable);
  verifyEl.addEventListener("change", servicesTable);

  function showDetail(netuid) {
    const s = (D.services || []).find((x) => x.netuid === netuid);
    if (!s) return;
    $("detail-empty").hidden = true;
    const c = $("detail-content");
    c.hidden = false;
    const eps = (s.endpoints || []).map((e) =>
      `<tr><td>${esc(e.type || "-")}</td><td>${esc(e.name || "-")}</td><td class="mono">${esc(e.endpoint || "-")}</td><td class="mono">${esc(e.spec || e.models || e.pricing || "-")}</td></tr>`).join("");
    const pays = (s.payments || []).map((p) =>
      `<tr><td>${esc(p.type || "-")}</td><td>${esc(p.signature || "-")}</td><td class="mono">${esc(p.balance || "-")}</td></tr>`).join("");
    c.innerHTML =
      `<h1>${esc(s.service_name || s.subnet_name)} <span class="pill">SN${s.netuid}</span> ${verifyBadge(s.verification)}</h1>` +
      `<div class="card"><div class="kv">` +
      `<div class="k">service hotkey</div><div class="v">${esc(s.service_hotkey)}</div>` +
      `<div class="k">manifest url</div><div class="v">${esc(s.manifest_url)}</div>` +
      `<div class="k">publisher on-chain match</div><div class="v">${s.publisher_onchain_match ? "yes" : "no"}</div>` +
      `<div class="k">gamma / btauth</div><div class="v">${s.gamma ? "gamma" : "—"} / ${s.btauth ? "btauth/1" : "—"}</div>` +
      `<div class="k">balance url</div><div class="v">${esc(s.balance_url || "—")}</div>` +
      `<div class="k">last checked</div><div class="v">${esc(fmtTime(s.last_checked))}</div>` +
      `<div class="k">description</div><div class="v">${esc(s.description || "—")}</div>` +
      `</div></div>` +
      (eps ? `<h2>Endpoints</h2><div class="table-wrap"><table><thead><tr><th>type</th><th>name</th><th>endpoint</th><th>spec / models / pricing</th></tr></thead><tbody>${eps}</tbody></table></div>` : "") +
      (pays ? `<h2>Payments</h2><div class="table-wrap"><table><thead><tr><th>type</th><th>signature</th><th>balance</th></tr></thead><tbody>${pays}</tbody></table></div>` : "") +
      `<h2>Quick commands</h2><pre class="code">gammadesk show ${s.netuid}\ngammadesk balance ${s.netuid}\ngammadesk models ${s.netuid}</pre>`;
  }

  servicesTable();
})();
