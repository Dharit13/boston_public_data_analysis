"""Test the local or published Pages site with Playwright and Chromium.

Run python3 scripts/check_site.py after installing Playwright and Chromium.
Use --browser webkit for WebKit. PLAYWRIGHT_CHROMIUM_EXECUTABLE selects a local Chromium.
The HTML loads Chart.js from the same CDN used by the published site.
"""

import argparse
import json
from collections import Counter
from contextlib import contextmanager, nullcontext
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
import re
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

from ranking_checks import expectations

CHECK_PAGES = Path(__file__).with_name("check_rankings.js").read_text()

DOCS = Path(__file__).resolve().parents[1] / "docs"
LIVE = "https://dharit13.github.io/boston_public_data_analysis/"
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
    tables = panel.locator("table[data-sortable='1']:not([data-limit])")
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


def check_phone_tooltip(page, chart_id, series, category, value):
    """Tap the actual bar and check both text and the final tooltip bounds."""
    canvas = page.locator("#" + chart_id)
    if canvas.get_attribute("data-limit"):
        toggle = page.locator(f'.ranking-toggle[aria-controls="{chart_id}"]')
        toggle.tap()
        page.locator(f'input[type=search][aria-controls="{chart_id}"]').fill(category)
    # A search can shrink a 25-bar canvas to a single row. Wait for the
    # resize before reading the bar centre used for the touch event.
    canvas.scroll_into_view_if_needed()
    check_layout(page, chart_id)
    point = canvas.evaluate(
        """(canvas, [series, category]) => {
            const c = Chart.getChart(canvas);
            c.stop();
            c.update("none");
            const k = c.data.datasets.findIndex(s => s.label === series);
            const i = c.data.labels.map(String).indexOf(category);
            if (i < 0 || k < 0) throw Error("Missing bar in " + canvas.id);
            return c.getDatasetMeta(k).data[i].getCenterPoint();
        }""",
        [series, category],
    )
    canvas.tap(position=point)
    page.wait_for_function(
        "id => Chart.getChart(id).tooltip.opacity >= 0.99", arg=chart_id
    )
    tip = canvas.evaluate("""canvas => {
        const c = Chart.getChart(canvas), t = c.tooltip;
        const {x,y,width,height} = t.getProps(["x","y","width","height"], true);
        return {
            fits: x >= -1 && y >= -1 && x+width <= c.width+1 && y+height <= c.height+1,
            title: t.title.join(" "),
            body: t.body.flatMap(row => row.lines).join(" ")
        };
    }""")
    require(
        tip["fits"]
        and tip["title"] == category
        and tip["body"] == f"{series}: {value}",
        f"{chart_id} clipped or incorrect tooltip for {category}: {tip}",
    )


def check_mobile_charts(browser, base):
    """Long tooltip labels and resizing a visible ranking used to hide text."""
    page = browser.new_page(
        viewport={"width": 320, "height": 760},
        has_touch=True,
        is_mobile=True,
        device_scale_factor=2,
    )
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    try:
        cases = [
            (
                "fire/#tab=loss",
                "cFamily",
                "Confined / contained fire (mostly cooking)",
                "2023",
                "2,482",
            ),
            (
                "crime/#tab=overview",
                "cMix",
                "Selected offenses, assaults and threats",
                "2016",
                "12,090",
            ),
            (
                "vision-zero/#tab=streets",
                "streets_2025",
                "Dispatches",
                "Colonel Michael J. Mcdonough Way & General Lawrence J Logan Way",
                "1",
            ),
            (
                "building-permits/#tab=appeals",
                "zba_districts_2025",
                "Appeals",
                "Newmarket Industrial Commercial Neighborhood District",
                "3",
            ),
        ]
        for path, *case in cases:
            page.goto(base + path)
            check_phone_tooltip(page, *case)

        # Load in landscape first. A portrait reload masks stale line breaks.
        page.set_viewport_size({"width": 812, "height": 375})
        page.goto(base + "public-works/#tab=construction")
        page.wait_for_function("Chart.getChart('cWzCat')?.width > 600")
        page.locator('.ranking-toggle[aria-controls="cWzCat"]').tap()
        panel = page.locator(".tab-panel.active")
        before = page.evaluate("Chart.getChart('cWzCat').data.labels")
        require(len(before) == 11, "Work zones ranking did not expand")
        page.set_viewport_size({"width": 375, "height": 812})
        page.wait_for_function("Chart.getChart('cWzCat')?.width < 375")
        check_layout(page, "portrait after rotation")
        check_charts(panel, "portrait after rotation")
        require(
            page.evaluate("Chart.getChart('cWzCat').data.labels") == before,
            "Rotation changed the expanded ranking",
        )
        require(not errors, f"Mobile chart errors: {errors}")
        print("Mobile tooltip and rotation checks passed", flush=True)
    finally:
        page.close()


def check_rankings(page, panel, label, expected):
    """Compare previews with the first ten full entries, including every series."""
    toggles = panel.locator(".ranking-toggle:visible").all()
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
        key = button.get_attribute("aria-controls")
        column, ranking = expected.pop(key)
        require(
            button.inner_text() == f"Show all {len(ranking):,}", f"{where} wrong count"
        )
        button.press("Enter")
        button.evaluate(CHECK_PAGES, [column, ranking], timeout=60000)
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
        count = button.evaluate(
            "b => b.closest('.ranking-footer').querySelector('[role=status]').textContent.split(' of ').pop()"
        )
        button.press("Space")
        require(
            entries(button) == full[:10] and button.inner_text() == f"Show all {count}",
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
    if slug == "311" and key == "city":
        toggle = page.locator('#city .ranking-toggle[aria-controls="ranking-data-0"]')
        toggle.click()
        search = page.locator(
            '#city input[type=search][aria-controls="ranking-data-0"]'
        )
        search.fill("85 Seaport Blvd (Boston)")
        require(
            page.locator("#ranking-data-0 tbody td:last-child").all_text_contents()
            == ["17", "9"],
            "Search must find both source labels without combining their counts",
        )
        toggle.click()
    elif slug == "food-safety" and key == "overview":
        toggle = page.locator('#overview .ranking-toggle[aria-controls="ranking-2"]')
        toggle.click()
        search = page.locator('#overview input[type=search][aria-controls="ranking-2"]')
        for term in [
            "Equipment Food-Contact Surfaces",
            "  equipment   FOOD-CONTACT surfaces  ",
        ]:
            search.fill(term)
            require(
                page.locator("#reasonRows td:last-child").all_text_contents()
                == ["543", "37"],
                "Search must match visible spacing as well as original source spacing",
            )
        toggle.click()
    elif slug == "food-safety" and key == "places":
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
    elif slug == "earnings" and key == "departments":
        toggle = page.locator('#departments .ranking-toggle[aria-controls="ranking-2"]')
        toggle.click()
        search = page.locator(
            '#departments input[type=search][aria-controls="ranking-2"]'
        )
        for amount in ["$1.09B", "$1,094,399,696.77"]:
            search.fill(amount)
            require(
                page.locator("#departments tbody td:first-child").all_text_contents()
                == ["Education"],
                f"Search lost {amount} when changing amount format",
            )
            page.locator(".amount-toggle").click()
        toggle.click()
    elif slug == "earnings" and key == "earners":
        toggle = page.locator("#earners .ranking-toggle")
        seen = page.evaluate("""() => {
          const select = document.getElementById('unit');
          const { payments, educationUnits } = earningsLookup;
          const education = new Set(educationUnits);
          const toggle = document.querySelector("#earners .ranking-toggle");
          for (const option of select.options) {
            select.value = option.value;
            select.dispatchEvent(new Event('change'));
            const expected = payments.filter(p => select.value === 'Citywide' ||
              (select.value === 'Education' ? education.has(p.u) : p.u === select.value));
            const rows = document.querySelector('#earners tbody').rows;
            if (rows.length !== Math.min(10, expected.length) ||
                Boolean(toggle.offsetWidth) !== (expected.length > 10) ||
                toggle.textContent !== "Show all " + expected.length.toLocaleString('en-US') ||
                [...rows].some((r,i)=>r.cells[0].textContent!==expected[i].n ||
                                r.cells[3].textContent!==dollars(expected[i].tot))) {
              throw Error('Incorrect payroll display for ' + select.value);
            }
          }
          return select.options.length;
        }""")
        require(seen == 230, "Earnings unit count differs from the audited snapshot")
        page.select_option("#unit", "Citywide")
        require(
            toggle.inner_text() == "Show all 25,397"
            and page.locator("#earners tbody td").nth(3).inner_text() == "$498,144.66",
            "Incorrect citywide count or gross",
        )
        toggle.click()
        search = page.locator("#earners input[type=search]")
        for term, amount in [
            ("498144.66", "$498,144.66"),
            ("$498,144.66", "$498,144.66"),
            ("498,144.66", "$498,144.66"),
            ("$396,615.00", "$396,615.00"),
        ]:
            search.fill(term)
            require(
                page.locator("#earners tbody td:nth-child(4)").all_text_contents()
                == [amount],
                f"Payroll search did not find {term}",
            )
        for term in ["−$196.74", "-196.74"]:
            search.fill(term)
            require(
                page.locator("#earners tbody td:nth-child(6)").all_text_contents()
                == ["−$196.74"],
                f"Payroll search lost the sign in {term}",
            )
        search.fill("nonexistent xyz")
        page.select_option("#unit", "Education")
        require(toggle.inner_text() == "Show all 12,806", "Unit did not clear search")
        page.locator("#earners th").nth(3).click()
        page.select_option("#unit", "Citywide")
        visible = page.locator("#earners tbody tr:visible")
        require(
            visible.count() == 10
            and visible.first.locator("td").nth(3).inner_text()
            == page.evaluate("dollars(earningsLookup.payments.at(-1).tot)"),
            "Payroll sort must include rows outside the preview",
        )


def check_ranking_sorts(panel, slug, key):
    """The previously incorrect orders can move a row across the preview cutoff."""
    if slug == "public-works" and key == "overview":
        for table_id, col in [("ranking-4", 0), ("ranking-3", 3)]:
            table = panel.locator("#" + table_id)
            button = panel.locator(f'.ranking-toggle[aria-controls="{table_id}"]')
            table.locator("th").nth(col).click()
            button.click()
            values = table.locator(f"tbody td:nth-child({col + 1})").all_text_contents()
            if table_id == "ranking-4":
                button.locator("..").get_by_role("button", name="Next").click()
                values += table.locator("tbody td:first-child").all_text_contents()

            def natural(text):
                return [int(s) if s.isdigit() else s for s in re.split(r"(\d+)", text)]

            require(
                values == sorted(values, key=natural), f"Incorrect code order {values}"
            )
            button.click()
    elif slug == "food-safety" and key == "city":
        head = panel.locator("#zipRows").locator("..").locator("th").last
        head.click()
        head.click()
        require(
            panel.locator("#zipRows tr").nth(9).locator("td").first.inner_text()
            == "02121",
            "Rounded 45.3% changed tenth place",
        )
    elif slug == "earnings" and key == "departments":
        panel.locator("th").first.click()
        head = panel.locator("th").filter(has_text="Share")
        head.click()
        head.click()
        require(
            panel.locator("tbody tr").nth(9).locator("td").first.inner_text()
            == "Parks Department",
            "Rounded department share changed tenth place",
        )
    elif slug == "311" and key == "department":
        panel.locator("th").filter(has_text="Late share").click()
        panel.locator(".ranking-toggle:visible").click()
        codes = [
            t.split()[0]
            for t in panel.locator(
                "table[data-limit] tbody td:first-child"
            ).all_text_contents()
        ]
        require(
            codes.index("A7") < codes.index("A1"), "Rounded late shares changed order"
        )


def check_dashboard(page, label):
    """Verify the dashboard's results, disclosure controls and empty state."""
    cards = page.locator(".quality-card:visible")
    search = page.locator("#quality-search")
    coverage = page.locator("#quality-filter")
    reset = page.locator("#quality-reset")

    def visible():
        return set(cards.evaluate_all("cards => cards.map(c => c.id)"))

    require(visible() == set(PAGES), f"{label} missing analyses")
    for value, matches in [
        ("gaps", {"fire"}),
        ("overlap", {"311"}),
        ("annual", {"earnings"}),
        ("partial", set(PAGES) - {"earnings"}),
    ]:
        coverage.select_option(value)
        require(visible() == matches, f"{label} {value} coverage filter")
    search.fill("  VISION ZERO ")
    require(visible() == {"vision-zero"}, f"{label} search with filter")
    search.fill("zzz-no-possible-result")
    require(
        not visible() and "No matches" in page.locator("#quality-count").inner_text(),
        f"{label} empty result",
    )
    reset.click()
    cards.nth(len(PAGES) - 1).wait_for(state="visible")
    require(
        visible() == set(PAGES)
        and not search.input_value()
        and coverage.input_value() == "all",
        f"{label} reset",
    )
    files = json.loads((DOCS.parent / "sources.json").read_text())
    expected = {m["resource_id"] for group in files.values() for m in group.values()}
    links = []
    for card in cards.all():
        summary = card.locator("details summary")
        summary.click()
        sources = card.locator(".source-file:visible")
        require(sources.count() > 0, f"{label} empty source list")
        links.extend(sources.evaluate_all("links => links.map(a => a.href)"))
        check_layout(page, label + " expanded sources")
        summary.click()
        require(sources.count() == 0, f"{label} source list did not close")
    require(
        len(links) == len(expected)
        and all(any(rid in link for link in links) for rid in expected),
        f"{label} source links differ from manifest",
    )
    return len(links)


def check_combined(page, panel, label):
    """Compare the displayed 311 monthly series and each service with the analysis."""
    data = DOCS.parent / "311-service-requests/outputs/311_briefing_stats.json"
    combined = json.loads(data.read_text())["combined"]
    periods = combined["periods"]
    chart = panel.locator("#cCombined").evaluate("""canvas => {
        const {labels, datasets} = Chart.getChart(canvas).data;
        return [labels, datasets.map(s => [s.label, s.data])];
    }""")
    require(
        chart[1] == [[str(p["year"]), p["monthly"]] for p in periods],
        f"{label} monthly chart differs from the 311 analysis",
    )
    tables = panel.locator("table").evaluate_all(
        """tables => tables.map(t => Array.from(t.tBodies[0].rows,
            r => Array.from(r.cells, c => c.textContent)))"""
    )
    months = [
        [name, *[f"{p['monthly'][index]:,}" for p in periods]]
        for index, name in enumerate(chart[0])
    ]
    require(
        len(months) == combined["through_month"]
        and [r[:3] for r in tables[0]] == months,
        f"{label} monthly table differs",
    )
    services = [
        [s["name"], s["cutover"], *[f"{n:,}" for n in s["counts"]]]
        for s in combined["services"]
    ]
    require([r[:4] for r in tables[1]] == services, f"{label} service rows differ")
    disclosure = panel.locator("details summary")
    disclosure.click()
    descriptions = panel.locator("details dd:visible").all_text_contents()
    require(
        len(descriptions) == len(services)
        and all(
            s["legacy_label"] in text and s["new_label"] in text
            for s, text in zip(combined["services"], descriptions)
        ),
        f"{label} service definitions missing",
    )
    check_layout(page, label + " service definitions")
    disclosure.click()


def check_viewport(browser, base, width, height):
    counts = Counter()
    mobile = width < 600
    page = browser.new_page(
        viewport={"width": width, "height": height},
        has_touch=mobile,
        is_mobile=mobile,
        device_scale_factor=2 if mobile else 1,
    )
    page.set_default_timeout(8000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on(
        "console", lambda msg: errors.append(msg.text) if msg.type == "error" else None
    )
    page.on("requestfailed", lambda req: errors.append(f"{req.url} {req.failure}"))
    expected = {base + slug + "/" for slug in PAGES}
    notes = []
    for slug in ["", "quality", *PAGES]:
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
        targets = expected | {base, base + "quality/"} if slug else expected
        require(
            set(links) == targets and len(links) == len(targets),
            f"{label} navigation mismatch {set(links) ^ targets}",
        )
        counts["links"] += len(links)
        check_layout(page, label)
        if slug == "quality":
            counts["sources"] += check_dashboard(page, label)
            evidence = page.locator(".note-link").evaluate_all(
                "links => links.map(a => a.href)"
            )
            require(
                len(evidence) == len(expected)
                and {url.partition("#tab=")[0] for url in evidence} == expected
                and base + "311/#tab=combined" in evidence,
                "Missing dashboard evidence links",
            )
            notes.extend(link for link in evidence if link not in notes)
            require(not errors, f"{label} {errors}")
            continue
        if not slug:
            require(
                page.locator(".quality-overview a").evaluate("a => a.href")
                == base + "quality/",
                "Missing dashboard link",
            )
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
        rankings = expectations(slug).copy()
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
            counts["rankings"] += check_rankings(page, active, where, rankings)
            check_ranking_sorts(active, slug, key)
            check_filters(page, slug, key)
            if slug == "311" and key == "combined":
                check_combined(page, active, where)
            check_layout(page, where)
            charts.extend(check_charts(active, where))
            if not sorted_once:
                sorted_once = check_sort(active, where)
            require(not errors, f"{where} {errors}")
            visited.add(key)
        require(len(visited) == len(tabs), f"{label} duplicate tab targets")
        require(not rankings, f"Missing {slug} rankings {list(rankings)}")
        require(sorted_once, f"{label} no sortable numeric table found")
        require(
            len(charts) == len(set(charts)) == page.locator("canvas").count() > 0,
            f"{label} missing or duplicate chart IDs",
        )
        counts["tabs"] += len(tabs)
        counts["charts"] += len(charts)
        counts["tables"] += page.locator(".tab-panel table").count()
        counts["sorts"] += 2
    require(counts["rankings"] == 44, f"Unexpected ranking count {counts['rankings']}")
    for link in notes:
        response = page.goto(link, wait_until="load", timeout=30000)
        # These are repeat visits. A conditional GET can reuse the verified
        # document. Still check the active panel and the rendered chart data.
        require(
            (response.ok or response.status == 304) and not errors,
            f"Could not open {link} (HTTP {response.status}) {errors}",
        )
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


@contextmanager
def local_site():
    with ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(Handler, directory=str(DOCS))
    ) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/"
        finally:
            server.shutdown()
            worker.join()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live", action="store_true", help="Test the deployed GitHub Pages site"
    )
    parser.add_argument("--browser", choices=["chromium", "webkit"], default="chromium")
    args = parser.parse_args()
    site = nullcontext(LIVE) if args.live else local_site()
    with site as base, sync_playwright() as pw:
        print(f"Checking {base}", flush=True)
        engine = getattr(pw, args.browser)
        executable = (
            os.getenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
            if args.browser == "chromium"
            else None
        )
        browser = engine.launch(executable_path=executable)
        try:
            check_mobile_charts(browser, base)
            totals = Counter()
            for width, height in [(1440, 900), (390, 844), (320, 760)]:
                totals.update(check_viewport(browser, base, width, height))
            print("All desktop and mobile checks passed", dict(totals))
        finally:
            browser.close()


if __name__ == "__main__":
    main()
