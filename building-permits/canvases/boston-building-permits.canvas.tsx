// Generated from docs/building-permits by scripts/publish_canvases.py.
import { useState } from "react";
const page = {"title":"Boston building permits and zoning appeals","subtitle":"Permits issued in 2012–2025 · Zoning appeals from 2013 · December 2026 extracts","link":"https://dharit13.github.io/boston_public_data_analysis/building-permits/"};
const charts: Chart[] = [
  {"title":"Unique permits issued by year","kind":"line","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Permits","data":[38467,40663,43744,43519,44689,45019,43912,45284,32098,37883,39910,38514,37309,36774],"color":"#75b5ff"}],"stacked":false},
  {"title":"Declared value in nominal dollars","kind":"line","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"All permits","data":[5468218165.64,5895945955.3,6892594942.14,8615235347.84,8822435139.92,10869255026.81,10066262877.04,11090712205.67,8559577890.71,11795178982.91,16631939203.86,17662926266.12,13101039623.14,12467275466.46],"color":"#75b5ff"},{"label":"Excluding certificates","data":[4900710393.39,3662770569.1,4337636576.98,5365438840.63,4769686688.83,6523395390.44,5131412747.91,7480393215.6,5709109168.8,5180811598.96,9535767006.08,9563173534.53,5728046703.06,5673082649.15],"color":"#f89e7e"}],"stacked":false,"currency":true},
  {"title":"Contribution of occupancy certificates in nominal dollars","kind":"bar","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Certificates","data":[567507772.25,2233175386.2,2554958365.16,3249796507.21,4052748451.09,4345859636.37,4934850129.13,3610318990.07,2850468721.91,6614367383.95,7096172197.78,8099752731.59,7372992920.08,6794192817.31],"color":"#75b5ff"},{"label":"Remaining permits","data":[4900710393.39,3662770569.1,4337636576.98,5365438840.63,4769686688.83,6523395390.44,5131412747.91,7480393215.6,5709109168.8,5180811598.96,9535767006.08,9563173534.53,5728046703.06,5673082649.15],"color":"#f89e7e"}],"stacked":true,"currency":true},
  {"title":"Annual permits by type, eight most common across 2012–2025 and all others","kind":"bar","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Short Form Bldg Permit","data":[10656,11297,11719,12535,12234,12192,12095,12372,8978,12075,11819,11667,11711,11437],"color":"#75b5ff"},{"label":"Electrical Permit","data":[7663,8159,8908,8874,9129,9067,9579,9779,7080,8719,9362,9046,9083,8603],"color":"#f89e7e"},{"label":"Plumbing Permit","data":[5454,5659,6143,5663,5969,6366,5900,6352,4334,4987,5447,5260,5077,4990],"color":"#66c997"},{"label":"Gas Permit","data":[4167,4300,4839,4266,4421,4807,4329,4758,3242,3520,3730,3374,3051,2942],"color":"#eed07e"},{"label":"Electrical Low Voltage","data":[3429,3594,4009,3914,4094,3682,3228,3385,2396,2188,2380,2138,2075,1967],"color":"#c8a2ef"},{"label":"Long Form/Alteration Permit","data":[2569,2984,2951,3190,3168,2969,3021,3021,2217,2425,2718,2808,2383,2888],"color":"#8cdce4"},{"label":"Electrical Fire Alarms","data":[1993,2176,2412,2342,2668,2773,2712,2661,1857,1745,1896,1780,1751,1665],"color":"#df8ba6"},{"label":"Certificate of Occupancy","data":[1414,1339,1485,1520,1734,1838,1669,1582,1121,1260,1395,1323,1215,1198],"color":"#b9bfcb"},{"label":"Other types","data":[1122,1155,1278,1215,1272,1325,1379,1374,873,964,1163,1118,963,1084],"color":"#e78c49"}],"stacked":true},
  {"title":"Permits issued by type in 2025","kind":"bar","labels":["Short Form Bldg Permit","Electrical Permit","Plumbing Permit","Gas Permit","Long Form/Alteration Permit","Electrical Low Voltage","Electrical Fire Alarms","Certificate of Occupancy","Electrical Temporary Service","Amendment to a Long Form","Erect/New Construction","Use of Premises","Foundation Permit"],"series":[{"label":"Permits","data":[11437,8603,4990,2942,2888,1967,1665,1198,410,393,210,48,23],"color":"#75b5ff"}],"stacked":false,"previewRows":10},
  {"title":"Permits by recorded occupancy group in 2025","kind":"bar","labels":["1–2 family","Commercial","Multifamily","1–3 family","Mixed","Other","1–4 family","Vacant land","Unreported"],"series":[{"label":"Permits","data":[14489,9920,4476,3690,1510,1270,1180,227,12],"color":"#75b5ff"}],"stacked":false},
  {"title":"Declared value by occupancy in 2025, dollars","kind":"bar","labels":["Commercial","Mixed","Multifamily","Other","1–2 family","1–3 family","Unreported","1–4 family","Vacant land"],"series":[{"label":"Declared value","data":[6084122677.32,2474852663.73,1719100995.72,956921620.38,797299987.95,208166550.98,123908517.0,90648645.3,12253808.08],"color":"#75b5ff"}],"stacked":false,"currency":true},
  {"title":"Permits issued by ZIP-based area in 2025","kind":"bar","labels":["Dorchester","Back Bay / Bay Village","Jamaica Plain","Hyde Park","West Roxbury","Roslindale","South Boston","East Boston","Brighton","South End","Fenway / Longwood","Financial District / Waterfront","Mattapan","Charlestown","Roxbury","Seaport / Fort Point","Fenway / Kenmore","West End / Beacon Hill","Allston","Beacon Hill / Downtown","Downtown / North End","Chinatown / Leather District","Mission Hill / Roxbury","North End"],"series":[{"label":"Permits","data":[5740,2692,2275,2261,2208,1994,1850,1736,1622,1468,1460,1320,1217,1171,1157,1108,980,947,917,746,532,503,377,314],"color":"#75b5ff"}],"stacked":false,"previewRows":10},
  {"title":"Status of 2025 permits at extraction","kind":"bar","labels":["Closed","Open"],"series":[{"label":"Permits","data":[19967,16807],"color":"#75b5ff"}],"stacked":false},
  {"title":"2025 permits issued by recorded hour","kind":"bar","labels":["00:00","01:00","02:00","03:00","04:00","05:00","06:00","07:00","08:00","09:00","10:00","11:00","12:00","13:00","14:00","15:00","16:00","17:00","18:00","19:00","20:00","21:00","22:00","23:00"],"series":[{"label":"Permits","data":[281,259,145,97,131,91,33,28,76,177,407,1014,3210,4270,4486,4575,4187,3385,3398,3078,1732,870,546,298],"color":"#75b5ff"}],"stacked":false},
  {"title":"2025 permits issued by weekday","kind":"bar","labels":["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],"series":[{"label":"Permits","data":[6777,8109,7716,7306,6383,309,174],"color":"#75b5ff"}],"stacked":false},
  {"title":"2025 permits issued by month","kind":"bar","labels":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],"series":[{"label":"Permits","data":[2989,2414,2971,2824,3014,2932,3510,3449,3220,3875,2794,2782],"color":"#75b5ff"}],"stacked":false},
  {"title":"Appeals and tracker rows by recorded year","kind":"line","labels":[2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Distinct appeals","data":[257,792,938,1027,932,1178,1094,781,861,1139,797,704,783],"color":"#75b5ff"},{"label":"Tracker rows","data":[350,1167,1399,1528,1445,1789,1620,1164,1197,1460,1100,911,923],"color":"#f89e7e"}],"stacked":false},
  {"title":"Decisions on all 11,850 dated appeals, including partial 2026","kind":"bar","labels":["Approved","No decision recorded","Denied","Withdrawn","Void"],"series":[{"label":"Appeals","data":[8851,1382,1243,366,8],"color":"#75b5ff"}],"stacked":false},
  {"title":"Appeals by zoning district in 2025","kind":"bar","labels":["Dorchester Neighborhood","Jamaica Plain Neighborhood","South Boston Neighborhood","Hyde Park Neighborhood","Roxbury Neighborhood","West Roxbury Neighborhood","Allston/Brighton Neighborhood","Roslindale Neighborhood","South End Neighborhood","Boston Proper","East Boston Neighborhood","Greater Mattapan Neighborhood","Charlestown Neighborhood","North End Neighborhood","Mission Hill Neighborhood","Government Center/Markets","Fenway Neighborhood","South Boston","Chinatown","Bay Village Neighborhood","Bulfinch Triangle","Audbon Circle Neighborhood","Huntington Avenue/Prudential Center","Midtown Cultural","Newmarket Industrial Commercial Neighborhood District","Leather District","Harborpark: Charlestown Waterfront","Harborpark: Fort Point Waterfront"],"series":[{"label":"Appeals","data":[127,63,62,58,56,53,51,51,43,34,33,30,26,22,15,10,9,7,6,4,4,3,3,3,3,2,1,1],"color":"#75b5ff"}],"stacked":false,"previewRows":10}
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
