// Generated from docs/public-works by scripts/publish_canvases.py.
const page = {"title":"Boston Public Works","subtitle":"Code Enforcement tickets by first observed status, 2008 through partial 2026. The annual series covers 2012–2025. The streetlight inventory dates to December 2016.","link":"https://dharit13.github.io/boston_public_data_analysis/public-works/"};
const charts: Chart[] = [
  {"title":"Tickets by first observed month, matching months in 2025 and 2026","kind":"line","labels":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov"],"series":[{"label":"2025","data":[4946,5910,4821,5112,4407,5625,5045,6475,5966,5057,4471],"color":"#75b5ff"},{"label":"2026","data":[5600,6183,5317,5200,5451,5281,4771,6871,6152,4785,4532],"color":"#f89e7e"}],"stacked":false},
  {"title":"Non-void tickets by first observed status year","kind":"bar","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Tickets","data":[26153,29236,41950,49009,50316,49229,51432,46214,42275,44689,48489,57066,64603,63226],"color":"#75b5ff"}],"stacked":false},
  {"title":"Tickets with each code family, 2025","kind":"bar","labels":["Trash storage and overflow","Overgrown weeds","Sidewalk snow clearance","Illegal dumping","Occupying city property","Illegal parking on property","Unregistered vehicles","Site cleanliness licenses","Dumpster permits","Snow removal from property","Missing building numbers","Graffiti","Signs","Non-emergency auto repair","Illegal vending","Refuse transport permits","Shopping carts","Sidewalk cleanliness","Failure to register","Calling out wares","Inspections","Large-building recycling"],"series":[{"label":"Tickets","data":[50433,6001,5934,2296,1638,440,396,371,215,105,85,21,21,18,16,10,6,5,2,1,1,1],"color":"#75b5ff"}],"stacked":false,"previewRows":10},
  {"title":"Assessed fines by family, 2025 (US dollars)","kind":"bar","labels":["Trash storage and overflow","Illegal dumping","Sidewalk snow clearance","Site cleanliness licenses","Occupying city property","Illegal parking on property","Overgrown weeds","Unregistered vehicles","Dumpster permits","Snow removal from property","Signs","Non-emergency auto repair","Missing building numbers","Graffiti","Illegal vending","Refuse transport permits","Failure to register","Inspections","Shopping carts","Sidewalk cleanliness","Large-building recycling","Calling out wares"],"series":[{"label":"Dollars","data":[2359425.0,586800.0,462850.0,140000.0,123100.0,103800.0,90015.0,88500.0,64500.0,7650.0,5900.0,4500.0,4250.0,3400.0,2880.0,1000.0,600.0,300.0,250.0,250.0,150.0,100.0],"color":"#75b5ff"}],"stacked":false,"previewRows":10,"currency":true},
  {"title":"Five most common families across 2012–2025, tickets per year","kind":"line","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Trash storage and overflow","data":[22545,22494,35781,36258,39815,35909,41251,37391,34586,36092,39227,48862,53864,50433],"color":"#75b5ff"},{"label":"Overgrown weeds","data":[3086,3277,4215,6264,6432,6331,4883,3891,4985,4305,4117,5447,5235,6001],"color":"#f89e7e"},{"label":"Sidewalk snow clearance","data":[72,3272,1574,6194,3514,5271,3295,3388,1759,2523,3640,791,3370,5934],"color":"#66c997"},{"label":"Illegal dumping","data":[701,649,1867,1705,1382,997,1440,1077,1023,2008,2181,2359,2408,2296],"color":"#eed07e"},{"label":"Occupying city property","data":[451,483,597,457,465,585,979,663,310,798,855,905,1125,1638],"color":"#c8a2ef"}],"stacked":false},
  {"title":"Leading ZIP-based areas by 2025 tickets","kind":"bar","labels":["Dorchester","South Boston","Brighton","Back Bay / Bay Village","East Boston","Allston","South End","Roxbury","Mattapan","Mission Hill / Roxbury","North End","West End / Beacon Hill"],"series":[{"label":"Tickets","data":[12524,4933,4402,4399,4187,3333,3068,2867,2811,2779,2740,2487],"color":"#75b5ff"}],"stacked":false,"previewRows":10},
  {"title":"Most frequent street names on 2025 tickets","kind":"bar","labels":["Washington","Newbury","Beacon","Boylston","Commonwealth","Tremont","Blue Hill","Dorchester","Massachusetts","Columbus","Marlborough","Foster"],"series":[{"label":"Tickets","data":[1407,1103,1063,1039,954,783,742,675,651,601,554,536],"color":"#75b5ff"}],"stacked":false,"previewRows":10},
  {"title":"Eight ZIP-based areas with the most open tickets at the snapshot","kind":"bar","labels":["Dorchester","Brighton","Allston","South Boston","Back Bay / Bay Village","Mission Hill / Roxbury","Mattapan","East Boston"],"series":[{"label":"Open tickets","data":[26960,8131,7778,7622,7272,6818,6261,6235],"color":"#75b5ff"}],"stacked":false},
  {"title":"Hour of first status, 2025","kind":"bar","labels":["00:00","01:00","02:00","03:00","04:00","05:00","06:00","07:00","08:00","09:00","10:00","11:00","12:00","13:00","14:00","15:00","16:00","17:00","18:00","19:00","20:00","21:00","22:00","23:00"],"series":[{"label":"Tickets","data":[2031,1932,1796,1623,908,760,3081,7210,6778,6120,6623,5170,5882,3143,2208,2616,2154,617,43,5,20,38,782,1686],"color":"#75b5ff"}],"stacked":false},
  {"title":"Weekday of first status, 2025","kind":"bar","labels":["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],"series":[{"label":"Tickets","data":[12140,12538,12301,10578,4980,4153,6536],"color":"#75b5ff"}],"stacked":false},
  {"title":"Month of first status, 2025","kind":"bar","labels":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],"series":[{"label":"Tickets","data":[4946,5910,4821,5112,4407,5625,5045,6475,5966,5057,4471,5391],"color":"#75b5ff"}],"stacked":false},
  {"title":"Work-zone entries by project category","kind":"bar","labels":["MAINTENANCE","NEW CONDUIT AND/OR MAIN","EMERGENCY","Unspecified","SERVICE","CAPITAL","SINKHOLE","TEST PITS","DRILLING","NEW DRAIN LINE SERVICE CONNECTION","NEW SEWER LINE SERVICE CONNECTION"],"series":[{"label":"Report rows","data":[193,153,152,103,99,12,6,4,2,1,1],"color":"#75b5ff"}],"stacked":false,"previewRows":10},
  {"title":"Work-zone entries by neighborhood","kind":"bar","labels":["ALLSTON/BRIGHTON","SOUTH DORCHESTER/MATTAPAN","NORTH DORCHESTER","WEST ROXBURY/ROSLINDALE","SOUTH BOSTON","SOUTH END/BACK BAY","EAST BOSTON","ROXBURY","MISSION HILL/FENWAY","JAMAICA PLAIN","BOSTON PROPER","NORTH END/BEACON HILL","HYDE PARK","CHARLESTOWN"],"series":[{"label":"Report rows","data":[77,71,69,65,62,61,59,56,51,44,40,26,25,20],"color":"#75b5ff"}],"stacked":false,"previewRows":10}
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
