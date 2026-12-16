"""Render Boston analysis results into Pages, charts and Markdown."""

import argparse
from decimal import Decimal
from html import escape
import json
import os
import re
from pathlib import Path

NAV = {
    "": "All analyses",
    "earnings": "Earnings",
    "fire": "Fire",
    "crime": "Police",
    "311": "311",
    "vision-zero": "Vision Zero",
    "building-permits": "Permits",
    "food-safety": "Food",
    "public-works": "Public Works",
}
COLORS = [
    "#75b5ff",
    "#f89e7e",
    "#66c997",
    "#eed07e",
    "#c8a2ef",
    "#8cdce4",
    "#df8ba6",
    "#b9bfcb",
    "#e78c49",
    "#94ae5f",
]
HOURS = [f"{h:02}:00" for h in range(24)]
DAYS = "Mon Tue Wed Thu Fri Sat Sun".split()
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def fmt(value):
    return f"{value:,}" if isinstance(value, int) else str(value)


# Match full dollar amounts of at least one million in generated prose and tables.
# Currency strings that already specify a unit (e.g. "$2.10B") stay untouched.
LARGE_DOLLARS = re.compile(r"([−-]?)\$([1-9]\d{0,2}(?:,\d{3}){2,}(?:\.\d{2})?)(?!\w)")


def amount_html(text):
    """Keep exact dollars for sorting, hover and the full-amount view."""

    def compact(match):
        sign, digits = match.groups()
        value = Decimal(digits.replace(",", ""))
        if sign:
            value = -value
        scale, unit = (10**9, "B") if abs(value) >= 10**9 else (10**6, "M")
        short = f"{sign}${abs(value) / scale:.2f}{unit}"
        return f'<data value="{value}" title="{match[0]}">{short}</data>'

    return LARGE_DOLLARS.sub(compact, escape(text))


def pct(n, total):
    return f"{100 * n / total:.1f}%" if total else "—"


def change(first, last):
    return f"{(last / first - 1) * 100:+.1f}%".replace("-", "−") if first else "—"


class Briefing:
    def __init__(self, project, slug, title, subtitle):
        self.project = project
        self.slug = slug
        self.output = Path(os.environ.get("BOSTON_ANALYSIS_OUT", project / "outputs"))
        self.headers = []
        self.panels = []
        self.charts = {}
        self.extra_scripts = {}
        self.title = title
        self.subtitle = subtitle
        self.md = [
            f"# {title}",
            subtitle,
            f"[Interactive charts](https://dharit13.github.io/boston_public_data_analysis/{slug}/) · [Reproduction instructions](README.md)",
        ]

    def load(self, name):
        return json.loads((self.output / (name + ".json")).read_text(encoding="utf-8"))

    def tab(self, key, label):
        active = " active" if not self.headers else ""
        self.headers.append(
            f'<button class="tab-btn{active}" data-tab="{key}" aria-controls="{key}">{escape(label)}</button>'
        )
        if self.panels:
            self.panels.append("</section>")
        self.panels.append(f'<section id="{key}" class="tab-panel{active}">')
        self.md.append(f"## {label}")

    def paragraph(self, text, *, warn=False):
        self.md.append(text)
        cls = ' class="callout warn"' if warn else ""
        self.panels.append(f"<p{cls}>{amount_html(text)}</p>")

    def heading(self, text):
        self.md.append(f"### {text}")
        self.panels.append(f"<h2>{escape(text)}</h2>")

    def links(self, links):
        self.md.append(" · ".join(f"[{name}]({url})" for name, url in links.items()))
        self.panels.append(
            "<p>"
            + " · ".join(
                f'<a href="{escape(url)}">{escape(name)}</a>'
                for name, url in links.items()
            )
            + "</p>"
        )

    def stats(self, pairs):
        self.panels.append('<div class="stats">')
        for value, label in pairs:
            self.panels.append(
                f'<div class="stat"><div class="stat-val">{amount_html(fmt(value))}</div>'
                f'<div class="stat-label">{escape(label)}</div></div>'
            )
        self.panels.append("</div>")
        self.md.append("\n".join(f"- **{fmt(v)}** {label}" for v, label in pairs))

    def table(self, headers, rows):
        def cells(row, tag):
            if len(row) != len(headers):
                raise ValueError(f"Expected {len(headers)} columns in {row}")
            return (
                "<tr>"
                + "".join(f"<{tag}>{amount_html(fmt(item))}</{tag}>" for item in row)
                + "</tr>"
            )

        def markdown(row):
            return "| " + " | ".join(fmt(c).replace("|", r"\|") for c in row) + " |"

        lines = [markdown(headers), markdown(["---"] * len(headers))]
        self.panels.append(
            f'<div style="overflow-x:auto"><table><thead>{cells(headers, "th")}</thead><tbody>'
        )
        for row in rows:
            row = [
                str(value) if name.lower() == "year" else value
                for name, value in zip(headers, row, strict=True)
            ]
            self.panels.append(cells(row, "td"))
            lines.append(markdown(row))
        self.panels.append("</tbody></table></div>")
        self.md.append("\n".join(lines))

    def chart(
        self,
        key,
        title,
        labels,
        series,
        *,
        kind="line",
        stacked=False,
        percent_stack=False,
    ):
        if (
            key in self.charts
            or not labels
            or not series
            or any(len(v) != len(labels) for v in series.values())
        ):
            raise ValueError(f"Missing, duplicate or misaligned chart data for {key}")
        self.charts[key] = {
            "kind": "bar" if kind == "horizontal" else kind,
            "labels": list(labels),
            "series": [
                {"label": name, "data": data, "color": COLORS[i % len(COLORS)]}
                for i, (name, data) in enumerate(series.items())
            ],
            "options": {
                "stacked": stacked,
                **({"max": 100} if percent_stack else {}),
                "zero": True,
                "horizontal": kind == "horizontal",
            },
        }
        self.panels.append(
            f'<h3>{escape(title)}</h3><div class="chart-box">'
            f'<canvas id="{key}" role="img" aria-label="{escape(title)}"></canvas></div>'
        )

    def write(self, summary_name):
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument(
            "--check", action="store_true", help="Check tracked copies without writing"
        )
        args = parser.parse_args()
        nav = []
        for slug, label in NAV.items():
            href = f"../{slug}/" if slug else "../"
            active = ' class="active" aria-current="page"' if slug == self.slug else ""
            nav.append(f'<a{active} href="{href}">{label}</a>')
        js_name = "window." + {
            "311": "SR311",
            "public-works": "PW",
            "building-permits": "PERMITS",
            "vision-zero": "VZ",
        }.get(self.slug, self.slug.upper())
        extra = "".join(
            f'\n<script src="{name}"></script>' for name in self.extra_scripts
        )
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{escape(self.title)}</title>
<link rel="stylesheet" href="../assets/style.css">
</head>
<body>
<!-- Generated from the saved analysis outputs by {self.project.name}/publish.py. -->
<main class="wrap">
<nav class="nav">{" ".join(nav)}</nav>
<h1>{escape(self.title)}</h1>
<p class="subtitle">{escape(self.subtitle)}</p>
<div class="tabs">{" ".join(self.headers)}</div>
{chr(10).join(self.panels)}
</section>
</main>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<script src="../assets/ui.js"></script>
<script src="data.js"></script>
<script>
for (const [id, chart] of Object.entries({js_name})) {{
  const draw = chart.kind === "bar" ? barChart : lineChart;
  draw(id, chart.labels, chart.series, chart.options);
}}
</script>{extra}
</body>
</html>
"""
        root = self.project.parent
        if "BOSTON_ANALYSIS_OUT" in os.environ and not args.check:
            root = self.output
        docs = root / "docs" / self.slug
        files = {
            docs / "index.html": html,
            docs / "data.js": js_name
            + " = "
            + json.dumps(self.charts, ensure_ascii=False, indent=2, allow_nan=False)
            + ";\n",
            root / self.project.name / summary_name: "\n\n".join(self.md) + "\n",
        }
        files.update(
            {docs / filename: source for filename, source in self.extra_scripts.items()}
        )
        for path, content in files.items():
            if args.check:
                if not path.exists() or path.read_text(encoding="utf-8") != content:
                    raise SystemExit(
                        f"Stale briefing. Regenerate {path} with {self.project / 'publish.py'}"
                    )
            else:
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_text(content, encoding="utf-8")
