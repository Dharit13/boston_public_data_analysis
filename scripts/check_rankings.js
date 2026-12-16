// Executed in the browser by check_site.py. Exercise only rendered controls and
// values so off-page rows cannot make an incomplete view pass.
(toggle, [column, expected]) => {
  const controls = toggle.closest(".ranking-footer");
  const target = document.getElementById(toggle.getAttribute("aria-controls"));
  const chart = target.tagName === "CANVAS" ? Chart.getChart(target) : null;
  const [previous, next] = controls.querySelectorAll(".ranking-pages button");
  const page = controls.querySelector('input[type="number"]');
  const search = controls.querySelector('input[type="search"]');
  const total = expected.length;
  const fail = message => { throw Error(location.pathname + " " + target.id + ": " + message); };
  function entries() {
    if (chart) {
      const {labels, datasets} = chart.data;
      if (datasets.length !== 1 || datasets[0].data.length !== labels.length) fail("misaligned chart");
      if (labels.length && chart.scales.y.ticks.some((tick, i) =>
        [tick.label].flat().join("").replace(/\s/g, "") !== String(labels[i]).replace(/\s/g, ""))) {
        fail("tick labels differ from the current page");
      }
      if (labels.length) {
        const axis = chart.scales.y;
        chart.ctx.save();
        chart.ctx.font = "12px " + Chart.defaults.font.family;
        for (const tick of axis.ticks) {
          for (const line of [tick.label].flat()) {
            if (chart.ctx.measureText(line).width > axis.width) fail("label clipped: " + line);
          }
        }
        chart.ctx.restore();
      }
      return labels.map((label, i) => [label, datasets[0].data[i]]);
    }
    return Array.from(target.tBodies[0].rows, row => {
      const cell = row.cells[column];
      const raw = cell.querySelector("data")?.value ?? cell.textContent;
      return [row.cells[0].textContent, Number(raw.replace(/[$,%]/g, "").replace("−", "-"))];
    });
  }
  function check(start, size) {
    const seen = entries();
    const wanted = expected.slice(start, start + size);
    if (seen.length !== wanted.length) fail("incorrect page length at " + start);
    seen.forEach(([name, value], i) => {
      if (name !== wanted[i][0] || value !== wanted[i][1]) fail("incorrect entry at rank " + (start+i+1));
    });
  }
  if (toggle.textContent !== "Show first 10" || !search.offsetWidth) fail("missing expanded controls");
  for (let start = 0; start < total; start += 25) {
    if (start) next.click();
    check(start, 25);
    if (page.valueAsNumber !== 1 + start / 25 || previous.disabled !== !start ||
        next.disabled !== (start + 25 >= total)) fail("incorrect navigation state");
  }
  if (total > 25) {
    previous.click();
    check(25 * (Math.ceil(total / 25) - 2), 25);
    page.value = "1";
    page.dispatchEvent(new Event("change"));
    check(0, 25);
    page.value = page.max;
    page.dispatchEvent(new Event("change"));
    check(25 * Math.floor((total - 1) / 25), 25);
  }
  const type = text => {
    search.value = text;
    search.dispatchEvent(new Event("input"));
  };
  type("zzz-nonexistent-ranking-entry-zzz");
  if (entries().length || !controls.textContent.includes("No matching entries")) fail("empty search");
  // Find a non-preview label unique in this ranking, even if the final name repeats.
  const names = expected.map(([label]) => String(label).toLowerCase());
  const term = names.slice(10).reverse().find(s => s && names.filter(n => n.includes(s)).length === 1);
  if (!term) fail("no unique off-page label to check");
  type(term);
  if (page.value !== "1" || !entries().some(([name]) => name.toLowerCase() === term)) fail("off-page search");
  type("");
  check(0, 25);
}
