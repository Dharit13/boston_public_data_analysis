"""Build standalone TSX previews from the published charts. Food has its own publisher."""

import argparse
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = {
    "311": "311-service-requests/canvases/boston-311-city-briefing.canvas.tsx",
    "public-works": "public-works/canvases/boston-public-works.canvas.tsx",
    "building-permits": "building-permits/canvases/boston-building-permits.canvas.tsx",
    "crime": "crime-incidents/canvases/boston-police-city-briefing.canvas.tsx",
    "fire": "fire-incidents/canvases/boston-fire-city-briefing.canvas.tsx",
    "vision-zero": "vision-zero/canvases/boston-vision-zero.canvas.tsx",
    "earnings": "employee-earnings/canvases/boston-employee-earnings.canvas.tsx",
}


class PageLabels(HTMLParser):
    """Read the site’s accessible chart titles and collapsed ranking limits."""

    def __init__(self):
        super().__init__()
        self.titles = {}
        self.limits = {}
        self.text = {"h1": "", "subtitle": ""}
        self.field = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "h1":
            self.field = "h1"
        elif tag == "p" and attrs.get("class") == "subtitle":
            self.field = "subtitle"
        elif tag == "canvas":
            key = attrs["id"]
            if key in self.titles or not attrs.get("aria-label"):
                raise ValueError(f"Missing title or duplicate canvas id {key}")
            self.titles[key] = attrs["aria-label"]
            if "data-limit" in attrs:
                self.limits[key] = int(attrs["data-limit"])

    def handle_data(self, data):
        if self.field:
            self.text[self.field] += data

    def handle_endtag(self, tag):
        if tag in ("h1", "p"):
            self.field = None


def compact(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def render(slug, docs):
    labels = PageLabels()
    labels.feed((docs / "index.html").read_text(encoding="utf-8"))
    source = (docs / "data.js").read_text(encoding="utf-8")
    match = re.fullmatch(r"\s*window\.\w+\s*=\s*(\{.*\})\s*;?\s*", source, re.S)
    if not match:
        raise ValueError(f"{slug}: expected a single JSON chart assignment")
    specs = json.loads(match[1])
    if (
        not labels.titles
        or labels.titles.keys() != specs.keys()
        or not labels.text["h1"]
    ):
        raise ValueError(f"{slug}: page and chart inventory disagree")
    charts = []
    for key, title in labels.titles.items():
        s = specs[key]
        if s["kind"] not in ("bar", "line") or not s["series"] or not s["labels"]:
            raise ValueError(f"{slug}/{key}: empty or unsupported chart")
        for series in s["series"]:
            if len(series["data"]) != len(s["labels"]) or not series["label"]:
                raise ValueError(f"{slug}/{key}: incomplete series or label")
            if not all(math.isfinite(n) and n >= 0 for n in series["data"]):
                raise ValueError(
                    f"{slug}/{key}: this preview requires finite nonnegative values"
                )
        limit = labels.limits.get(key, 0)
        charts.append(
            {
                "title": title,
                "kind": s["kind"],
                "labels": s["labels"],
                "series": s["series"],
                "stacked": s["options"].get("stacked", False),
                **({"previewRows": limit} if 0 < limit < len(s["labels"]) else {}),
                **({"currency": True} if s["options"].get("currency") else {}),
            }
        )
    header = {
        "title": labels.text["h1"],
        "subtitle": labels.text["subtitle"],
        "link": f"https://dharit13.github.io/boston_public_data_analysis/{slug}/",
    }
    data = ",\n  ".join(map(compact, charts))
    return (
        f"// Generated from docs/{slug} by scripts/publish_canvases.py.\n"
        'import { useState } from "react";\n'
        f"const page = {compact(header)};\n"
        f"const charts: Chart[] = [\n  {data}\n];\n" + COMPONENT
    )


COMPONENT = """
type Chart = {
  title: string;
  kind: "line" | "bar";
  labels: (string | number)[];
  series: { label: string; color: string; data: number[] }[];
  stacked: boolean;
  currency?: boolean;
  previewRows?: number;
};
function amount(n: number, exact = false) {
  const scale = exact ? 1 : n >= 1e9 ? 1e9 : n >= 1e6 ? 1e6 : 1;
  const suffix = scale === 1e9 ? "B" : scale === 1e6 ? "M" : "";
  const digits = n === 0 && !exact ? 0 : 2;
  return "$" + (n / scale).toLocaleString("en-US", {
    minimumFractionDigits: digits, maximumFractionDigits: digits
  }) + suffix;
}

function Plot({ chart }: { chart: Chart }) {
  const { title, stacked, previewRows } = chart;
  const [expanded, setExpanded] = useState(false);
  const [query, setQuery] = useState("");
  const [pageNumber, setPageNumber] = useState(1);
  const term = query.trim().toLowerCase();
  const matches = chart.labels.map((_, i) => i).filter(i =>
    !term || String(chart.labels[i]).toLowerCase().includes(term));
  const size = expanded ? 25 : previewRows ?? matches.length;
  const start = (pageNumber - 1) * size;
  const indices = matches.slice(start, start + size);
  const labels = indices.map(i => chart.labels[i]);
  const series = chart.series.map(s => ({ ...s, data: indices.map(i => s.data[i]) }));
  const format = (n: number, exact = false) => chart.currency
    ? amount(n, exact) : n.toLocaleString("en-US", { maximumFractionDigits: 8 });
  const max = Math.max(1, ...labels.map((_, i) => stacked
    ? series.reduce((sum, s) => sum + s.data[i], 0)
    : Math.max(...series.map(s => s.data[i]))));
  const x = (i: number) => 91 + 396 * i / Math.max(1, labels.length - 1);
  const y = (v: number) => 168 - 148 * v / max;
  // Each bar must have the same track width, including on narrow screens.
  const valueWidth = series.length === 1 ? Math.max(0, ...series[0].data.map(n => format(n).length)) : 0;
  const bars = chart.kind === "line" ? [] : labels.map((label, i) => <div key={i} style={{ display: "grid", gridTemplateColumns: "30% 1fr " + valueWidth + "ch", alignItems: "center", gap: 9, marginBottom: 7 }}>
    <span style={{ overflowWrap: "anywhere" }}>{label}</span>
    <div style={{ background: "#25374a", display: stacked ? "flex" : "block" }}>
      {series.map((s, k) => <div key={k} title={[s.label, format(s.data[i])].join(" · ")}
        style={{ height: 12, width: (100*s.data[i]/max)+"%", background: s.color }} />)}
    </div>
    <span style={{ textAlign: "right" }}>{series.length === 1 ? format(series[0].data[i]) : ""}</span>
  </div>);
  return <div style={{ padding: "10px 0" }}>
    <div style={{ display: "flex", gap: 12, flexWrap: "wrap", marginBottom: 14 }}>
      {series.map((s, k) => <span key={k}><span style={{ color: s.color }} aria-hidden="true">■ </span>{s.label}</span>)}
    </div>
    {previewRows && <div style={{ display: "flex", gap: 10, flexWrap: "wrap", alignItems: "center", marginBottom: 14 }}>
      <button type="button" aria-expanded={expanded} onClick={() => {
        setExpanded(!expanded); setQuery(""); setPageNumber(1);
      }}>{expanded ? "Show first " + previewRows : "Show all " + chart.labels.length.toLocaleString("en-US")}</button>
      {expanded && <>
        <input type="search" aria-label={"Search " + title} placeholder="Search categories"
          style={{ maxWidth: "100%" }} value={query} onChange={event => {
            setQuery(event.target.value); setPageNumber(1);
          }} />
        <span role="status">{matches.length ? (start+1) + "–" + (start + labels.length) + " of " + matches.length.toLocaleString("en-US") : "No matching entries"}</span>
        {matches.length > size && <>
          <button type="button" disabled={!start} onClick={() => setPageNumber(pageNumber-1)}>Previous</button>
          <span>Page {pageNumber} of {Math.ceil(matches.length / size)}</span>
          <button type="button" disabled={start+size >= matches.length} onClick={() => setPageNumber(pageNumber+1)}>Next</button>
        </>}
      </>}
    </div>}
    {chart.kind === "line" ? <div style={{ overflowX: "auto" }}>
      <svg viewBox="0 0 520 204" role="img" aria-label={title} style={{ width: "100%", maxWidth: 760 }}>
        {[0, max / 2, max].map(v => <g key={v}>
          <line x1={91} x2={487} y1={y(v)} y2={y(v)} stroke="#455667" />
          <text x={85} y={y(v)+5} textAnchor="end" fill="#d3e0ed" fontSize={15}>{format(v)}</text>
        </g>)}
        {labels.map((label, i) => i === 0 || i === labels.length - 1 || (i < labels.length - 2 && i % Math.ceil(labels.length / 6) === 0)
          ? <text key={i} x={x(i)} y={193} textAnchor="middle" fill="#d3e0ed" fontSize={15}>{label}</text> : null)}
        {series.map((s, k) => <g key={k} fill={s.color}>
          <polyline points={s.data.map((v,i) => [x(i),y(v)].join(",")).join(" ")} stroke={s.color} strokeWidth={2} fill="none" />
          {s.data.map((v,i) => <circle key={i} cx={x(i)} cy={y(v)} r={3}>
            <title>{[labels[i], s.label, format(v)].join(" · ")}</title>
          </circle>)}
        </g>)}
      </svg>
    </div> : <div role="img" aria-label={title}>
      {bars}
    </div>}
    <details style={{ marginTop: 14 }}>
      <summary style={{ cursor: "pointer", color: "#a8d8ff" }}>View exact values</summary>
      <div style={{ overflowX: "auto" }}>
        <table style={{ borderSpacing: "12px 6px", textAlign: "right", width: "100%" }}>
          <caption>{title}</caption>
          <thead><tr><th scope="col">Category</th>{series.map((s, k) => <th scope="col" key={k}>{s.label}</th>)}</tr></thead>
          <tbody>{labels.map((label, i) => <tr key={i}><th scope="row">{label}</th>
            {series.map((s,k) => <td key={k}>{format(s.data[i], true)}</td>)}
          </tr>)}</tbody>
        </table>
      </div>
    </details>
  </div>;
}

export default function BostonBriefing() {
  return <main style={{ background: "#111d2a", color: "#eaf1f8", padding: 16, borderRadius: 12, maxWidth: 960, margin: "0 auto",
    font: "14px/1.55 system-ui, sans-serif", fontVariantNumeric: "tabular-nums", overflowWrap: "anywhere" }}>
    <h1 style={{ fontSize: 23, margin: 0 }}>{page.title}</h1>
    <p style={{ color: "#c0cfde" }}>{page.subtitle}</p>
    <p><a href={page.link} style={{ color: "#a8d8ff" }}>Full briefing, methods and sources</a></p>
    {charts.map((chart, i) => <details key={i} name={page.link} open={i === 0}
      style={{ borderTop: "1px solid #36495e", padding: "12px 0" }}>
      <summary style={{ cursor: "pointer", fontSize: 16, fontWeight: 600 }}>{chart.title}</summary>
      <Plot chart={chart} />
    </details>)}
  </main>;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail if previews differ from published chart data",
    )
    parser.add_argument(
        "--project",
        choices=PROJECTS,
        action="append",
        help="Limit to one or more page slugs",
    )
    args = parser.parse_args()
    stale = []
    for slug in args.project or PROJECTS:
        dest = ROOT / PROJECTS[slug]
        content = render(slug, ROOT / "docs" / slug)
        if args.check:
            if not dest.exists() or dest.read_text(encoding="utf-8") != content:
                stale.append(slug)
        else:
            dest.parent.mkdir(exist_ok=True)
            dest.write_text(content, encoding="utf-8")
    if stale:
        raise SystemExit(
            f"Stale previews: {', '.join(stale)}. Run python3 scripts/publish_canvases.py"
        )
    print(
        f"{'Checked' if args.check else 'Updated'} {len(args.project or PROJECTS)} previews"
    )


if __name__ == "__main__":
    main()
