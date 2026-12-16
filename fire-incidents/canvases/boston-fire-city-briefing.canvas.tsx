// Generated from docs/fire by scripts/publish_canvases.py.
import { useState } from "react";
const page = {"title":"Boston fire incidents and estimated losses","subtitle":"Annual trends for 2012–2024 and partial 2025–2026 records · City files retrieved December 16, 2026","link":"https://dharit13.github.io/boston_public_data_analysis/fire/"};
const charts: Chart[] = [
  {"title":"Primary incidents by year","kind":"line","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024],"series":[{"label":"Primary incidents","data":[37290,39356,40975,46147,45871,46119,49183,48694,43758,48062,53174,57952,59890],"color":"#75b5ff"}],"stacked":false},
  {"title":"Fires and the building-fire subset","kind":"line","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024],"series":[{"label":"All fires","data":[5609,5751,5638,5935,5976,5433,4782,4445,4591,3862,4284,3827,3697],"color":"#75b5ff"},{"label":"Building fires (111)","data":[491,479,448,427,474,405,378,374,361,369,348,304,352],"color":"#f89e7e"}],"stacked":false},
  {"title":"Mapped incident IDs · April–November 2026","kind":"bar","labels":["Apr","May","Jun","Jul","Aug","Sep","Oct","Nov"],"series":[{"label":"Incident IDs","data":[4002,4890,4852,5555,5259,5377,5189,4698],"color":"#75b5ff"}],"stacked":false},
  {"title":"Incident counts by NFIRS group","kind":"bar","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024],"series":[{"label":"False alarm / false call","data":[12264,13598,13997,14794,15281,15899,17564,17977,15856,17767,19381,20740,21675],"color":"#75b5ff"},{"label":"Service call","data":[9147,10000,10852,13422,11632,11721,14275,14213,13629,16308,19702,25027,25853],"color":"#f89e7e"},{"label":"Good intent","data":[6406,6290,7051,8199,7688,8285,8395,8585,6848,7625,7092,5711,6299],"color":"#66c997"},{"label":"Hazardous condition","data":[3746,3591,3276,3615,3899,3733,3851,3243,2615,2274,2472,2348,2128],"color":"#eed07e"},{"label":"Fire","data":[5609,5751,5638,5935,5976,5433,4782,4445,4591,3862,4284,3827,3697],"color":"#c8a2ef"},{"label":"Explosion / overpressure (no fire)","data":[49,55,58,41,58,47,35,37,34,40,44,40,34],"color":"#8cdce4"},{"label":"Severe weather","data":[18,9,14,15,20,32,33,11,59,29,8,21,8],"color":"#df8ba6"},{"label":"Special incident","data":[51,62,89,126,1317,969,248,183,126,157,191,238,196],"color":"#b9bfcb"}],"stacked":true},
  {"title":"Primary incidents by alarm hour · 2024","kind":"bar","labels":["00:00","01:00","02:00","03:00","04:00","05:00","06:00","07:00","08:00","09:00","10:00","11:00","12:00","13:00","14:00","15:00","16:00","17:00","18:00","19:00","20:00","21:00","22:00","23:00"],"series":[{"label":"Count","data":[1746,1534,1326,1112,1029,1193,1458,1956,2524,2889,3255,3641,3519,3383,3383,3227,3418,3151,3179,3087,2862,2612,2426,1980],"color":"#75b5ff"}],"stacked":false},
  {"title":"Fires by alarm hour · 2024","kind":"bar","labels":["00:00","01:00","02:00","03:00","04:00","05:00","06:00","07:00","08:00","09:00","10:00","11:00","12:00","13:00","14:00","15:00","16:00","17:00","18:00","19:00","20:00","21:00","22:00","23:00"],"series":[{"label":"Count","data":[100,66,44,40,43,42,59,81,107,155,159,184,222,222,228,223,235,234,285,278,225,203,144,118],"color":"#75b5ff"}],"stacked":false},
  {"title":"Primary incidents by weekday · 2024","kind":"bar","labels":["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],"series":[{"label":"Count","data":[8628,8882,8652,8696,8763,8385,7884],"color":"#75b5ff"}],"stacked":false},
  {"title":"Primary incidents by month · 2024","kind":"bar","labels":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],"series":[{"label":"Count","data":[4721,3940,4458,4323,4932,5470,5695,5666,5288,5400,4859,5138],"color":"#75b5ff"}],"stacked":false},
  {"title":"Fires in the five highest-count areas for 2012–2024","kind":"line","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024],"series":[{"label":"Dorchester","data":[1178,1229,1294,1379,1335,1247,1147,1049,1107,892,990,889,830],"color":"#75b5ff"},{"label":"Fenway / Longwood / Kenmore","data":[692,723,609,647,583,568,464,495,408,369,393,361,308],"color":"#f89e7e"},{"label":"Roxbury","data":[583,569,561,604,557,521,471,441,421,353,406,379,356],"color":"#66c997"},{"label":"Allston-Brighton","data":[540,508,552,624,572,498,434,390,438,355,380,346,320],"color":"#eed07e"},{"label":"Downtown core","data":[414,463,401,418,506,422,351,293,279,240,278,226,242],"color":"#c8a2ef"}],"stacked":false},
  {"title":"Primary incidents in the five highest-count areas for 2012–2024","kind":"line","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024],"series":[{"label":"Dorchester","data":[6750,7313,7332,8193,8852,8544,8534,8476,8093,9123,9742,10832,10919],"color":"#75b5ff"},{"label":"Downtown core","data":[4325,4858,5385,6219,5844,5628,6057,6214,4646,5495,6197,6901,7109],"color":"#f89e7e"},{"label":"Roxbury","data":[3279,3180,3187,3908,3976,4066,4304,4072,3936,4071,4712,5333,5804],"color":"#66c997"},{"label":"Fenway / Longwood / Kenmore","data":[3685,3804,3689,3937,4040,4092,4386,4310,3145,3583,4108,4555,4422],"color":"#eed07e"},{"label":"Allston-Brighton","data":[3053,3023,3346,3765,3488,3725,3818,3657,3525,3778,3940,4332,4669],"color":"#c8a2ef"}],"stacked":false},
  {"title":"Building fires in the five highest-count areas for 2012–2024","kind":"line","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024],"series":[{"label":"Dorchester","data":[132,139,126,116,131,121,121,97,121,124,107,92,92],"color":"#75b5ff"},{"label":"Roxbury","data":[53,49,37,35,42,41,38,49,37,26,32,30,40],"color":"#f89e7e"},{"label":"Allston-Brighton","data":[40,41,32,32,37,26,25,20,34,32,29,29,30],"color":"#66c997"},{"label":"Jamaica Plain","data":[32,31,26,28,35,22,22,40,20,23,22,17,30],"color":"#eed07e"},{"label":"Downtown core","data":[29,35,25,36,50,22,23,26,14,25,11,13,27],"color":"#c8a2ef"}],"stacked":false},
  {"title":"Confined cooking and building fires by individual code","kind":"line","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024],"series":[{"label":"Confined cooking (113)","data":[3319,3453,3536,3440,3398,3431,3124,2880,2599,2289,2304,2290,2174],"color":"#75b5ff"},{"label":"Building (111)","data":[491,479,448,427,474,405,378,374,361,369,348,304,352],"color":"#f89e7e"}],"stacked":false},
  {"title":"Fires by broader group","kind":"bar","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024],"series":[{"label":"Confined / contained fire (mostly cooking)","data":[3596,3719,3742,3625,3578,3626,3310,3080,2805,2448,2475,2482,2355],"color":"#75b5ff"},{"label":"Building / structure fire","data":[521,507,460,466,497,424,394,400,393,404,384,328,370],"color":"#f89e7e"},{"label":"Outside trash / dumpster","data":[564,512,449,543,606,503,362,449,616,449,532,457,432],"color":"#66c997"},{"label":"Vegetation / brush / grass","data":[457,489,482,810,837,459,303,241,515,307,640,292,304],"color":"#eed07e"},{"label":"Vehicle fire","data":[273,292,294,305,248,216,235,193,176,178,180,190,156],"color":"#c8a2ef"},{"label":"Other outside fire","data":[96,101,87,74,85,75,72,79,79,73,66,73,79],"color":"#8cdce4"},{"label":"Other fire","data":[102,131,124,112,125,130,106,3,7,3,7,5,1],"color":"#df8ba6"}],"stacked":true},
  {"title":"Estimated loss by year · nominal dollars","kind":"bar","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024],"series":[{"label":"All incidents","data":[53279010,48029760,38568995,28637490,47781692,74681726,35728559,51228849,34758722,38677838,41095470,34949348,44875092],"color":"#75b5ff"},{"label":"Building fires","data":[49648847,33689901,34627377,25028722,43360600,71038590,32811501,46802816,32563991,35848201,37201465,29964820,41353745],"color":"#f89e7e"}],"stacked":false,"currency":true},
  {"title":"Cumulative estimated loss · nominal dollars","kind":"line","labels":[2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024],"series":[{"label":"All incidents","data":[53279010,101308770,139877765,168515255,216296947,290978673,326707232,377936081,412694803,451372641,492468111,527417459,572292551],"color":"#75b5ff"}],"stacked":false,"currency":true}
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
