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

// Chart.js accepts arrays of lines for both the heading and the value.
function tooltipLines(chart, text, bold = false) {
  if (!chart || typeof text !== "string") return text;
  const ctx = chart.ctx;
  ctx.save();
  ctx.font = (bold ? "bold " : "") + "12px " + Chart.defaults.font.family;
  const width = chart.width - 40; // Allow for the colour key, padding and caret.
  const result = ctx.measureText(text).width > width ? wrapTick(ctx, text, width) : text;
  ctx.restore();
  return result;
}

function chartPlugins(series, opts) {
  const defaults = Chart.defaults.plugins.tooltip.callbacks;
  return {
    legend: { display: series.length > 1 },
    tooltip: { callbacks: {
      title(items) {
        return tooltipLines(items[0]?.chart, defaults.title.call(this, items), true);
      },
      label(item) {
        const text = opts?.currency
          ? item.dataset.label + " · " + dollars(item.raw, document.body.classList.contains("exact-amounts"))
          : defaults.label.call(this, item);
        return tooltipLines(item.chart, text);
      },
    } },
  };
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

// Keep all entries in source or user-selected order. Filter before paging so
// searches and column sorts include entries outside the current page.
function rankingControl(container, target, label, searchText, render) {
  const limit = Number(target.dataset.limit);
  const pageSize = 25;
  const controls = document.createElement("div");
  controls.className = "ranking-footer";
  controls.innerHTML = [
    '<span role="status" aria-live="polite"></span>',
    '<input type="search" placeholder="Search all entries">',
    '<div class="ranking-pages">',
    '<button type="button">Previous</button>',
    '<label>Page <input type="number" inputmode="numeric" min="1"> of <span></span></label>',
    '<button type="button">Next</button></div>',
    '<button type="button" class="ranking-toggle"></button>',
  ].join("");
  const [status, search, pages, toggle] = controls.children;
  const [prev, pageLabel, next] = pages.children;
  const page = pageLabel.querySelector("input");
  search.setAttribute("aria-label", "Search " + label);
  controls.querySelectorAll("input,button").forEach(el => el.setAttribute("aria-controls", target.id));
  container.after(controls);

  let entries = [];
  let matches = [];
  let index = 0;
  let expanded = false;
  let texts;
  // Search the text readers see, including labels with repeated source spaces
  // and amounts pasted with or without thousands separators.
  const normalize = s => s.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "")
    .replace(/\s+/g, " ").replace(/[−-]\$?(?=\d)/g, "-")
    .replace(/(\d),(?=\d{3}\b)/g, "$1").trim();

  function show(requested) {
    const total = entries.length;
    const count = matches.length;
    const last = Math.max(1, Math.ceil(count / pageSize));
    index = Math.max(1, Math.min(Math.floor(requested) || 1, last));
    const first = (index - 1) * pageSize;
    const rows = matches.slice(first, first + (expanded ? pageSize : limit));
    controls.hidden = total <= limit;
    search.hidden = !expanded;
    pages.hidden = !expanded || last <= 1;
    prev.disabled = index <= 1;
    next.disabled = index >= last;
    page.value = index;
    page.max = last;
    pageLabel.querySelector("span").textContent = num(last);
    toggle.textContent = expanded ? "Show first " + limit : "Show all " + num(total);
    toggle.setAttribute("aria-expanded", String(expanded));
    toggle.setAttribute("aria-label", toggle.textContent + " · " + label);
    status.textContent = !count ? "No matching entries" :
      "Showing " + (expanded ? num(first + 1) + "–" : "") + num(first + rows.length) +
      " of " + num(count) + (count < total ? " matches" : "");
    render(rows, status.textContent);
  }

  function filter() {
    const term = normalize(search.value);
    if (term) {
      texts ??= entries.map(row => normalize(searchText(row)));
      matches = entries.filter((_, i) => texts[i].includes(term));
    } else {
      matches = entries;
    }
    show(1);
  }

  search.addEventListener("input", filter);
  prev.addEventListener("click", () => show(index - 1));
  next.addEventListener("click", () => show(index + 1));
  page.addEventListener("change", () => show(Number(page.value)));
  page.addEventListener("keydown", event => {
    if (event.key === "Enter") show(Number(page.value));
  });
  function collapse() {
    expanded = false;
    search.value = "";
    container.after(controls);
  }
  toggle.addEventListener("click", () => {
    if (expanded) collapse();
    else {
      expanded = true;
      container.before(controls);
    }
    filter();
    toggle.focus({ preventScroll: true });
    controls.scrollIntoView({ block: expanded ? "start" : "nearest" });
  });
  return (rows, reset = false) => {
    if (reset) collapse();
    entries = rows;
    texts = null;
    filter();
  };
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
  let layoutBars;
  let visible = labels.slice(0, limit).map((_, i) => i);
  if (horizontal) {
    const drawing = ctx.getContext("2d");
    let lines = [];
    ticks.autoSkip = false;
    ticks.callback = value => lines[value];
    // Hidden tabs, orientation changes and searches all change the space
    // available to the visible rows. Reflow just this page of categories.
    layoutBars = width => {
      if (!width) return;
      const maxWidth = Math.max(100, Math.min(260, width * 0.36));
      drawing.save();
      drawing.font = "12px " + Chart.defaults.font.family;
      lines = visible.map(i => wrapTick(drawing, labels[i], maxWidth));
      drawing.restore();
      const rowHeight = 16 * Math.max(1, ...lines.map(label => label.length)) + 8;
      ctx.parentElement.style.minHeight = (56 + visible.length * rowHeight) + "px";
    };
    layoutBars(ctx.parentElement.clientWidth || window.innerWidth);
  } else if (series.length > 4) {
    ctx.parentElement.classList.add("tall");
  }
  const chart = new Chart(ctx, {
    type: "bar",
    plugins: opts?.showValues ? [barValues(opts.currency)] : [],
    data: {
      labels: labels.slice(0, limit),
      datasets: series.map((s) => ({
        label: s.label,
        data: s.data.slice(0, limit),
        backgroundColor: s.color || "#599ce7",
        stack: opts && opts.stacked ? "s" : undefined,
      })),
    },
    options: {
      indexAxis: opts && opts.horizontal ? "y" : "x",
      // Moving bars would briefly draw their value labels on top of one another.
      ...(horizontal ? {
        animation: false,
        onResize: (_, size) => layoutBars(size.width),
      } : {}),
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
  const update = rankingControl(ctx.parentElement, ctx, title, i => String(labels[i]), (indices, status) => {
    visible = indices;
    chart.data.labels = indices.map(i => labels[i]);
    chart.data.datasets.forEach((dataset, k) => {
      dataset.data = indices.map(i => series[k].data[i]);
    });
    ctx.setAttribute("aria-label", title + " · " + status);
    ctx.parentElement.hidden = !indices.length;
    layoutBars(chart.width || ctx.parentElement.clientWidth);
    chart.resize();
    chart.update("none");
  });
  update(labels.map((_, i) => i));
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

const naturalOrder = new Intl.Collator("en", { numeric: true, sensitivity: "base" });

function sortKey(row, col) {
  if (Array.isArray(row)) return row[col];
  const cell = row.cells[col];
  if (cell.dataset.sortValue) return Number(cell.dataset.sortValue);
  const amount = cell.querySelector("data[value]");
  return amount ? Number(amount.value) : cell.textContent.trim();
}

function orderedRows(table, source) {
  const col = Number(table.dataset.sortCol);
  if (Number.isNaN(col)) return source;
  const dir = table.dataset.sortDir === "desc" ? -1 : 1;
  const keyed = source.map(row => {
    const key = sortKey(row, col);
    const empty = key == null || key === "" || key === "—" || key === "-";
    // Treat a whole column as identifiers if any value is a code such as 21b.
    // Compact dollar cells already carry their exact amounts in data[value].
    const text = String(key).replace(/−/g, "-");
    const number = typeof key === "number" ? key :
      /^[+-]?\$?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?%?$/.test(text)
        ? Number(text.replace(/[$,%]/g, "")) : NaN;
    return { row, key, empty, number };
  });
  const numeric = keyed.every(item => item.empty || Number.isFinite(item.number));
  // Stable ties always follow the original ranking, independent of prior sorts.
  keyed.sort((a, b) => {
    if (a.empty || b.empty) return Number(a.empty) - Number(b.empty);
    return dir * (numeric ? a.number - b.number : naturalOrder.compare(a.key, b.key));
  });
  return keyed.map(item => item.row);
}

// Large rankings arrive as compact arrays before DOMContentLoaded. Payroll
// also replaces the full set whenever the reporting unit changes.
const rankingSources = new WeakMap();
function replaceRankingRows(table, rows) {
  const state = rankingSources.get(table) || {};
  state.rows = rows;
  rankingSources.set(table, state);
  state.refresh?.(true);
}

function displayRow(row) {
  if (!Array.isArray(row)) return row;
  const tr = document.createElement("tr");
  for (const value of row) {
    const td = tr.insertCell();
    // Numeric fields in the payroll lookup are raw dollars. Label/count lists
    // arrive preformatted so identifiers and leading zeroes remain intact.
    td.textContent = typeof value === "number" ? dollars(value) : value ?? "—";
  }
  return tr;
}

function searchableRow(row) {
  if (Array.isArray(row)) {
    // As in displayRow, numeric fields are payroll dollars. Keep trailing
    // cents without constructing a locale formatter for every payment.
    return row.map(value => typeof value === "number"
      ? (value < 0 ? "−$" : "$") + Math.abs(value).toFixed(2)
      : value).join(" ");
  }
  // Index both formats so toggling exact amounts never leaves a stale index.
  return Array.from(row.cells, cell => {
    const amount = cell.querySelector("data[value]");
    return amount ? dollars(Number(amount.value)) + " " + amount.title : cell.textContent;
  }).join(" ");
}

function bindRows(table, viewport) {
  const body = table.tBodies[0];
  if (!table.dataset.limit) {
    let source = Array.from(body.rows);
    const sort = () => {
      const rows = Array.from(body.rows);
      const sorted = orderedRows(table, source);
      if (sorted.some((row, i) => rows[i] !== row)) body.replaceChildren(...sorted);
    };
    // The food filters replace the rows. Keep their new source order for ties,
    // ignoring the observer callback from our own sort.
    new MutationObserver(() => {
      if (source.length === body.rows.length && source.every(row => row.parentNode === body)) return;
      source = Array.from(body.rows);
      sort();
    }).observe(body, { childList: true });
    return sort;
  }
  const label = Array.from(table.tHead.rows[0].cells, cell => cell.textContent).join(", ");
  const update = rankingControl(viewport, table, label, searchableRow, rows => {
    body.replaceChildren(...rows.map(displayRow));
  });
  const state = rankingSources.get(table) || { rows: Array.from(body.rows) };
  rankingSources.set(table, state);
  state.refresh = reset => update(orderedRows(table, state.rows), reset);
  state.refresh();
  return state.refresh;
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
    if (table.dataset.limit && !table.id) table.id = "ranking-" + index;
    const refresh = bindRows(table, viewport);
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
      table.querySelectorAll("thead th").forEach((header, i) => {
        const active = i === col;
        const ascending = table.dataset.sortDir === "asc";
        header.classList.toggle("sort-asc", active && ascending);
        header.classList.toggle("sort-desc", active && !ascending);
        header.setAttribute("aria-sort", active ? (ascending ? "ascending" : "descending") : "none");
      });
      refresh();
    });
  });
}

document.addEventListener("DOMContentLoaded", () => {
  bindTabs();
  bindSortableTables();
});
