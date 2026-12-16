"""Smoke-test the local Pages site with Playwright and Chromium.

Run from any folder with python3 scripts/check_site.py after installing Playwright
and its Chromium browser. PLAYWRIGHT_CHROMIUM_EXECUTABLE can select a local binary.
The HTML loads Chart.js from the same CDN used by the published site.
"""

from collections import Counter
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"
PAGES = [
    "earnings",
    "fire",
    "crime",
    "311",
    "vision-zero",
    "building-permits",
    "food-safety",
    "public-works",
]


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
        else:
            super().do_GET()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def check_sort(panel, label):
    """Exercise the first populated table with a comparable numeric column."""
    tables = panel.locator("table[data-sortable='1']")
    for table in tables.all():
        col = table.evaluate(r"""table => {
            const cells = [...table.tBodies[0].rows];
            return [...table.tHead.rows[0].cells].findIndex((_, i) => {
              const values = cells.map(row => row.cells[i]?.textContent.trim() || "");
              return values.every(v => /^-?[0-9][0-9,]*(\.[0-9]+)?%?$/.test(v))
                && new Set(values).size > 1;
            });
        }""")
        if col < 0:
            continue
        header = table.locator("thead th").nth(col)

        def numbers():
            values = table.locator(f"tbody td:nth-child({col + 1})").all_text_contents()
            return [float(v.strip().replace(",", "").rstrip("%")) for v in values]

        initial = numbers()
        header.click()
        require(
            header.get_attribute("aria-sort") == "ascending"
            and numbers() == sorted(initial),
            f"{label} click sort failed in column {col}",
        )
        header.press("Enter")
        require(
            header.get_attribute("aria-sort") == "descending"
            and numbers() == sorted(initial, reverse=True),
            f"{label} keyboard sort failed in column {col}",
        )
        return True
    return False


def check_layout(page, label):
    # The tab click schedules chart resizing on the next animation frame.
    page.evaluate(
        "() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => done(true))))"
    )
    width, content = page.evaluate("[innerWidth, document.documentElement.scrollWidth]")
    require(content <= width, f"{label} overflows viewport by {content - width}px")


def check_charts(panel, label):
    return panel.locator("canvas").evaluate_all(
        """(canvases, label) => canvases.map(canvas => {
        const chart = window.Chart?.getChart(canvas);
        const { width, height } = canvas.getBoundingClientRect();
        const error = message => { throw Error(label + " " + canvas.id + ": " + message); };
        if (!chart) error("Chart.js did not initialize");
        if (!canvas.id || !width || !height || !chart.width || !chart.height) error("empty canvas");
        const { labels, datasets } = chart.data;
        if (!labels?.length || !datasets.length) error("missing data");
        if (chart.chartArea.width < 60 || chart.chartArea.height < 55) error("plot area too small");
        if (chart.options.indexAxis === 'y') {
            const axis = chart.scales.y;
            const ctx = chart.ctx;
            ctx.save();
            ctx.font = "12px " + Chart.defaults.font.family;
            for (const tick of axis.ticks) {
                for (const line of [tick.label].flat()) {
                    if (ctx.measureText(line).width > axis.width) error("label clipped: " + line);
                }
            }
            ctx.restore();
        }
        if (canvas.dataset.currency === "USD") {
            const axis = chart.scales[chart.options.indexAxis === "y" ? "x" : "y"];
            if (!axis.ticks.length || axis.ticks.some(t => t.label !== dollars(t.value, false, true))) {
                error("unformatted currency axis");
            }
        }
        for (const series of datasets) {
            if (series.data.length !== labels.length) error("labels and series differ in length");
            if (!series.data.some(Number.isFinite) || series.data.some(v => v !== null && !Number.isFinite(v))) {
                error("invalid series " + series.label);
            }
        }
        return canvas.id;
    })""",
        label,
    )


def check_rankings(page, panel, label):
    """Compare previews with the first ten full entries, including every series."""
    toggles = panel.locator(".ranking-footer button:visible").all()
    if not toggles:
        return 0

    def entries(button):
        return button.evaluate("""button => {
            const target = document.getElementById(button.getAttribute("aria-controls"));
            if (target.tagName === "TABLE") {
                return [...target.tBodies[0].rows].filter(r => r.offsetHeight)
                    .map(row => [...row.cells].map(c => c.textContent));
            }
            const chart = Chart.getChart(target);
            return chart.data.labels.map((name, i) =>
                [name, ...chart.data.datasets.map(s => s.data[i])]);
        }""")

    for button in toggles:
        where = f"{label} {button.get_attribute('aria-controls')}"
        preview = entries(button)
        require(
            len(preview) == 10 and button.get_attribute("aria-expanded") == "false",
            f"{where} should start with ten entries",
        )
        button.press("Enter")
        full = entries(button)
        require(
            len(full) > 10
            and full[:10] == preview
            and button.get_attribute("aria-expanded") == "true"
            and button.inner_text() == "Show first 10",
            f"{where} expansion lost or reordered entries",
        )
    check_layout(page, label + " expanded")
    check_charts(panel, label + " expanded")
    if panel.locator("#cFamily").count():
        check_amounts(page, "public-works", "overview")
    if panel.locator("#zipRate").count():
        # Keep both ZIP charts in volume order, even for the failure rate.
        page.evaluate("""() => {
            const rows = [...document.querySelectorAll("#zipRows tr")];
            for (const [id, col] of [["zipVolume", 2], ["zipRate", 4]]) {
                const {labels, datasets} = Chart.getChart(id).data;
                if (rows.length !== labels.length || rows.some((row, i) =>
                    labels[i] !== row.cells[0].textContent ||
                    datasets[0].data[i] !== Number(row.cells[col].textContent.replace(/[,%]/g, "")))) {
                    throw Error(id + " does not match the expanded ZIP table");
                }
            }
        }""")
    for button in toggles:
        full = entries(button)
        button.press("Space")
        require(
            entries(button) == full[:10]
            and button.inner_text() == f"Show all {len(full)}",
            f"{label} collapse did not restore the preview",
        )
    return len(toggles)


def check_currency_modes(page, label):
    """Check every amount against its raw value, including charts on inactive tabs."""
    if not page.locator("canvas[data-currency]").count():
        return
    for exact in (False, True):
        page.evaluate(
            """exact => {
            const amounts = document.querySelectorAll(".tab-panel data[value]");
            if (!amounts.length) throw Error("Missing monetary summary");
            for (const amount of amounts) {
                const raw = Number(amount.value);
                if (amount.textContent !== dollars(raw, exact) || amount.title !== dollars(raw, true)) {
                    throw Error("Inconsistent amount for " + raw + ": " + amount.textContent);
                }
            }
            for (const canvas of document.querySelectorAll("canvas[data-currency]")) {
                const chart = Chart.getChart(canvas);
                const tooltip = chart.options.plugins.tooltip.callbacks.label;
                for (const dataset of chart.data.datasets) {
                    for (const raw of dataset.data) {
                        const text = tooltip({dataset, raw});
                        if (!text.endsWith(" · " + dollars(raw, exact))) {
                            throw Error(canvas.id + " tooltip mismatch for " + raw);
                        }
                    }
                }
            }
        }""",
            exact,
        )
        check_layout(page, label)
        target = "Show compact amounts" if exact else "Show exact amounts"
        page.get_by_role("button", name=target).click()


def check_amounts(page, slug, key):
    if slug == "public-works" and key == "overview":
        # A one-ticket bar is narrower than a pixel. Verify readable values on
        # each bar in both currency modes, including values too small to hover.
        page.wait_for_function(
            "() => ['cFamily', 'cFines'].every(id => Chart.getChart(id)?.chartArea.width > 0)"
        )
        for exact in (False, True):
            page.evaluate(
                """exact => {
                for (const id of ["cFamily", "cFines"]) {
                    const chart = Chart.getChart(id);
                    chart.stop();
                    chart.update("none");
                    const {ctx, chartArea: area} = chart;
                    const original = ctx.fillText;
                    const labels = [];
                    ctx.fillText = function (text, x, y, ...args) {
                        if (y > area.top && y < area.bottom && x >= area.left) {
                            if (x + this.measureText(text).width > area.right + 1)
                                throw Error(id + " clipped value " + text);
                            labels.push(text);
                        }
                        return original.call(this, text, x, y, ...args);
                    };
                    try { chart.draw(); } finally { ctx.fillText = original; }
                    const expected = chart.data.datasets[0].data.map(
                        n => id === "cFines" ? dollars(n, exact) : num(n));
                    if (JSON.stringify(labels) !== JSON.stringify(expected))
                        throw Error(id + " missing or incorrect bar values " + JSON.stringify(labels));
                }
            }""",
                exact,
            )
            page.locator(".amount-toggle").click()
    if slug == "earnings" and key == "summary":

        def first_tooltip():
            return page.evaluate("""() => {
                const chart = Chart.getChart("payroll");
                const dataset = chart.data.datasets[0];
                return chart.options.plugins.tooltip.callbacks.label({dataset, raw:dataset.data[0]});
            }""")

        require(first_tooltip().endswith("$1.55B"), "Compact payroll tooltip failed")
        cell = page.locator('#summary data[value="1551892383.46"]')
        require(cell.inner_text() == "$1.55B", "2015 gross should be in billions")
        require(
            cell.get_attribute("title") == "$1,551,892,383.46", "Missing exact amount"
        )
        page.get_by_role("button", name="Show exact amounts").click()
        require(cell.inner_text() == "$1,551,892,383.46", "Exact amount changed")
        require(
            page.locator("#summary .stat-val").first.inner_text()
            == "$2,455,548,218.85",
            "The summary and table must use the same dollar display",
        )
        require(
            first_tooltip().endswith("$1,551,892,383.46"),
            "Exact payroll tooltip failed",
        )
        check_layout(page, "full dollar amounts")
        page.get_by_role("button", name="Show compact amounts").click()
        require(cell.inner_text() == "$1.55B", "Compact display was not restored")
        # The 2020 and 2023 totals both display as $2.21B in 2024 dollars.
        column = page.locator("#summary thead th").last
        for reverse in (False, True):
            column.click()
            values = page.locator("#summary td:last-child data").evaluate_all(
                "cells => cells.map(cell => Number(cell.value))"
            )
            require(
                len(values) == 11 and values == sorted(values, reverse=reverse),
                "Table should sort by unrounded amounts",
            )
    if slug == "building-permits" and key == "values-detail":
        page.locator("#values-detail th").last.click()
        amounts = page.locator("#values-detail td:last-child").all_inner_texts()
        require(
            amounts[:2] == ["−$1.00M", "−$900,000.00"],
            "Incorrect negative amount order",
        )


def check_filters(page, slug, key):
    if slug == "food-safety" and key == "places":
        # Exercise all 4 time windows × 14 category choices, including the aggregate.
        seen = page.evaluate("""() => {
          const time=document.querySelector('#placeYear'), category=document.querySelector('#placeCategory');
          let checked=0;
          for (const year of time.options) {
            time.value=year.value;
            time.dispatchEvent(new Event('change'));
            for (const item of category.options) {
              category.value=item.value;
              category.dispatchEvent(new Event('change'));
              const w=S.place_windows[time.value];
              const expected=category.value ? w.by_category[category.value] : w;
              for (const [id, field] of [['activeCount','active_with_outcomes'],['passCount','always_pass_n'],['repeatCount','repeat_n']]) {
                if (document.getElementById(id).textContent !== expected[field].toLocaleString('en-US')) {
                  throw Error('Unexpected food result for ' + year.text + ' ' + item.text);
                }
              }
              checked++;
            }
          }
          return checked;
        }""")
        require(seen == 56, "Food filter options differ from the audited snapshot")
    elif slug == "earnings" and key == "earners":
        toggle = page.locator("#earners .ranking-footer button")
        short_unit = page.evaluate("""() => Object.keys(earningsLookup)
            .find(name => earningsLookup[name].length < 10)""")
        page.select_option("#unit", short_unit)
        require(
            not toggle.is_visible(), "Short payroll lookup still has an expand button"
        )
        page.select_option("#unit", "Citywide")
        require(toggle.inner_text() == "Show all 20", "Payroll count did not refresh")
        seen = page.evaluate("""() => {
          const unit=document.getElementById('unit');
          for (const option of unit.options) {
            unit.value=option.value;
            unit.dispatchEvent(new Event('change'));
            const rows=document.querySelector('#earners tbody').rows;
            const expected=window.earningsLookup[unit.value];
            if (rows.length!==expected.length ||
                [...rows].some((r,i)=>r.cells[0].textContent!==expected[i].n ||
                                r.cells[3].textContent!==dollars(expected[i].tot))) {
              throw Error('Incorrect payroll display for ' + unit.value);
            }
          }
          return unit.options.length;
        }""")
        require(
            page.evaluate("dollars(window.earningsLookup.Citywide[0].tot)")
            == "$498,144.66",
            "Payroll cents lost",
        )
        require(seen == 230, "Earnings unit count differs from the audited snapshot")
        page.locator("#earners th").nth(3).click()
        page.select_option("#unit", "Citywide")
        page.wait_for_function("""() => [...document.querySelectorAll('#earners tbody tr')].every(
          (r,i,rows) => !i || parseSortValue(rows[i-1].cells[3].textContent,true).n <=
          parseSortValue(r.cells[3].textContent,true).n)""")
        visible = page.locator("#earners tbody tr:visible")
        require(
            visible.count() == 10
            and visible.first.locator("td").nth(3).inner_text()
            == page.evaluate("dollars(earningsLookup.Citywide.at(-1).tot)"),
            "Payroll sort must include rows outside the preview",
        )
    elif slug == "earnings" and key in {"departments", "changes", "overtime"}:
        panel = page.locator(".tab-panel.active")
        search = panel.locator("input.search-group")
        table = panel.locator("table[data-limit]").first
        rows = table.locator("tbody tr:visible")
        last = table.locator("tbody tr").last.locator("td").first.inner_text()
        for term, expected in [
            ("boston police", "Boston Police Department"),
            (last, last),
        ]:
            search.fill(term)
            require(
                rows.count() == 1
                and rows.first.locator("td").first.inner_text() == expected,
                f"{key} search failed for {term}",
            )
        search.fill("")
        require(rows.count() == 10, f"{key} search did not restore the preview")


def check_viewport(browser, base, width, height):
    counts = Counter()
    page = browser.new_page(viewport={"width": width, "height": height})
    page.set_default_timeout(8000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on(
        "console", lambda msg: errors.append(msg.text) if msg.type == "error" else None
    )
    page.on("requestfailed", lambda req: errors.append(f"{req.url} {req.failure}"))
    expected = {base + slug + "/" for slug in PAGES}
    notes = []
    for slug in [""] + PAGES:
        label = f"{width}px /{slug}"
        url = base + (slug + "/" if slug else "")
        response = page.goto(url, wait_until="load", timeout=30000)
        require(
            response.ok and page.locator("h1").is_visible(), f"{label} could not load"
        )
        require(not errors, f"{label} {errors}")
        counts["pages"] += 1
        links = page.locator(".nav a" if slug else ".home-card").evaluate_all(
            "links => links.map(a => a.href)"
        )
        targets = expected | {base} if slug else expected
        require(
            set(links) == targets and len(links) == len(targets),
            f"{label} navigation mismatch {set(links) ^ targets}",
        )
        counts["links"] += len(links)
        check_layout(page, label)
        if not slug:
            notes = page.locator(".quality-links a").evaluate_all(
                "links => links.map(a => a.href)"
            )
            require(
                len(notes) == len(expected)
                and {link.partition("#tab=")[0] for link in notes} == expected,
                "Expected a data quality link for each briefing",
            )
            require(
                page.locator(".home-card data").first.inner_text() == "$2.46B",
                "Index dollar display changed",
            )
            continue
        check_currency_modes(page, label)
        tabs = page.locator(".tab-btn").all()
        require(
            len(tabs) == page.locator(".tab-panel").count() > 0,
            f"{label} panels and tabs differ",
        )
        sorted_once = False
        visited = set()
        charts = []
        for tab in tabs:
            key = tab.get_attribute("data-tab")
            where = f"{label} #{key}"
            tab.click()
            active = page.locator(".tab-panel.active")
            require(
                active.count() == 1
                and active.is_visible()
                and active.get_attribute("id") == key,
                f"{where} not activated",
            )
            check_amounts(page, slug, key)
            counts["rankings"] += check_rankings(page, active, where)
            check_filters(page, slug, key)
            check_layout(page, where)
            charts.extend(check_charts(active, where))
            if not sorted_once:
                sorted_once = check_sort(active, where)
            require(not errors, f"{where} {errors}")
            visited.add(key)
        require(len(visited) == len(tabs), f"{label} duplicate tab targets")
        require(sorted_once, f"{label} no sortable numeric table found")
        require(
            len(charts) == len(set(charts)) == page.locator("canvas").count() > 0,
            f"{label} missing or duplicate chart IDs",
        )
        counts["tabs"] += len(tabs)
        counts["charts"] += len(charts)
        counts["sorts"] += 2
    require(counts["rankings"] == 38, f"Unexpected ranking count {counts['rankings']}")
    for link in notes:
        response = page.goto(link, wait_until="load", timeout=30000)
        require(response.ok and not errors, f"Could not open {link} {errors}")
        target = link.partition("#tab=")[2]
        active = page.locator(".tab-panel.active")
        require(
            active.is_visible() and active.get_attribute("id") == target,
            f"Wrong panel for {link}",
        )
        check_layout(page, link)
        check_charts(active, link)
        counts["quality_links"] += 1
    page.close()
    print(f"{width}×{height} passed", dict(counts), flush=True)
    return counts


def main():
    with ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(Handler, directory=str(DOCS))
    ) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}/"
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=os.getenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
                )
                try:
                    totals = Counter()
                    for width, height in [(1440, 900), (390, 844), (320, 760)]:
                        totals.update(check_viewport(browser, base, width, height))
                    print("All desktop and mobile checks passed", dict(totals))
                finally:
                    browser.close()
        finally:
            server.shutdown()
            worker.join()


if __name__ == "__main__":
    main()
