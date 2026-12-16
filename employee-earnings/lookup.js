// Filter the single citywide ranking so every selection keeps the same tie order.
const unit = document.getElementById("unit");
const earningsTable = document.querySelector("#earners table");
const educationUnits = new Set(window.earningsLookup.educationUnits);
const reportingUnits = new Set(window.earningsLookup.payments.map(p => p.u));
for (const name of ["Citywide", "Education", ...Array.from(reportingUnits).sort()]) {
  unit.add(new Option(name, name));
}

function paymentsFor(name) {
  const { payments } = window.earningsLookup;
  if (name === "Citywide") return payments;
  if (name === "Education") return payments.filter(p => educationUnits.has(p.u));
  return payments.filter(p => p.u === name);
}

function showPayments() {
  const rows = paymentsFor(unit.value).map(p => [
    p.n, p.u, p.t, p.tot, p.rg, p.ot, p.dt, p.qn,
  ]);
  replaceRankingRows(earningsTable, rows);
}
unit.addEventListener("change", showPayments);
showPayments();
