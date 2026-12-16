// Generated from docs/311 by scripts/publish_canvases.py.
import { useState } from "react";
const page = {"title":"Boston 311 service requests","subtitle":"Cases opened from 2016 through partial 2026. The City moved services to a new system in stages. Annual comparisons use the legacy files.","link":"https://dharit13.github.io/boston_public_data_analysis/311/"};
const charts: Chart[] = [
  {"title":"2025 legacy cases by status in the September 2026 file","kind":"bar","labels":["On time","Closed late","Closed without target","Open"],"series":[{"label":"Requests","data":[164588,22956,18327,70222],"color":"#75b5ff"}],"stacked":false},
  {"title":"2026 openings in months fully covered by both files","kind":"line","labels":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct"],"series":[{"label":"Legacy","data":[28927,30589,26872,21285,22811,20304,10728,12254,11820,5772],"color":"#75b5ff"},{"label":"New system","data":[1074,899,1784,1885,3212,6073,13311,15402,15561,17517],"color":"#f89e7e"}],"stacked":false},
  {"title":"Legacy requests opened per year","kind":"bar","labels":[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Requests","data":[210483,245475,257610,253782,246165,269665,272931,307791,306756,276093],"color":"#75b5ff"}],"stacked":false},
  {"title":"Share of all legacy requests by year (%)","kind":"bar","labels":[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Sanitation / streets","data":[35.7003,34.8691,36.0215,37.0318,43.4197,38.7039,37.4325,45.9643,41.829,36.4109],"color":"#75b5ff"},{"label":"Parking / vehicles","data":[14.7143,17.4067,17.9438,19.2047,18.0265,23.5959,23.374,20.4515,22.5388,24.0962],"color":"#f89e7e"},{"label":"All other services","data":[49.5854,47.7242,46.0347,43.7635,38.5538,37.7002,39.1935,33.5842,35.6322,39.4929],"color":"#66c997"}],"stacked":true},
  {"title":"New-system requests by group through 2026-12-16","kind":"bar","labels":["Sanitation / streets","Parking / vehicles","Animals","Parks / trees","Lights / signs","Other","Road defects","Housing / ISD","Fire / CO","Snow"],"series":[{"label":"Requests","data":[43977,13619,12204,11944,9924,6588,6412,1488,3,2],"color":"#75b5ff"}],"stacked":false},
  {"title":"Hour of opening, 2025 legacy requests","kind":"bar","labels":["00:00","01:00","02:00","03:00","04:00","05:00","06:00","07:00","08:00","09:00","10:00","11:00","12:00","13:00","14:00","15:00","16:00","17:00","18:00","19:00","20:00","21:00","22:00","23:00"],"series":[{"label":"Requests","data":[3729,2699,2027,1675,1404,2455,8005,17349,23430,22787,21780,20106,19137,17923,16778,16327,15793,14307,13454,10606,8183,6126,5345,4668],"color":"#75b5ff"}],"stacked":false},
  {"title":"Weekday of opening, 2025 legacy requests","kind":"bar","labels":["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],"series":[{"label":"Requests","data":[44264,46984,45671,41627,40506,29408,27633],"color":"#75b5ff"}],"stacked":false},
  {"title":"Month of opening, 2025 legacy requests","kind":"bar","labels":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],"series":[{"label":"Requests","data":[19285,21510,22803,22441,24106,25047,25435,28933,28847,22634,18478,16574],"color":"#75b5ff"}],"stacked":false},
  {"title":"Selected requests by opening month across both systems","kind":"bar","labels":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov"],"series":[{"label":"2025","data":[7881,8066,9747,9802,9712,9430,8991,9132,10341,8791,7936],"color":"#75b5ff"},{"label":"2026","data":[8637,8936,11687,9454,9549,9436,9078,10554,11112,10451,9187],"color":"#f89e7e"}],"stacked":false}
];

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
