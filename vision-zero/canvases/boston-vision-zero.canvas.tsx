// Generated from docs/vision-zero by scripts/publish_canvases.py.
const page = {"title":"Boston crash dispatches and fatal incidents","subtitle":"2015–2025 and partial 2026 · Boston local time · December 14, 2026 City releases downloaded December 16","link":"https://dharit13.github.io/boston_public_data_analysis/vision-zero/"};
const charts: Chart[] = [
  {"title":"911 crash dispatch records by year","kind":"line","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Dispatches","data":[4103,4360,4531,4369,4350,3348,3911,3301,3539,3455,3412],"color":"#75b5ff"}],"stacked":false},
  {"title":"Fatal incidents recorded separately by year","kind":"bar","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Fatal incidents","data":[20,21,14,10,11,14,15,10,11,16,13],"color":"#75b5ff"}],"stacked":false},
  {"title":"Dispatch records by travel mode","kind":"bar","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Motor vehicle","data":[2818,3043,3369,3261,3289,2655,3315,2610,2561,2624,2585],"color":"#75b5ff"},{"label":"Pedestrian","data":[783,893,772,683,696,398,357,448,588,465,571],"color":"#f89e7e"},{"label":"Bicycle","data":[502,424,390,425,365,295,239,243,390,366,256],"color":"#66c997"}],"stacked":true},
  {"title":"Dispatches by mode in 2025","kind":"bar","labels":["Motor vehicle","Pedestrian","Bicycle"],"series":[{"label":"Dispatches","data":[2585,571,256],"color":"#75b5ff"}],"stacked":false},
  {"title":"Fatal incidents by recorded mode in 2025","kind":"bar","labels":["Pedestrian","Motor vehicle"],"series":[{"label":"Fatal incidents","data":[10,3],"color":"#75b5ff"}],"stacked":false},
  {"title":"Fatal incidents by recorded mode across 2015–2025","kind":"bar","labels":["Pedestrian","Motor vehicle","Bicycle"],"series":[{"label":"Fatal incidents","data":[91,53,11],"color":"#75b5ff"}],"stacked":false},
  {"title":"2025 dispatches by Boston hour","kind":"bar","labels":["00:00","01:00","02:00","03:00","04:00","05:00","06:00","07:00","08:00","09:00","10:00","11:00","12:00","13:00","14:00","15:00","16:00","17:00","18:00","19:00","20:00","21:00","22:00","23:00"],"series":[{"label":"Dispatches","data":[113,84,86,63,43,62,96,123,163,157,147,166,160,182,187,207,192,210,207,176,163,161,136,128],"color":"#75b5ff"}],"stacked":false},
  {"title":"2025 dispatches by weekday","kind":"bar","labels":["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],"series":[{"label":"Dispatches","data":[472,484,475,468,554,514,445],"color":"#75b5ff"}],"stacked":false},
  {"title":"2025 dispatches by month","kind":"bar","labels":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],"series":[{"label":"Dispatches","data":[236,217,235,284,308,252,310,354,320,314,299,283],"color":"#75b5ff"}],"stacked":false},
  {"title":"2025 dispatches by location type","kind":"bar","labels":["Street","Intersection","Other"],"series":[{"label":"Dispatches","data":[1859,1384,169],"color":"#75b5ff"}],"stacked":false},
  {"title":"Most frequent street labels in 2025","kind":"bar","labels":["Interstate 93","Washington St","Blue Hill Ave","Dorchester Ave","Hyde Park Ave","Massachusetts Ave","River St","Centre St","Columbia Rd","William T Morrissey Blvd","Tremont St","Commonwealth Ave"],"series":[{"label":"Dispatches","data":[132,111,78,47,37,34,34,33,33,30,29,25],"color":"#75b5ff"}],"stacked":false,"previewRows":10}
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
  const { labels, series, title, stacked } = chart;
  const format = (n: number, exact = false) => chart.currency
    ? amount(n, exact) : n.toLocaleString("en-US", { maximumFractionDigits: 8 });
  const max = Math.max(1, ...labels.map((_, i) => stacked
    ? series.reduce((sum, s) => sum + s.data[i], 0)
    : Math.max(...series.map(s => s.data[i]))));
  const x = (i: number) => 91 + 396 * i / Math.max(1, labels.length - 1);
  const y = (v: number) => 168 - 148 * v / max;
  const bars = chart.kind === "line" ? [] : labels.map((label, i) => <div key={i} style={{ display: "grid", gridTemplateColumns: "30% 1fr auto", alignItems: "center", gap: 9, marginBottom: 7 }}>
    <span style={{ overflowWrap: "anywhere" }}>{label}</span>
    <div style={{ background: "#25374a", display: stacked ? "flex" : "block" }}>
      {series.map((s, k) => <div key={k} title={[s.label, format(s.data[i])].join(" · ")}
        style={{ height: 12, width: (100*s.data[i]/max)+"%", background: s.color }} />)}
    </div>
    <span>{series.length === 1 ? format(series[0].data[i]) : ""}</span>
  </div>);
  const limit = chart.previewRows ?? bars.length;
  return <div style={{ padding: "10px 0" }}>
    <div style={{ display: "flex", gap: 12, flexWrap: "wrap", marginBottom: 14 }}>
      {series.map((s, k) => <span key={k}><span style={{ color: s.color }} aria-hidden="true">■ </span>{s.label}</span>)}
    </div>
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
      {bars.slice(0, limit)}
    </div>}
    {bars.length > limit && <details style={{ marginTop: 14 }}>
      <summary style={{ cursor: "pointer", color: "#a8d8ff" }}>
        Remaining {bars.length - limit} of {bars.length} categories
      </summary>
      {bars.slice(limit)}
    </details>}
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
