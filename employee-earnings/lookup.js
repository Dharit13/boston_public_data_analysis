// Source data is loaded as an external script. Insert City text as text nodes.
const unit = document.getElementById("unit");
const body = document.querySelector("#earners tbody");
for (const name of Object.keys(window.earningsLookup)) {
  unit.add(new Option(name, name));
}
function showPayments() {
  body.replaceChildren();
  for (const payment of window.earningsLookup[unit.value]) {
    const row = body.insertRow();
    for (const field of ["n", "u", "t", "tot", "rg", "ot", "dt", "qn"]) {
      const value = payment[field];
      row.insertCell().textContent = typeof value === "number" ? dollars(value) : value;
    }
  }
}
unit.addEventListener("change", showPayments);
showPayments();

for (const input of document.querySelectorAll(".search-group")) {
  const rows = input.nextElementSibling.querySelector("tbody").rows;
  input.addEventListener("input", () => {
    for (const row of rows) {
      row.hidden = !row.cells[0].textContent.toLowerCase().includes(input.value.trim().toLowerCase());
    }
  });
}
