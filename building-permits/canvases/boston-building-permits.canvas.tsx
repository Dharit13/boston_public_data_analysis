// Generated from docs/building-permits by scripts/publish_canvases.py.
const page = {"title":"Boston building permits and zoning appeals","subtitle":"Permits issued in 2012–2025 · Zoning appeals from 2013 · August 2026 extracts","link":"https://dharit13.github.io/boston_public_data_analysis/building-permits/"};
const charts: Chart[] = [
  {"title":"Unique permits issued by year","kind":"line","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Permits","data":[38477,40670,43758,43533,44703,45029,43919,45291,32112,37897,39918,38546,37345,36801],"color":"#75b5ff"}],"stacked":false},
  {"title":"Declared value in nominal billions of dollars","kind":"line","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"All permits","data":[5.468,5.896,6.893,8.615,8.822,10.869,10.066,11.091,8.56,11.795,16.632,17.663,13.101,12.463],"color":"#75b5ff"},{"label":"Excluding certificates","data":[4.901,3.663,4.338,5.366,4.77,6.523,5.131,7.48,5.709,5.181,9.536,9.564,5.729,5.668],"color":"#f89e7e"}],"stacked":false},
  {"title":"Contribution of occupancy certificates in nominal billions of dollars","kind":"bar","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Certificates","data":[0.568,2.233,2.555,3.25,4.053,4.346,4.935,3.61,2.85,6.614,7.096,8.1,7.373,6.795],"color":"#75b5ff"},{"label":"Remaining permits","data":[4.901,3.663,4.338,5.366,4.77,6.523,5.131,7.48,5.709,5.181,9.536,9.564,5.729,5.668],"color":"#f89e7e"}],"stacked":true},
  {"title":"Annual permits by type","kind":"bar","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Short Form Bldg Permit","data":[10657,11298,11719,12536,12235,12192,12096,12372,8979,12075,11819,11670,11714,11442],"color":"#75b5ff"},{"label":"Electrical Permit","data":[7667,8162,8915,8881,9136,9071,9580,9782,7084,8731,9365,9057,9096,8615],"color":"#f89e7e"},{"label":"Plumbing Permit","data":[5457,5659,6144,5663,5969,6367,5901,6352,4334,4987,5447,5261,5081,4995],"color":"#66c997"},{"label":"Gas Permit","data":[4167,4300,4839,4266,4422,4807,4329,4759,3242,3519,3730,3375,3056,2943],"color":"#eed07e"},{"label":"Electrical Low Voltage","data":[3430,3596,4012,3917,4098,3683,3229,3386,2403,2190,2382,2148,2081,1967],"color":"#c8a2ef"},{"label":"Long Form/Alteration Permit","data":[2569,2984,2951,3190,3168,2969,3021,3021,2217,2426,2718,2808,2383,2889],"color":"#8cdce4"},{"label":"Electrical Fire Alarms","data":[1993,2177,2415,2344,2669,2773,2714,2663,1859,1745,1898,1785,1755,1665],"color":"#df8ba6"},{"label":"Certificate of Occupancy","data":[1414,1339,1485,1521,1734,1838,1669,1582,1121,1260,1395,1323,1215,1199],"color":"#b9bfcb"},{"label":"Other types","data":[1123,1155,1278,1215,1272,1329,1380,1374,873,964,1164,1119,964,1086],"color":"#e78c49"}],"stacked":true},
  {"title":"Most frequent permit types in 2025","kind":"bar","labels":["Short Form Bldg Permit","Electrical Permit","Plumbing Permit","Gas Permit","Long Form/Alteration Permit","Electrical Low Voltage","Electrical Fire Alarms","Certificate of Occupancy","Electrical Temporary Service","Amendment to a Long Form","Erect/New Construction","Use of Premises"],"series":[{"label":"Permits","data":[11442.0,8615.0,4995.0,2943.0,2889.0,1967.0,1665.0,1199.0,410.0,393.0,210.0,50.0],"color":"#75b5ff"}],"stacked":false},
  {"title":"Permits by recorded occupancy group in 2025","kind":"bar","labels":["1–2 family","Commercial","Multifamily","1–3 family","Mixed","Other","1–4 family","Vacant land"],"series":[{"label":"Permits","data":[14501.0,9924.0,4480.0,3693.0,1511.0,1284.0,1181.0,227.0],"color":"#75b5ff"}],"stacked":false},
  {"title":"Declared value by occupancy in 2025, millions of dollars","kind":"bar","labels":["Commercial","Mixed","Multifamily","Other","1–2 family","1–3 family","1–4 family","Vacant land"],"series":[{"label":"$ millions","data":[6084.858,2469.198,1719.972,1080.898,797.416,207.761,90.649,12.254],"color":"#75b5ff"}],"stacked":false},
  {"title":"Leading ZIP areas for 2025 permit issues","kind":"bar","labels":["Dorchester","Back Bay / Bay Village","Jamaica Plain","Hyde Park","West Roxbury","Roslindale","South Boston","East Boston","Brighton","South End","Fenway / Longwood","Financial District / Waterfront"],"series":[{"label":"Permits","data":[4779.0,2694.0,2275.0,2263.0,2208.0,1995.0,1851.0,1741.0,1622.0,1468.0,1461.0,1321.0],"color":"#75b5ff"}],"stacked":false},
  {"title":"Status of 2025 permits at extraction","kind":"bar","labels":["Closed","Open"],"series":[{"label":"Permits","data":[19251.0,17550.0],"color":"#75b5ff"}],"stacked":false},
  {"title":"2025 permits issued by recorded hour","kind":"bar","labels":["00:00","01:00","02:00","03:00","04:00","05:00","06:00","07:00","08:00","09:00","10:00","11:00","12:00","13:00","14:00","15:00","16:00","17:00","18:00","19:00","20:00","21:00","22:00","23:00"],"series":[{"label":"Permits","data":[282,259,145,97,131,92,33,28,76,177,407,1014,3212,4273,4492,4577,4190,3388,3400,3079,1733,871,547,298],"color":"#75b5ff"}],"stacked":false},
  {"title":"2025 permits issued by weekday","kind":"bar","labels":["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],"series":[{"label":"Permits","data":[6781,8115,7720,7315,6387,309,174],"color":"#75b5ff"}],"stacked":false},
  {"title":"2025 permits issued by month","kind":"bar","labels":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],"series":[{"label":"Permits","data":[2993,2415,2975,2824,3016,2932,3513,3453,3224,3879,2795,2782],"color":"#75b5ff"}],"stacked":false},
  {"title":"Appeals and tracker rows by recorded year","kind":"line","labels":[2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"series":[{"label":"Distinct appeals","data":[257,792,938,1027,932,1178,1094,781,861,1139,797,704,783],"color":"#75b5ff"},{"label":"Tracker rows","data":[350,1167,1399,1528,1445,1787,1616,1164,1189,1447,1086,883,906],"color":"#f89e7e"}],"stacked":false},
  {"title":"Decisions on all 11,695 dated appeals, including partial 2026","kind":"bar","labels":["Approved","No decision recorded","Denied","Withdrawn","Void"],"series":[{"label":"Appeals","data":[8741.0,1350.0,1240.0,356.0,8.0],"color":"#75b5ff"}],"stacked":false},
  {"title":"Leading zoning districts in 2025","kind":"bar","labels":["Dorchester Neighborhood","Jamaica Plain Neighborhood","South Boston Neighborhood","Hyde Park Neighborhood","Roxbury Neighborhood","West Roxbury Neighborhood","Allston/Brighton Neighborhood","Roslindale Neighborhood"],"series":[{"label":"Appeals","data":[127.0,63.0,62.0,58.0,56.0,53.0,51.0,51.0],"color":"#75b5ff"}],"stacked":false}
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
