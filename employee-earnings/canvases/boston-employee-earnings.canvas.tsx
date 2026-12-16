// Generated from docs/earnings by scripts/publish_canvases.py.
const page = {"title":"Boston employee earnings","subtitle":"Calendar years 2015–2025 · City payroll files verified December 16, 2026","link":"https://dharit13.github.io/boston_public_data_analysis/earnings/"};
const charts: Chart[] = [
  {"title":"Annual payroll in billions of dollars","kind":"line","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Nominal","data":[1.552,1.58,1.591,1.721,1.797,1.82,1.867,1.931,2.143,2.42,2.456],"color":"#75b5ff"},{"label":"2024 dollars","data":[2.054,2.065,2.036,2.149,2.205,2.206,2.161,2.069,2.206,2.42,2.393],"color":"#f89e7e"}],"stacked":false},
  {"title":"Pay components in millions of dollars","kind":"bar","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Regular","data":[1314.796,1316.382,1328.963,1416.804,1470.641,1526.86,1553.54,1600.741,1751.746,1911.554,2026.349],"color":"#75b5ff"},{"label":"Retroactive","data":[0.111,21.247,8.865,29.947,34.123,0.352,6.489,8.732,50.664,113.966,32.93],"color":"#f89e7e"},{"label":"Other","data":[47.882,48.529,50.704,52.691,55.429,57.319,65.149,74.493,82.287,76.916,66.279],"color":"#66c997"},{"label":"Overtime","data":[102.399,99.881,106.892,120.14,127.017,126.529,130.69,141.458,153.22,176.708,183.319],"color":"#eed07e"},{"label":"Injury","data":[26.225,28.673,28.44,33.103,39.957,47.565,49.034,44.766,41.417,46.427,32.961],"color":"#c8a2ef"},{"label":"Detail","data":[43.193,46.737,46.746,42.936,40.699,31.811,33.203,32.349,35.828,62.003,78.995],"color":"#8cdce4"},{"label":"Quinn","data":[17.286,18.761,20.296,24.947,28.871,29.514,28.538,28.087,27.586,31.961,34.713],"color":"#df8ba6"}],"stacked":true},
  {"title":"Median gross per payroll row in nominal dollars","kind":"line","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Median","data":[67204.91,66063.97,66218.24,66288.65,70768.985,78906.165,78441.61,79242.18,79499.05,84028.885,90581.58],"color":"#75b5ff"}],"stacked":false},
  {"title":"Largest groups by gross pay in 2025, millions of dollars","kind":"bar","labels":["Education","Boston Police Department","Boston Fire Department","Boston Public Library","Facilities Management","Public Works Department","Traffic Division","Transportation","Boston Cntr - Youth & Families","Parks Department"],"series":[{"label":"Gross","data":[1094.4,534.478,316.676,39.242,37.639,33.249,27.811,25.916,22.945,22.914],"color":"#75b5ff"}],"stacked":false},
  {"title":"Overtime in millions of dollars","kind":"line","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Citywide","data":[102.399,99.881,106.892,120.14,127.017,126.529,130.69,141.458,153.22,176.708,183.319],"color":"#75b5ff"},{"label":"Police","data":[61.608,60.99,66.934,77.855,77.764,78.058,72.223,78.265,88.518,103.224,101.655],"color":"#f89e7e"}],"stacked":false},
  {"title":"Police Department payroll rows","kind":"bar","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Rows","data":[3034,3114,3149,3173,3271,3142,3094,3040,3011,3491,3094],"color":"#75b5ff"}],"stacked":false},
  {"title":"Payroll rows and distinct name keys","kind":"line","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Rows","data":[21902.0,22046.0,22245.0,23603.0,23312.0,21858.0,22546.0,23204.0,25812.0,25530.0,25397.0],"color":"#75b5ff"},{"label":"Name keys","data":[21793.0,21946.0,22152.0,23508.0,23216.0,21775.0,22461.0,23125.0,25731.0,25446.0,25319.0],"color":"#f89e7e"}],"stacked":false},
  {"title":"Changes since the previous report","kind":"bar","labels":[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Added keys","data":[2561,2531,2817,2740,1750,2687,3159,4130,3731,2984],"color":"#75b5ff"},{"label":"Absent keys","data":[2408,2325,1461,3032,3191,2001,2495,1524,4016,3111],"color":"#f89e7e"}],"stacked":false},
  {"title":"Added keys as a share of current keys and absent keys as a share of prior keys (%)","kind":"line","labels":[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Added","data":[11.67,11.43,11.98,11.8,8.04,11.96,13.66,16.05,14.66,11.79],"color":"#75b5ff"},{"label":"Absent","data":[11.05,10.59,6.6,12.9,13.74,9.19,11.11,6.59,15.61,12.23],"color":"#f89e7e"}],"stacked":false},
  {"title":"2015 name keys appearing in each year (%)","kind":"line","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Share","data":[100.0,88.95,81.57,78.23,71.83,64.98,61.29,56.99,55.44,52.08,47.02],"color":"#75b5ff"}],"stacked":false}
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
