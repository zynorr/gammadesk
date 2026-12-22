/* GammaDesk static console — part 2: ledger, gamma overview, quickstart. */
(function () {
  const { D, $, esc, fmtTime } = window.GD || {};
  if (!D) return;

  const reqs = (D.ledger && D.ledger.requests) || [];
  $("ledger-count").textContent = `${reqs.length} receipts`;
  if (!reqs.length) {
    $("ledger-empty").hidden = false;
  } else {
    const head = "<thead><tr><th>time</th><th>service</th><th>op</th><th>http</th><th>ms</th><th>reported cost $</th><th>payment</th><th>verification</th></tr></thead>";
    const body = reqs.map((r) =>
      `<tr><td class="mono">${esc(fmtTime(r.ts_utc))}</td><td>${esc(r.service)}</td><td>${esc(r.operation)}</td>` +
      `<td>${r.http_status ?? "—"}</td><td class="num">${r.latency_ms ?? "—"}</td><td>${esc(r.cost_usd_reported ?? "—")}</td>` +
      `<td>${esc(r.payment_status)}</td><td>${esc(r.verification)}</td></tr>`).join("");
    $("ledger-table").innerHTML = head + `<tbody>${body}</tbody>`;
  }

  const oracle = (D.snapshot && D.snapshot.tao_usd_price) || null;
  $("gamma-oracle").innerHTML = "<h2>TAO/USD oracle (cached in snapshot)</h2>" + (oracle
    ? `<div class="kv">${Object.entries(oracle).map(([k, v]) => `<div class="k">${esc(k)}</div><div class="v">${esc(v)}</div>`).join("")}</div>`
    : '<div class="empty">no oracle data in snapshot</div>');
  const snaps = (D.ledger && D.ledger.snapshots) || [];
  $("gamma-snapshots").innerHTML = "<h2>Service-reported balance snapshots</h2>" + (snaps.length
    ? `<div class="table-wrap"><table><thead><tr><th>time</th><th>service</th><th>credited $</th><th>used $</th><th>remaining $</th></tr></thead><tbody>` +
      snaps.slice(-8).reverse().map((s) => `<tr><td class="mono">${esc(fmtTime(s.ts_utc))}</td><td>${esc(s.service)}</td><td>${esc(s.credited_usd ?? "—")}</td><td>${esc(s.used_usd ?? "—")}</td><td>${esc(s.remaining_usd ?? "—")}</td></tr>`).join("") +
      `</tbody></table></div>`
    : '<div class="empty">No snapshots exported yet.</div>');

  $("quickstart-code").textContent = [
    'uv pip install -e ".[dev]"',
    "gammadesk doctor --offline",
    "gammadesk wallet select <wallet> --hotkey <hotkey>",
    "gammadesk discover                      # on-chain services registry + manifests",
    "gammadesk show desearch",
    "gammadesk balance desearch              # signed btauth/1 request (free)",
    "gammadesk models chutes                 # signed gamma catalog with USD prices",
    "gammadesk gamma quote --netuid 22 --amount-tao 0.01",
    "gammadesk gamma mint  --netuid 22 --amount-tao 0.01 --dry-run",
    "gammadesk gamma spend --netuid 22 --amount-gamma 0.5 --service desearch --dry-run",
    "gammadesk ledger && gammadesk ledger --reconcile",
    "gammadesk console export --out web/console",
  ].join("\n");
})();
