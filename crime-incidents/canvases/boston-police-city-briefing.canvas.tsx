// Generated from docs/crime by scripts/publish_canvases.py.
import { useState } from "react";
const page = {"title":"Boston police reports and shooting victims","subtitle":"Annual trends and partial 2026 records · City files retrieved December 16, 2026","link":"https://dharit13.github.io/boston_public_data_analysis/crime/"};
const charts: Chart[] = [
  {"title":"Police report IDs by year · possible gaps in 2024","kind":"line","labels":[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Reports","data":[87994,89486,86734,87184,70894,71721,73852,78065,79148,81225],"color":"#75b5ff"}],"stacked":false},
  {"title":"Shooting victims by outcome","kind":"bar","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Nonfatal","data":[212,188,214,155,162,230,171,148,116,107,101],"color":"#75b5ff"},{"label":"Fatal","data":[33,38,46,48,28,44,25,32,27,20,19],"color":"#f89e7e"}],"stacked":true},
  {"title":"Police reports by month · January–November","kind":"bar","labels":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov"],"series":[{"label":"2025","data":[6239,5637,6724,6449,7168,6745,7158,7365,7380,7429,6693],"color":"#75b5ff"},{"label":"2026","data":[6503,6341,7057,6901,7294,7344,7430,7549,7254,7244,6705],"color":"#f89e7e"}],"stacked":false},
  {"title":"Reports matching the custom offense rule","kind":"line","labels":[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Selected offenses","data":[3756,3633,3463,3341,2634,2287,2336,2396,2463,2213],"color":"#75b5ff"}],"stacked":false},
  {"title":"One primary report group per report ID","kind":"bar","labels":[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Service and administrative","data":[32058,34773,34430,34212,28133,30319,32937,33294,34235,36876],"color":"#75b5ff"},{"label":"Motor vehicle","data":[13275,13451,13150,13116,10303,12381,12334,12547,13056,13112],"color":"#f89e7e"},{"label":"Property crime","data":[22805,21414,20496,20604,20464,17197,16709,18882,18415,17611],"color":"#66c997"},{"label":"Selected offenses, assaults and threats","data":[12090,11995,12186,12444,8155,7904,8008,8952,8797,8110],"color":"#eed07e"},{"label":"Drugs","data":[3293,2883,3052,3020,1401,1591,1527,1866,1998,2688],"color":"#c8a2ef"},{"label":"Other crime and enforcement","data":[2769,3267,1929,2432,1485,1667,1722,1680,1800,2055],"color":"#8cdce4"},{"label":"Other","data":[1704,1703,1491,1356,953,662,615,844,847,773],"color":"#df8ba6"}],"stacked":true},
  {"title":"Descriptions mentioned in reports · flags can overlap","kind":"line","labels":[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Sick or medical","data":[6568,7219,7745,7800,8236,8129,7919,9043,8833,9717],"color":"#75b5ff"},{"label":"Investigate person","data":[5773,6667,5460,5743,5122,6841,8070,7007,7707,8946],"color":"#f89e7e"},{"label":"Shoplifting","data":[2453,2435,2696,2361,2025,2316,2234,2893,3755,4340],"color":"#66c997"}],"stacked":false},
  {"title":"2025 reports by recorded hour, including midnight","kind":"bar","labels":["00:00","01:00","02:00","03:00","04:00","05:00","06:00","07:00","08:00","09:00","10:00","11:00","12:00","13:00","14:00","15:00","16:00","17:00","18:00","19:00","20:00","21:00","22:00","23:00"],"series":[{"label":"Reports","data":[6310,1839,1587,1016,828,890,1241,2358,3389,4003,4483,4521,4947,4279,4406,4043,5127,5293,4837,4072,3736,3207,2763,2050],"color":"#75b5ff"}],"stacked":false},
  {"title":"2025 selected offenses, assaults and threats by recorded hour","kind":"bar","labels":["00:00","01:00","02:00","03:00","04:00","05:00","06:00","07:00","08:00","09:00","10:00","11:00","12:00","13:00","14:00","15:00","16:00","17:00","18:00","19:00","20:00","21:00","22:00","23:00"],"series":[{"label":"Reports","data":[704,259,258,120,78,75,114,179,225,305,333,366,449,375,441,445,522,521,510,435,433,376,342,245],"color":"#75b5ff"}],"stacked":false},
  {"title":"2025 reports by weekday","kind":"bar","labels":["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],"series":[{"label":"Reports","data":[12118,11948,12132,11555,12416,11043,10013],"color":"#75b5ff"}],"stacked":false},
  {"title":"2025 reports by month","kind":"bar","labels":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],"series":[{"label":"Reports","data":[6239,5637,6724,6449,7168,6745,7158,7365,7380,7429,6693,6238],"color":"#75b5ff"}],"stacked":false},
  {"title":"Report volume in the five districts with the most reports in 2025","kind":"line","labels":[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"D4 South End","data":[11562,11055,10767,11276,9283,9245,9592,10409,11320,12771],"color":"#75b5ff"},{"label":"B2 Roxbury","data":[13644,13833,13332,13030,10442,9929,10031,10338,10541,10855],"color":"#f89e7e"},{"label":"C11 Dorchester","data":[12038,11966,11226,11022,8992,9119,9136,9076,9283,9837],"color":"#66c997"},{"label":"A1 Downtown","data":[9338,9953,9528,9936,7013,8085,8520,9559,9345,9166],"color":"#eed07e"},{"label":"B3 Mattapan","data":[9779,10162,10177,9591,7828,7422,7316,7903,8127,8109],"color":"#c8a2ef"}],"stacked":false},
  {"title":"Shooting victims in the six highest-count districts across 2015–2025","kind":"line","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"B2 Roxbury","data":[82,76,81,65,61,78,61,39,34,35,30],"color":"#75b5ff"},{"label":"B3 Mattapan","data":[49,61,61,41,52,73,60,47,43,29,37],"color":"#f89e7e"},{"label":"C11 Dorchester","data":[40,44,54,39,24,41,28,38,26,20,17],"color":"#66c997"},{"label":"E13 Jamaica Plain","data":[29,14,18,18,18,20,13,12,12,9,6],"color":"#eed07e"},{"label":"E18 Hyde Park","data":[11,6,13,9,13,21,9,12,8,4,6],"color":"#c8a2ef"},{"label":"D4 South End","data":[17,6,11,9,6,13,6,8,6,8,6],"color":"#8cdce4"}],"stacked":false},
  {"title":"Share of shooting victims in B2, B3 and C11 (%)","kind":"line","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Percent","data":[69.8,80.1,75.4,71.4,72.1,70.1,76.0,68.9,72.0,66.1,70.0],"color":"#75b5ff"}],"stacked":false},
  {"title":"Shots-fired records without a struck victim","kind":"bar","labels":[2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Distinct IDs","data":[806,788,1073,879,819,1199,1110,743,650,538,602],"color":"#75b5ff"}],"stacked":false},
  {"title":"Citywide firearm recoveries by reported category","kind":"bar","labels":[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Crime","data":[578,472,453,559,571,636,691,611,588,590],"color":"#75b5ff"},{"label":"Safeguard","data":[178,193,223,179,234,180,195,261,320,281],"color":"#f89e7e"},{"label":"Buyback","data":[23,67,58,10,0,17,38,12,5,0],"color":"#66c997"}],"stacked":true}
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
