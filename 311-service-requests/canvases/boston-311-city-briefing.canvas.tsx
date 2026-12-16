// Generated from docs/311 by scripts/publish_canvases.py.
const page = {"title":"Boston 311 service requests","subtitle":"Cases opened from 2016 through partial 2026. The City moved services to a new system in stages. Annual comparisons use the legacy files.","link":"https://dharit13.github.io/boston_public_data_analysis/311/"};
const charts: Chart[] = [
  {"title":"2025 legacy cases by status at the snapshot","kind":"bar","labels":["On time","Closed late","Closed without target","Open"],"series":[{"label":"Requests","data":[164579,22936,18326,70252],"color":"#75b5ff"}],"stacked":false},
  {"title":"Legacy requests opened per year","kind":"bar","labels":[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Requests","data":[210483,245475,257610,253782,246165,269665,272931,307791,306756,276093],"color":"#75b5ff"}],"stacked":false},
  {"title":"Share of all legacy requests by year (%)","kind":"bar","labels":[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Sanitation / streets","data":[35.5995,34.7909,35.9481,36.9455,43.3364,38.6383,37.3776,45.8954,41.7664,36.3436],"color":"#75b5ff"},{"label":"Parking / vehicles","data":[14.3247,16.9663,17.412,18.603,17.6166,23.2444,22.9871,20.0233,22.2366,23.7655],"color":"#f89e7e"},{"label":"All other services","data":[50.0758,48.2428,46.6399,44.4515,39.047,38.1173,39.6353,34.0813,35.997,39.8909],"color":"#66c997"}],"stacked":true},
  {"title":"New-system requests by group through 2026-08-29","kind":"bar","labels":["Sanitation / streets","Parks / trees","Animals","Other","Lights / signs","Road defects","Parking / vehicles","Snow"],"series":[{"label":"Requests","data":[15407,8449,6794,4645,3867,3095,44,3],"color":"#75b5ff"}],"stacked":false},
  {"title":"Hour of opening, 2025 legacy requests","kind":"bar","labels":["00:00","01:00","02:00","03:00","04:00","05:00","06:00","07:00","08:00","09:00","10:00","11:00","12:00","13:00","14:00","15:00","16:00","17:00","18:00","19:00","20:00","21:00","22:00","23:00"],"series":[{"label":"Requests","data":[3729,2699,2027,1675,1404,2455,8005,17349,23430,22787,21780,20106,19137,17923,16778,16327,15793,14307,13454,10606,8183,6126,5345,4668],"color":"#75b5ff"}],"stacked":false},
  {"title":"Weekday of opening, 2025 legacy requests","kind":"bar","labels":["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],"series":[{"label":"Requests","data":[44264,46984,45671,41627,40506,29408,27633],"color":"#75b5ff"}],"stacked":false},
  {"title":"Month of opening, 2025 legacy requests","kind":"bar","labels":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],"series":[{"label":"Requests","data":[19285,21510,22803,22441,24106,25047,25435,28933,28847,22634,18478,16574],"color":"#75b5ff"}],"stacked":false}
];

type Chart = {
  title: string;
  kind: "line" | "bar";
  labels: (string | number)[];
  series: { label: string; color: string; data: number[] }[];
  stacked: boolean;
};
const format = (n: number) => n.toLocaleString("en-US", { maximumFractionDigits: 8 });

function Plot({ chart }: { chart: Chart }) {
  const { labels, series, title, stacked } = chart;
  const max = Math.max(1, ...labels.map((_, i) => stacked
    ? series.reduce((sum, s) => sum + s.data[i], 0)
    : Math.max(...series.map(s => s.data[i]))));
  const x = (i: number) => 91 + 396 * i / Math.max(1, labels.length - 1);
  const y = (v: number) => 168 - 148 * v / max;
  return <div style={{ padding: "10px 0" }}>
    <div style={{ display: "flex", gap: 12, flexWrap: "wrap", marginBottom: 14 }}>
      {series.map((s, k) => <span key={k}><span style={{ color: s.color }} aria-hidden="true">■ </span>{s.label}</span>)}
    </div>
    {chart.kind === "line" ? <div style={{ overflowX: "auto" }}>
      <svg viewBox="0 0 520 204" role="img" aria-label={title} style={{ width: "100%", maxWidth: 760 }}>
        {[0, max / 2, max].map(v => <g key={v}>
          <line x1={91} x2={487} y1={y(v)} y2={y(v)} stroke="#455667" />
          <text x={82} y={y(v)+5} textAnchor="end" fill="#d3e0ed" fontSize={15}>{format(v)}</text>
        </g>)}
        {labels.map((label, i) => i % Math.ceil(labels.length / 6) === 0 || i === labels.length - 1
          ? <text key={i} x={x(i)} y={193} textAnchor="middle" fill="#d3e0ed" fontSize={15}>{label}</text> : null)}
        {series.map((s, k) => <g key={k} fill={s.color}>
          <polyline points={s.data.map((v,i) => [x(i),y(v)].join(",")).join(" ")} stroke={s.color} strokeWidth={2} fill="none" />
          {s.data.map((v,i) => <circle key={i} cx={x(i)} cy={y(v)} r={3}>
            <title>{[labels[i], s.label, format(v)].join(" · ")}</title>
          </circle>)}
        </g>)}
      </svg>
    </div> : <div role="img" aria-label={title}>
      {labels.map((label, i) => <div key={i} style={{ display: "grid", gridTemplateColumns: "30% 1fr auto", alignItems: "center", gap: 9, marginBottom: 7 }}>
        <span style={{ overflowWrap: "anywhere" }}>{label}</span>
        <div style={{ background: "#25374a", display: stacked ? "flex" : "block" }}>
          {series.map((s, k) => <div key={k} title={[s.label, format(s.data[i])].join(" · ")}
            style={{ height: 12, width: (100*s.data[i]/max)+"%", background: s.color }} />)}
        </div>
        <span>{series.length === 1 ? format(series[0].data[i]) : ""}</span>
      </div>)}
    </div>}
    <details style={{ marginTop: 14 }}>
      <summary style={{ cursor: "pointer", color: "#a8d8ff" }}>View exact values</summary>
      <div style={{ overflowX: "auto" }}>
        <table style={{ borderSpacing: "12px 6px", textAlign: "right", width: "100%" }}>
          <caption>{title}</caption>
          <thead><tr><th scope="col">Category</th>{series.map((s, k) => <th scope="col" key={k}>{s.label}</th>)}</tr></thead>
          <tbody>{labels.map((label, i) => <tr key={i}><th scope="row">{label}</th>
            {series.map((s,k) => <td key={k}>{format(s.data[i])}</td>)}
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
