// Generated from docs/earnings by scripts/publish_canvases.py.
import { useState } from "react";
const page = {"title":"Boston employee earnings","subtitle":"Calendar years 2015–2025 · City payroll files verified December 16, 2026","link":"https://dharit13.github.io/boston_public_data_analysis/earnings/"};
const charts: Chart[] = [
  {"title":"Annual payroll","kind":"line","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Nominal","data":[1551892383.46,1580210286.37,1590905618.1,1720567517.37,1796738085.86,1819949527.38,1866643384.22,1930625175.57,2142748110.21,2419534337.47,2455548218.85],"color":"#75b5ff"},{"label":"2024 dollars","data":[2053909929.98,2065333863.27,2035939916.92,2149374983.4,2204582598.62,2205849624.99,2160923705.77,2069385046.21,2205947161.3,2419534337.47,2392592680.14],"color":"#f89e7e"}],"stacked":false,"currency":true},
  {"title":"Annual payroll by component","kind":"bar","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Regular","data":[1314796357.32,1316382039.34,1328962691.74,1416804385.66,1470641088.29,1526860076.82,1553539917.87,1600740782.31,1751746132.68,1911553589.65,2026348856.63],"color":"#75b5ff"},{"label":"Retroactive","data":[110839.8,21247222.78,8864501.0,29946840.6,34122856.39,351778.96,6488771.77,8731558.17,50663573.12,113966030.3,32929545.81],"color":"#f89e7e"},{"label":"Other","data":[47881984.48,48528677.15,50704166.7,52690656.5,55429470.98,57318648.8,65149079.76,74492688.51,82286957.15,76915794.21,66278737.4],"color":"#66c997"},{"label":"Overtime","data":[102399171.94,99880976.12,106891942.13,120139638.93,127017342.98,126529185.2,130690473.79,141457991.26,153220443.25,176708435.45,183319196.79],"color":"#eed07e"},{"label":"Injury","data":[26225232.54,28673219.22,28440238.72,33102868.36,39957239.91,47564934.4,49033942.99,44766079.83,41416905.88,46426563.68,32960894.02],"color":"#c8a2ef"},{"label":"Detail","data":[43192765.29,46737206.19,46746153.8,42936237.43,40698940.49,31811018.57,33203093.84,32349253.57,35828323.76,62002950.67,78994551.73],"color":"#8cdce4"},{"label":"Quinn","data":[17286032.09,18760945.57,20295924.01,24946889.89,28871146.82,29513884.63,28538104.2,28086821.92,27585774.37,31961368.15,34712946.38],"color":"#df8ba6"}],"stacked":true,"currency":true},
  {"title":"Median gross per payroll row in nominal dollars","kind":"line","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Median","data":[67204.91,66063.97,66218.24,66288.65,70768.985,78906.165,78441.61,79242.18,79499.05,84028.885,90581.58],"color":"#75b5ff"}],"stacked":false,"currency":true},
  {"title":"Department groups by gross pay in 2025","kind":"bar","labels":["Education","Boston Police Department","Boston Fire Department","Boston Public Library","Facilities Management","Public Works Department","Traffic Division","Transportation","Boston Cntr - Youth & Families","Parks Department","Inspectional Services Dept","Planning","Dpt of Innovation & Technology","Food & Nutrition Services","Property Management","Office of Housing","Office of Human Resources BPS","Public Facilities Department","Law Department","Boston City Council","ASD Human Resources","Planning & Engineering","Age Strong","Assessing Department","Mayor's Office","Safety Services","Office ofWorkforce Development","Neighborhood Services","Boston Retirement System","Business Services","Office of Streets","Human Services","Environment Department","Off of Eco Opp & Incl","Auditing Department","Procurement","Treasury-Treasury Division","Transportation-Parking Clerk","Chief of Staff","Election Division","ASD Office of Budget Mangmnt","Treasury-Collecting Division","Office of Arts & Culture","Finance","Emergency Preparedness","Cemetery Division","Registry Division","Workers Compensation Service","Consumer Affairs & Licensing","Capital Planning","Labor Compliance & Worker Prot","City Clerk","Off of Historic Pres","Immigrant Advancement","Office of Finance","Data Info and Sys Improvement","Labor Relations","ASD Office Of Labor Relation","Office of Tourism","Communications","Youth Employment & Opportunity","Veterans' Services","Operations","Supplier Diversity","Offc of Language and Communica","Enrollment Services","Black Male Ad","Budget","Equity","OPAT","Office of People Operations","Comm. for Persons with Disabil","Fair Housing & Equity","ASD Intergvernmtl Relations","Office of Food Justice","LGBTQ+ Advancement","Finance Commission","Off of Part Budgeting","Institutional Advancemt","Women's Advancement","Legal Advisor","Election Dept-Listing Board","Boston School Committee","Strategy","Human Rights Commission"],"series":[{"label":"Gross","data":[1094399696.77,534478396.68,316676060.0,39241988.27,37639160.11,33248518.84,27810665.65,25915538.33,22945399.27,22914455.68,22372059.05,20515866.43,20152757.11,19186316.82,15834224.4,14892813.7,11131767.81,10624224.64,7829210.31,7778587.27,7774996.97,7762449.64,7020961.35,6207692.84,6161152.45,5787798.54,5571889.07,5238564.31,5198054.55,5039640.05,4282277.91,4234544.22,4214782.35,3996350.9,3943856.96,3675061.55,3618784.65,2924799.1,2824938.53,2822750.91,2524628.18,2403044.83,2398437.35,2305702.29,2261890.86,2110447.93,1954349.18,1932418.29,1843776.25,1727708.17,1585875.31,1527130.09,1522227.86,1298570.3,1288850.38,1287651.27,1282564.93,1197840.06,1196184.09,1184611.56,1176424.88,1172653.94,1162189.25,1126876.04,1121667.01,1119520.86,993661.61,953755.91,951782.93,878705.1,857839.36,773166.43,735638.8,704496.17,584955.95,491324.6,447053.32,376211.33,340166.6,286177.8,205864.26,172023.4,167939.71,20550.42,4610.0],"color":"#75b5ff"}],"stacked":false,"previewRows":10,"currency":true},
  {"title":"Annual overtime pay","kind":"line","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Citywide","data":[102399171.94,99880976.12,106891942.13,120139638.93,127017342.98,126529185.2,130690473.79,141457991.26,153220443.25,176708435.45,183319196.79],"color":"#75b5ff"},{"label":"Police","data":[61608144.93,60989917.25,66933649.87,77855435.98,77764302.51,78057696.23,72222785.03,78265402.51,88517768.46,103223537.67,101655214.5],"color":"#f89e7e"}],"stacked":false,"currency":true},
  {"title":"Police Department payroll rows","kind":"bar","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Rows","data":[3034,3114,3149,3173,3271,3142,3094,3040,3011,3491,3094],"color":"#75b5ff"}],"stacked":false},
  {"title":"Payroll rows and distinct name keys","kind":"line","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Rows","data":[21902,22046,22245,23603,23312,21858,22546,23204,25812,25530,25397],"color":"#75b5ff"},{"label":"Name keys","data":[21793,21946,22152,23508,23216,21775,22461,23125,25731,25446,25319],"color":"#f89e7e"}],"stacked":false},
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
