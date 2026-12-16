// Chart series always contain dollars. Scale only the display, never the values.
function dollars(value, exact = false, axis = false) {
  if (value == null) return "—";
  const sign = value < 0 ? "−" : "";
  const n = Math.abs(value);
  const scale = exact ? 1 : n >= 1e9 ? 1e9 : n >= 1e6 ? 1e6 : 1;
  const suffix = scale === 1e9 ? "B" : scale === 1e6 ? "M" : "";
  const digits = axis && !suffix && Number.isInteger(n) ? 0 : 2;
  return sign + "$" + (n / scale).toLocaleString("en-US", {
    minimumFractionDigits: digits, maximumFractionDigits: digits,
  }) + suffix;
}

function chartPlugins(series, opts) {
  const plugins = { legend: { display: series.length > 1 } };
  if (opts?.currency) {
    plugins.tooltip = { callbacks: {
      label: item => item.dataset.label + " · " +
        dollars(item.raw, document.body.classList.contains("exact-amounts")),
    } };
  }
  return plugins;
}

function valueTicks(opts) {
  return opts?.currency ? { callback: n => dollars(n, false, true) } : {};
}

function num(n) {
  if (n == null) return "—";
  return Number(n).toLocaleString("en-US");
}
function pct(n) {
  if (n == null) return "—";
  return n.toFixed(1) + "%";
}

Chart.defaults.color = "#aaa";
Chart.defaults.borderColor = "#333";
Chart.defaults.font.family = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif";

function lineChart(id, labels, series, opts) {
  const ctx = document.getElementById(id);
  if (!ctx) return;
  new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: series.map((s) => ({
        label: s.label,
        data: s.data,
        borderColor: s.color || "#599ce7",
        backgroundColor: "transparent",
        tension: 0.15,
        pointRadius: 2,
      })),
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: chartPlugins(series, opts),
      scales: {
        y: { beginAtZero: !!opts?.zero, ticks: valueTicks(opts) },
      },
    },
  });
}

// Use the canvas font metrics to keep long axis labels within the plot on phones.
// The underlying category labels stay intact for accessible data and tooltips.
function wrapTick(ctx, label, width) {
  const lines = [];
  let line = "";
  // Wrap compound labels such as DORCHESTER/MATTAPAN without changing their text.
  for (const part of String(label).split(/(?=\s)|(?<=[/-])/)) {
    const next = line + part;
    if (line && ctx.measureText(next).width > width) {
      lines.push(line);
      line = part.trimStart();
    } else {
      line = next;
    }
  }
  lines.push(line);
  return lines;
}

// Keep the disclosure outside the scrolling table or resizable canvas box.
function rankingControl(container, target, label, render) {
  const limit = Number(target.dataset.limit);
  const footer = document.createElement("div");
  footer.className = "ranking-footer";
  const status = document.createElement("span");
  status.setAttribute("aria-live", "polite");
  const button = document.createElement("button");
  button.type = "button";
  button.setAttribute("aria-controls", target.id);
  footer.append(status, button);
  container.after(footer);

  let total = 0;
  let expanded = false;
  function update(count) {
    if (count !== total) expanded = false;
    total = count;
    const visible = expanded ? total : Math.min(limit, total);
    footer.hidden = total <= limit;
    status.textContent = "Showing " + visible + " of " + total;
    button.textContent = expanded ? "Show first " + limit : "Show all " + total;
    button.setAttribute("aria-expanded", String(expanded));
    button.setAttribute("aria-label", button.textContent + " · " + label);
    render(visible);
  }
  button.addEventListener("click", () => {
    expanded = !expanded;
    update(total);
    if (!expanded) button.scrollIntoView({ block: "end" });
  });
  return update;
}

// Keep small categories readable without inflating bars that are under one pixel.
function barValues(currency) {
  return {
    id: "barValues",
    afterDatasetsDraw(chart) {
      const { ctx, chartArea: area } = chart;
      const exact = document.body.classList.contains("exact-amounts");
      ctx.save();
      ctx.font = "600 12px " + Chart.defaults.font.family;
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      chart.getDatasetMeta(0).data.forEach((bar, i) => {
        const raw = chart.data.datasets[0].data[i];
        const text = currency ? dollars(raw, exact) : num(raw);
        const width = ctx.measureText(text).width;
        const inside = bar.x + width + 8 > area.right;
        const x = inside ? Math.max(area.left + 2, bar.x - width - 5) : bar.x + 5;
        ctx.fillStyle = inside ? "#102134" : "#e1e6ed";
        ctx.fillText(text, x, bar.y);
      });
      ctx.restore();
    },
  };
}

function barChart(id, labels, series, opts) {
  const ctx = document.getElementById(id);
  if (!ctx) return;
  const horizontal = !!opts?.horizontal;
  const limit = Number(ctx.dataset.limit) || labels.length;
  const ticks = {};
  let setHeight;
  if (horizontal) {
    const drawing = ctx.getContext("2d");
    drawing.save();
    drawing.font = "12px " + Chart.defaults.font.family;
    const width = Math.max(100, Math.min(260, window.innerWidth * 0.33));
    const lines = labels.map(label => wrapTick(drawing, label, width));
    drawing.restore();
    ticks.autoSkip = false;
    ticks.callback = value => lines[value];
    setHeight = count => {
      const rowHeight = 16 * Math.max(...lines.slice(0, count).map(label => label.length)) + 8;
      ctx.parentElement.style.minHeight = (56 + count * rowHeight) + "px";
    };
    setHeight(Math.min(limit, labels.length));
  } else if (series.length > 4) {
    ctx.parentElement.classList.add("tall");
  }
  const chart = new Chart(ctx, {
    type: "bar",
    plugins: opts?.showValues ? [barValues(opts.currency)] : [],
    data: {
      labels,
      datasets: series.map((s) => ({
        label: s.label,
        data: s.data,
        backgroundColor: s.color || "#599ce7",
        stack: opts && opts.stacked ? "s" : undefined,
      })),
    },
    options: {
      indexAxis: opts && opts.horizontal ? "y" : "x",
      // Moving bars would briefly draw their value labels on top of one another.
      ...(horizontal ? { animation: false } : {}),
      responsive: true,
      maintainAspectRatio: false,
      plugins: chartPlugins(series, opts),
      scales: {
        x: { stacked: !!opts?.stacked, beginAtZero: true, ticks: horizontal ? valueTicks(opts) : {} },
        y: { stacked: !!opts?.stacked, beginAtZero: true, ticks: horizontal ? ticks : valueTicks(opts), max: opts?.max },
      },
    },
  });
  if (!horizontal || labels.length <= limit) return;
  const title = ctx.getAttribute("aria-label");
  const update = rankingControl(ctx.parentElement, ctx, title, count => {
    // Always start from the full source arrays so repeated toggles lose nothing.
    chart.data.labels = labels.slice(0, count);
    chart.data.datasets.forEach((dataset, i) => {
      dataset.data = series[i].data.slice(0, count);
    });
    ctx.setAttribute("aria-label", title + " · " + count + " of " + labels.length);
    setHeight(count);
    chart.resize();
    chart.update("none");
  });
  update(labels.length);
}

function pieChart(id, slices) {
  const ctx = document.getElementById(id);
  if (!ctx) return;
  new Chart(ctx, {
    type: "doughnut",
    data: {
      labels: slices.map((s) => s.label),
      datasets: [{
        data: slices.map((s) => s.value),
        backgroundColor: slices.map((s) => s.color || "#599ce7"),
        borderWidth: 0,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "right" } },
    },
  });
}

function bindTabs() {
  const tabs = [...document.querySelectorAll(".tab-btn")];
  tabs.forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.dataset.tab;
      if (location.hash !== "#tab=" + id) history.replaceState(null, "", "#tab=" + id);
      tabs.forEach((b) => b.classList.toggle("active", b === btn));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === id));
      requestAnimationFrame(() => {
        document.querySelectorAll("canvas").forEach((c) => {
          const ch = typeof Chart !== "undefined" ? Chart.getChart(c) : null;
          if (ch) ch.resize();
        });
      });
    });
  });
  function openLinkedTab() {
    const tab = tabs.find(btn => location.hash === "#tab=" + btn.dataset.tab);
    if (tab) tab.click();
  }
  openLinkedTab();
  window.addEventListener("hashchange", openLinkedTab);
}

function parseSortValue(text, numericHint) {
  const raw = (text || "").replace(/\u2212/g, "-").replace(/\s+/g, " ").trim();
  if (!raw || raw === "—" || raw === "-") return { empty: true, n: 0, s: "" };
  const compact = raw.replace(/,/g, "");
  let mult = 1;
  if (/\$?-?\d/.test(compact)) {
    if (/\d(\.\d+)?\s*[bB]\b/.test(compact) || /\$[\d.]+[bB]\b/.test(compact)) mult = 1e9;
    else if (/\d(\.\d+)?\s*[mM]\b/.test(compact) || /\$[\d.]+[mM]\b/.test(compact)) mult = 1e6;
    else if (/\d(\.\d+)?\s*[kK]\b/.test(compact) || /\$[\d.]+[kK]\b/.test(compact)) mult = 1e3;
  }
  const m = compact.replace(/[$+%()]/g, "").match(/-?\d+(?:\.\d+)?/);
  const looksNum = numericHint || /^[-$0-9#]/.test(raw) || /%$/.test(raw);
  if (m && looksNum) return { empty: false, n: parseFloat(m[0]) * mult, s: raw.toLowerCase() };
  return { empty: false, n: null, s: raw.toLowerCase() };
}

function applyTableSort(table) {
  const col = Number(table.dataset.sortCol);
  const dir = table.dataset.sortDir === "desc" ? -1 : 1;
  const tbody = table.tBodies[0];
  if (!tbody || Number.isNaN(col)) return;

  table.querySelectorAll("thead th").forEach((th, i) => {
    th.classList.toggle("sort-asc", i === col && dir === 1);
    th.classList.toggle("sort-desc", i === col && dir === -1);
    th.setAttribute("aria-sort", i === col ? (dir === 1 ? "ascending" : "descending") : "none");
  });
  const th = table.querySelectorAll("thead th")[col];
  const numericHint = !!(th && th.classList.contains("num"));
  const rows = Array.from(tbody.rows).map((tr, idx) => {
    const cell = tr.cells[col];
    // Distinct amounts can have the same rounded label (e.g. $2.21B).
    const text = cell?.querySelector("data[value]")?.value ?? cell?.textContent ?? "";
    const key = parseSortValue(text, numericHint || cell?.classList.contains("num"));
    return { tr, idx, key };
  });
  const anyNum = rows.some((r) => r.key.n != null && !r.key.empty);
  rows.sort((a, b) => {
    if (a.key.empty && b.key.empty) return a.idx - b.idx;
    if (a.key.empty) return 1;
    if (b.key.empty) return -1;
    if (anyNum && a.key.n != null && b.key.n != null) {
      if (a.key.n !== b.key.n) return (a.key.n - b.key.n) * dir;
    } else {
      const c = a.key.s.localeCompare(b.key.s, "en", { numeric: true, sensitivity: "base" });
      if (c) return c * dir;
    }
    return a.idx - b.idx;
  });
  // A MutationObserver runs after the current stack. Do not enqueue mutations
  // when rows are already ordered, including after the observer's own sort.
  if (rows.some((row, index) => row.idx !== index)) {
    tbody.replaceChildren(...rows.map(row => row.tr));
  }
}

function bindTableRanking(table, viewport) {
  const tbody = table.tBodies[0];
  const label = Array.from(table.tHead.rows[0].cells, cell => cell.textContent).join(", ");
  const update = rankingControl(viewport, table, label, count => {
    // The earnings search owns row.hidden. Count only matches in the current sort order.
    let matches = 0;
    for (const row of tbody.rows) {
      row.classList.toggle("beyond-limit", !row.hidden && ++matches > count);
    }
  });
  const refresh = () => update(tbody.querySelectorAll("tr:not([hidden])").length);
  refresh();
  new MutationObserver(refresh).observe(tbody, {
    childList: true, subtree: true, attributeFilter: ["hidden"],
  });
}

function bindSortableTables() {
  if (!document.querySelector("table thead")) return;
  document.querySelectorAll(".tabs").forEach((tabs) => {
    if (tabs.nextElementSibling && tabs.nextElementSibling.classList.contains("sort-hint")) return;
    const hint = document.createElement("p");
    hint.className = "sort-hint";
    hint.textContent = "Select a column heading to sort. Select again to reverse.";
    const amounts = document.querySelectorAll(".tab-panel data[value][title]");
    if (amounts.length) {
      const toggle = document.createElement("button");
      toggle.type = "button";
      toggle.className = "amount-toggle";
      toggle.textContent = "Show exact amounts";
      const compact = Array.from(amounts, amount => amount.textContent);
      let exact = false;
      toggle.addEventListener("click", () => {
        exact = !exact;
        document.body.classList.toggle('exact-amounts', exact);
        amounts.forEach((amount, i) => {
          amount.textContent = exact ? amount.title : compact[i];
        });
        if (typeof Chart !== "undefined") {
          document.querySelectorAll("canvas[data-currency]").forEach(canvas => Chart.getChart(canvas)?.draw());
        }
        toggle.textContent = exact ? "Show compact amounts" : "Show exact amounts";
      });
      hint.append(toggle);
    }
    tabs.after(hint);
  });
  document.querySelectorAll("table").forEach((table, index) => {
    if (table.dataset.sortable === "1") return;
    const viewport = document.createElement("div");
    viewport.className = "table-scroll";
    viewport.setAttribute("role", "region");
    viewport.setAttribute("aria-label", table.caption?.textContent || "Scrollable table");
    viewport.tabIndex = 0;
    table.before(viewport);
    viewport.append(table);
    if (!table.tHead || !table.tBodies.length) return;
    table.dataset.sortable = "1";
    if (table.dataset.limit) {
      if (!table.id) table.id = "ranking-" + index;
      bindTableRanking(table, viewport);
    }
    table.querySelectorAll("thead th").forEach(th => th.tabIndex = 0);
    table.addEventListener("keydown", (event) => {
      if (event.target.matches("thead th") && ["Enter", " "].includes(event.key)) {
        event.preventDefault();
        event.target.click();
      }
    });
    table.addEventListener("click", (e) => {
      const th = e.target.closest("th");
      if (!th || !table.querySelector("thead").contains(th)) return;
      const col = Array.from(th.parentNode.children).indexOf(th);
      if (col < 0) return;
      const same = table.dataset.sortCol === String(col);
      table.dataset.sortCol = String(col);
      table.dataset.sortDir = same && table.dataset.sortDir === "asc" ? "desc" : "asc";
      applyTableSort(table);
    });
    const tbody = table.tBodies[0];
    if (tbody) {
      new MutationObserver(() => {
        if (table.dataset.sortCol != null) applyTableSort(table);
      }).observe(tbody, { childList: true });
    }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  bindTabs();
  bindSortableTables();
});
