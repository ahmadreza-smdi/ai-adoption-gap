"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const {words, cells, sources} = JSON.parse($("data").textContent);
  const sizeKeys = ["10-49","50-249","GE250","10-249","GE10"];
  const bandNames = ["small","medium","large","both","all"];
  const range = ["10–49","50–249","250+","10–249","10+"];
  const el = (tag, text) => {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    return node;
  };
  function localize() {
    const lang = $("lang").value, t = words[lang];
    const geo = $("geo").value || "BE", year = $("year").value || "2026";
    document.documentElement.lang = lang;
    document.documentElement.dir = ["fa","ar"].includes(lang) ? "rtl" : "ltr";
    document.title = t.title + " | " + t.name;
    document.querySelectorAll("[data-k]").forEach(node => {node.textContent = t[node.dataset.k];});
    $("geo").replaceChildren(...Object.entries(t.places).map(([v,n]) => new Option(n,v)));
    $("geo").value = geo;
    $("year").replaceChildren(...["2026","2025","2024"].map(v =>
      new Option(v.replace(/\d/g, d => t.digits[d]),v)));
    $("year").value = year;
    render();
  }
  function render() {
    const t = words[$("lang").value], place = $("geo").value, year = $("year").value;
    const numbers = v => String(v).replace(/\d/g, d => t.digits[d]).replace(".", t.decimal);
    const pct = (v, p=1) => v == null ? t.missing : numbers((v/10).toFixed(p)) + t.percent;
    const count = $("people").value.trim().replace(/[۰-۹٠-٩]/g,d=>"۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩".indexOf(d)%10);
    const n = Number(count), okay = /^\d+$/.test(count) && Number.isSafeInteger(n) && n > 0;
    $("people").setAttribute("aria-invalid", String(!okay));
    const selected = n < 50 ? 0 : n < 250 ? 1 : 2;
    const results = cells[place][year];
    const rate = i => results[i][0];
    const category = i => rate(i) === null ? "missing" : rate(i)>500 ? "above" : rate(i)<500 ? "below" : "half";
    const band = i => {
      const node = el("span", t[bandNames[i]]+" ");
      const code = el("bdi", numbers(range[i]));
      code.dir = "ltr";node.append(code);
      return node;
    };
    const area = $("answer");
    area.replaceChildren(el("h2",t.places[place]+" · "+numbers(year)));
    if (!okay || n < 10) {
      area.append(el("strong",okay?t.micro:t.invalid));
    } else {
      const p=el("p",t.match+" · ");
      p.append(band(selected));
      area.append(p,el("strong",pct(rate(selected))));
      if (rate(selected)!==null) area.append(el("p",t[category(selected)]));
      if (results[selected][1]) area.append(el("p",t[results[selected][1]]));
    }
    const table=$("rows");
    table.replaceChildren();
    for(let i=0;i<5;i++){
      const row=el("tr");row.dataset.size=sizeKeys[i];
      if (okay && n>=10 && i===selected) row.className="current";
      const head=el("th");head.scope="row";head.append(band(i));
      const data=el("td",pct(rate(i)));
      if (results[i][1]) data.append(el("small", t[results[i][1]]));
      row.append(head,data);table.append(row);
    }
    $("mean").textContent=rate(1)===null || results[0][1] ? "" : t.mean+" · "+pct((rate(0)+rate(1))/2,2);
    $("alert").textContent=place==="EU27_2020"?t.aggregate:"";
    $("source").href=sources[place];
    $("study").href=t.url+"#country-"+(place==="EU27_2020"?"eu":place.toLowerCase());
    $("app").hidden=false;
  }
  $("lang").addEventListener("change",localize);
  $("geo").addEventListener("change",render);
  $("year").addEventListener("change",render);
  $("people").addEventListener("input",render);
  localize();
})();
