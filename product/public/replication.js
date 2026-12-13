import nextTest from "./extension.js";
// Read-only study. A link encodes only a slice and a reference row.
// Public study data is independent of any notes or live workspace inputs.
const spec = {
  title: "Does knowing the course improve a four-week forecast?",
  answer:
    "For 9,636 learners, course context lowered prediction error in 9 of 9 matched classes. Yet February’s BBB forecast still overestimated the risk of failure or withdrawal by 9.8 percentage points.",
  metric: "Brier loss saved × 1,000 · higher is better",
  digits: 2,
  unit: "",
  method:
    "Use activity through day 27 to forecast withdrawal or failure. Fit on 2013 and test on different learners in the same 2014 intake. Course estimates borrow 25 observations from the pooled activity band. A positive forecast gap means overprediction. Intervals cover the paired change in loss, conditional on each fitted model.",
  boundary:
    "The records describe Open University cohorts. A better forecast does not measure the impact of tutoring or the exercises on this site.",
  source: "Open University Learning Analytics Dataset · UCI (CC BY 4.0)",
  sourceUrl: "https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset",
  tag: "9 course runs",
  teaser: "Why did a better forecast still overstate student risk by 9.8 points?",
  action: "Inspect courses",
  filter: "Weight borrowed",
  accent: "#82320e",
  tint: "#fae7d8",
  reading:
    "Average error can fall while a forecast still overpredicts risk in one course. Each row compares the same learners. The main estimate borrows 25 observations.",
  key: "education",
  code: "https://github.com/limingrui679-design/business-reasoning-studio/tree/main/product/validation/replication",
  views: [
    {
      name: "25 pooled observations",
      rows: [
        [
          "Feb · BBB",
          16.71549,
          "1,218 learners · forecast gap +9.8 pp · 95% CI 13.0 to 20.5",
          [12.97, 20.461],
        ],
        [
          "Feb · DDD",
          0.31059,
          "911 learners · forecast gap +3.8 pp · 95% CI -4.4 to 5.0",
          [-4.378, 4.999],
        ],
        [
          "Feb · FFF",
          0.90805,
          "1,182 learners · forecast gap -0.1 pp · 95% CI -0.2 to 2.0",
          [-0.227, 2.043],
        ],
        [
          "Oct · AAA",
          4.09926,
          "317 learners · forecast gap +1.4 pp · 95% CI -6.5 to 14.7",
          [-6.506, 14.705],
        ],
        [
          "Oct · BBB",
          9.18504,
          "1,691 learners · forecast gap +6.6 pp · 95% CI 7.0 to 11.4",
          [6.976, 11.394],
        ],
        [
          "Oct · DDD",
          3.86726,
          "1,204 learners · forecast gap +3.5 pp · 95% CI -1.7 to 9.4",
          [-1.693, 9.428],
        ],
        [
          "Oct · EEE",
          11.89547,
          "786 learners · forecast gap +2.7 pp · 95% CI 7.4 to 16.4",
          [7.434, 16.357],
        ],
        [
          "Oct · FFF",
          3.91831,
          "1,615 learners · forecast gap +4.3 pp · 95% CI -0.4 to 8.2",
          [-0.352, 8.189],
        ],
        [
          "Oct · GGG",
          13.98318,
          "712 learners · forecast gap -2.6 pp · 95% CI 2.7 to 25.3",
          [2.671, 25.295],
        ],
      ],
      note: "",
    },
    {
      name: "5 pooled observations",
      rows: [
        [
          "Feb · BBB",
          17.11605,
          "1,218 learners · forecast gap +9.5 pp · 95% CI 13.2 to 21.1",
          [13.179, 21.053],
        ],
        [
          "Feb · DDD",
          -0.08117,
          "911 learners · forecast gap +4.4 pp · 95% CI -5.1 to 4.9",
          [-5.085, 4.923],
        ],
        [
          "Feb · FFF",
          0.92755,
          "1,182 learners · forecast gap -0.1 pp · 95% CI -0.3 to 2.1",
          [-0.283, 2.138],
        ],
        [
          "Oct · AAA",
          2.91627,
          "317 learners · forecast gap -0.1 pp · 95% CI -9.4 to 15.2",
          [-9.379, 15.212],
        ],
        [
          "Oct · BBB",
          9.39118,
          "1,691 learners · forecast gap +6.5 pp · 95% CI 7.1 to 11.7",
          [7.109, 11.674],
        ],
        [
          "Oct · DDD",
          3.612,
          "1,204 learners · forecast gap +3.9 pp · 95% CI -2.2 to 9.4",
          [-2.194, 9.418],
        ],
        [
          "Oct · EEE",
          12.41937,
          "786 learners · forecast gap +2.2 pp · 95% CI 7.6 to 17.3",
          [7.577, 17.262],
        ],
        [
          "Oct · FFF",
          3.87055,
          "1,615 learners · forecast gap +4.7 pp · 95% CI -0.6 to 8.3",
          [-0.583, 8.324],
        ],
        [
          "Oct · GGG",
          13.10896,
          "712 learners · forecast gap -3.6 pp · 95% CI 1.2 to 25.0",
          [1.221, 24.997],
        ],
      ],
      note: "",
    },
    {
      name: "100 pooled observations",
      rows: [
        [
          "Feb · BBB",
          15.25332,
          "1,218 learners · forecast gap +10.8 pp · 95% CI 12.1 to 18.4",
          [12.06, 18.446],
        ],
        [
          "Feb · DDD",
          1.10431,
          "911 learners · forecast gap +2.4 pp · 95% CI -2.7 to 4.9",
          [-2.702, 4.91],
        ],
        [
          "Feb · FFF",
          0.81192,
          "1,182 learners · forecast gap -0.4 pp · 95% CI -0.1 to 1.7",
          [-0.112, 1.736],
        ],
        [
          "Oct · AAA",
          5.0049,
          "317 learners · forecast gap +4.4 pp · 95% CI -2.0 to 12.0",
          [-2.016, 12.026],
        ],
        [
          "Oct · BBB",
          8.47784,
          "1,691 learners · forecast gap +7.1 pp · 95% CI 6.5 to 10.5",
          [6.501, 10.455],
        ],
        [
          "Oct · DDD",
          4.49361,
          "1,204 learners · forecast gap +2.2 pp · 95% CI -0.3 to 9.3",
          [-0.326, 9.313],
        ],
        [
          "Oct · EEE",
          10.15757,
          "786 learners · forecast gap +4.0 pp · 95% CI 6.6 to 13.7",
          [6.626, 13.689],
        ],
        [
          "Oct · FFF",
          3.92508,
          "1,615 learners · forecast gap +3.2 pp · 95% CI 0.2 to 7.6",
          [0.214, 7.636],
        ],
        [
          "Oct · GGG",
          14.8642,
          "712 learners · forecast gap -0.2 pp · 95% CI 5.1 to 24.7",
          [5.069, 24.659],
        ],
      ],
      note: "",
    },
  ],
};
const guide = {
  label: "Check one class behind the headline",
  actions: [
    [0, 0, "Feb · BBB"],
    [0, 4, "Oct · BBB"],
    [0, 1, "Feb · DDD"],
    [0, 8, "Oct · GGG"],
  ],
  data: [
    [
      { events: 506, test: 1218, gap_pp: 9.8317 },
      { events: 466, test: 911, gap_pp: 3.8423 },
      { events: 570, test: 1182, gap_pp: -0.1463 },
      { events: 83, test: 317, gap_pp: 1.4029 },
      { events: 597, test: 1691, gap_pp: 6.6139 },
      { events: 514, test: 1204, gap_pp: 3.4597 },
      { events: 236, test: 786, gap_pp: 2.7126 },
      { events: 609, test: 1615, gap_pp: 4.2794 },
      { events: 272, test: 712, gap_pp: -2.6395 },
    ],
    [
      { events: 506, test: 1218, gap_pp: 9.5013 },
      { events: 466, test: 911, gap_pp: 4.3722 },
      { events: 570, test: 1182, gap_pp: -0.0592 },
      { events: 83, test: 317, gap_pp: -0.0646 },
      { events: 597, test: 1691, gap_pp: 6.466 },
      { events: 514, test: 1204, gap_pp: 3.9064 },
      { events: 236, test: 786, gap_pp: 2.2446 },
      { events: 609, test: 1615, gap_pp: 4.6999 },
      { events: 272, test: 712, gap_pp: -3.5615 },
    ],
    [
      { events: 506, test: 1218, gap_pp: 10.7943 },
      { events: 466, test: 911, gap_pp: 2.3841 },
      { events: 570, test: 1182, gap_pp: -0.3757 },
      { events: 83, test: 317, gap_pp: 4.3875 },
      { events: 597, test: 1691, gap_pp: 7.0924 },
      { events: 514, test: 1204, gap_pp: 2.2051 },
      { events: 236, test: 786, gap_pp: 3.9856 },
      { events: 609, test: 1615, gap_pp: 3.2016 },
      { events: 272, test: 712, gap_pp: -0.2263 },
    ],
  ],
  groups: [],
};

function explorer(spec, guide, route) {
  let digits = spec.digits;
  const enc = (s) =>
    String(s).replace(
      /[&<>"']/g,
      (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
    );
  const num = (v, d = digits) =>
    v
      .toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d })
      .replace(/^-/, "−");
  const signed = (x) => (x > 0 ? "+" : "") + num(x) + (unit === "%" ? " pp" : unit);
  let unit = spec.unit,
    metric = spec.metric;
  const value = (v) => num(v) + unit;
  const dom = (root, q) => root.querySelector(q);
  const viewUrl = (a, b) => {
    const u = new URL(location.pathname, location.origin);
    u.searchParams.set(route, a + "." + b);
    return u;
  };
  function chart(rows, reference, width, standalone = false, slice = "") {
    const narrow = width < 600,
      left = narrow ? 9 : Math.max(182, Math.min(245, width * 0.26));
    const right = narrow ? width - 10 : width - 108;
    const W = right - left;
    const spans = rows.some((r) => r[3]);
    const values = rows.flatMap((r) => [r[1], ...(r[3] || [])]);
    const lo = Math.min(0, ...values),
      hi = Math.max(0, ...values);
    const x = (v) => left + (W * (v - lo)) / (hi - lo || 1);
    const zero = x(0);
    const stack =
      narrow && rows.some(([label, n]) => (label.length + value(n).length) * 7.7 + 25 > width);
    const step = stack ? 95 : narrow ? 78 : 59,
      header = standalone ? 115 : 0;
    const H = header + step * rows.length + 29 + (standalone ? 70 : 0);
    const ink = "#122635",
      accent = spec.accent;
    const text = (x, y, s, sz, weight = 500, anchor = "start", color = ink) =>
      `<text x="${x}" y="${y}" font-size="${sz}" font-weight="${weight}" text-anchor="${anchor}" fill="${color}">${enc(s)}</text>`;
    const line = (a, b, c, d, color, stroke = 1, dash = "") =>
      `<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" stroke="${color}" stroke-width="${stroke}" stroke-dasharray="${dash}"/>`;
    const pieces = [
      `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${H}" width="${width}" height="${H}" role="img" aria-label="${enc(metric + ". " + slice + ". " + rows.map((r) => r[0] + " " + value(r[1]) + (r[3] ? " interval " + r[3].map((v) => num(v)).join(" to ") : "")).join(". "))}" font-family="Arial, sans-serif"><rect width="100%" height="100%" fill="white"/>`,
    ];
    if (standalone)
      pieces.push(
        text(12, 32, spec.title, 23, 700),
        text(12, 63, metric + "   /   " + slice, 17, 600),
        text(
          12,
          90,
          (spans ? "Whiskers show 95% intervals. " : "") +
            "Diamond marks the reference. Bars start at zero.",
          15,
        ),
      );
    rows.forEach((row, i) => {
      const [name, v, , ci] = row;
      const top = header + i * step,
        y = top + (stack ? 64 : narrow ? 47 : 29),
        at = x(v);
      const col = i === reference ? ink : accent;
      if (i === reference)
        pieces.push(
          `<rect x="0" y="${top + 2}" width="100%" height="${step - 4}" rx="6" fill="#edf3f6"/>`,
        );
      const ty = narrow ? top + 23 : y + 5;
      pieces.push(
        text(9, ty, name, narrow ? 13 : 14, i === reference ? 700 : 500),
        text(width - 9, stack ? ty + 18 : ty, value(v), narrow ? 13 : 15, 700, "end", col),
        line(left, y, right, y, "#ced9dd", 2),
        line(zero, y - 15, zero, y + 15, "#5d6c76", 1.1),
        line(zero, y, at, y, col, ci ? 7 : 11),
      );
      if (ci)
        pieces.push(
          line(x(ci[0]), y, x(ci[1]), y, ink, 1.7),
          ...ci.map((v) => line(x(v), y - 7, x(v), y + 7, ink, 1.8)),
        );
      pieces.push(
        i === reference
          ? `<path d="M${at} ${y - 8} l8 8 -8 8 -8 -8Z" stroke="white" stroke-width="1.5" fill="${col}"/>`
          : `<circle cx="${at}" cy="${y}" r="5.8" stroke="white" stroke-width="1.6" fill="${col}"/>`,
      );
    });
    const lowEnd = H - (standalone ? 70 : 0);
    const ticks = [
      [lo, left, "start"],
      [hi, right, "end"],
    ];
    if (lo < 0 && hi > 0 && Math.min(zero - left, right - zero) > 80)
      ticks.push([0, zero, "middle"]);
    for (const [v, at, a] of ticks)
      pieces.push(text(at, lowEnd - 8, num(v, v === 0 ? 0 : digits), 12, 600, a, "#485866"));
    if (standalone)
      pieces.push(text(12, lowEnd + 24, spec.source, 15), text(12, lowEnd + 49, spec.code, 14));
    return pieces.join("") + "</svg>";
  }
  function download(name, type, data) {
    const u = URL.createObjectURL(new Blob([data], { type })),
      a = document.createElement("a");
    a.href = u;
    a.download = spec.key + (route === "test" ? "-test-" : "-") + name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(u), 2000);
  }
  function mount(origin, idx = 0, ref = 0) {
    if (document.querySelector("dialog[open]")) return;
    const d = document.createElement("dialog");
    d.id = "replica";
    d.dataset.studyRoute = route;
    d.setAttribute("aria-labelledby", "replica-title");
    d.style.setProperty("--rp", spec.accent);
    document.body.append(d);
    const options = (labels) =>
      labels.map((v, i) => `<option value="${i}">${enc(v)}</option>`).join("");
    const viewOptions = guide.groups.length
      ? guide.groups
          .map(
            ([label, from, to]) =>
              `<optgroup label="${enc(label)}">${spec.views
                .slice(from, to)
                .map((v, n) => `<option value="${n + from}">${enc(v.name)}</option>`)
                .join("")}</optgroup>`,
          )
          .join("")
      : options(spec.views.map((v) => v.name));
    d.innerHTML = `<div class="rp-head"><span>${enc(spec.tag)}</span><button type="button" data-rp="close" autofocus>Close <span aria-hidden="true">×</span></button></div>
 <div class="rp-body">
 <h2 id="replica-title">${enc(spec.title)}</h2><p class="rp-find">${enc(spec.answer)}</p>
 <div class="rp-jumps" role="group" aria-label="${enc(guide.label)}">
 <strong>${enc(guide.label)}</strong>
 ${guide.actions.map(([, , name], i) => `<button type="button" data-jump="${i}">${enc(name)}</button>`).join("")}</div>
 <div class="rp-tools">
 <label ${spec.views.length < 2 ? "hidden" : ""}>${enc(spec.filter)}<select data-rp="slice">${viewOptions}</select></label>
 <label>Compare against<select data-rp="ref"></select></label>
 <button data-rp="reset" type="button">Reset comparison</button>
 </div>
 <div class="rp-cue" role="status" aria-atomic="true"><strong></strong><span></span></div>
 <div class="rp-results">
 <section aria-labelledby="rp-caption"><h3 id="rp-caption">${enc(spec.metric)}</h3>
 <p class="rp-key"></p>
 <div data-rp="plot"></div><p class="rp-reading"></p><div class="rp-filings rp-links"></div></section>
 <section aria-labelledby="rp-caption2"><h3 id="rp-caption2">Difference from <span data-rp="base"></span></h3>
 <div data-rp="list"></div></section></div>
 <div class="rp-controls">
 <button type="button" data-rp="share">Copy comparison link</button>
 <button type="button" data-rp="image">Save chart (SVG)</button>
 <button type="button" data-rp="csv">Download CSV</button></div>
 <p role="status" class="rp-msg"></p>
 <div class="rp-context"><div><h3>How we tested it</h3><p>${enc(spec.method)}</p></div>
 <div><h3>Reading the result</h3><p>${enc(spec.boundary)}</p></div></div>
 <div class="rp-links"><a target="_blank" rel="noopener noreferrer" href="${enc(spec.sourceUrl)}">${enc(spec.source)} ↗</a>
 <a target="_blank" rel="noopener noreferrer" href="${enc(spec.code)}">Reproduce on GitHub ↗</a>
 <a href="${enc(new URL(route === "test" ? "extension.json" : "replication.json", import.meta.url).href)}" download="${spec.key}-results.json">Full results (JSON)</a></div></div>`;
    if (!guide.actions.length) {
      dom(d, ".rp-jumps").hidden = true;
      dom(d, ".rp-cue").hidden = true;
    }
    const el = (n) => dom(d, '[data-rp="' + n + '"]');
    const select = el("slice"),
      pick = el("ref"),
      plot = el("plot"),
      note = dom(d, ".rp-msg");
    let cur, rows;
    const draw = () => {
      if (plot.clientWidth > 0)
        plot.innerHTML = chart(rows, ref, plot.clientWidth, false, cur.name);
    };
    const fmt = (x, n) => (x > 0 ? "+" : "") + num(x, n);
    function describePair() {
      if (route === "test") return [cur.name, cur.note];

      const z = guide.data[idx][ref],
        rate = (z.events / z.test) * 100,
        estimate = rate + z.gap_pp;
      return [
        rows[ref][0] + " · observed vs forecast",
        num(z.events, 0) +
          " of " +
          num(z.test, 0) +
          " learners withdrew or failed (" +
          num(rate, 1) +
          "%). The model forecast " +
          num(estimate, 1) +
          "%, a gap of " +
          fmt(z.gap_pp, 1) +
          " pp. The loss chart scores individual forecasts. This study uses Open University records, separate from the Berkeley exercise.",
      ];
    }
    const jumps = [...d.querySelectorAll("[data-jump]")];
    jumps.forEach(
      (b, i) =>
        (b.onclick = () => {
          const [slice, base] = guide.actions[i];
          update(slice, base);
        }),
    );
    function update(index, choice) {
      idx = index;
      cur = spec.views[idx];
      digits = cur.digits ?? spec.digits;
      rows = cur.rows;
      metric = cur.metric || spec.metric;
      unit = cur.unit ?? spec.unit;
      dom(d, "#rp-caption").textContent = metric;
      dom(d, ".rp-filings").innerHTML = (cur.filings || [])
        .map(
          ([name, url]) =>
            `<a href="${enc(url)}" target="_blank" rel="noopener noreferrer">${enc(name)} ↗</a>`,
        )
        .join(" ");

      ref = choice >= 0 && choice < rows.length ? choice : 0;
      select.value = String(idx);
      pick.innerHTML = options(rows.map((r) => r[0]));
      pick.value = String(ref);
      const [label, base] = rows[ref];
      const [headline, reading] = describePair();
      dom(d, ".rp-cue strong").textContent = headline;
      dom(d, ".rp-cue span").textContent = reading;
      jumps.forEach((b, i) => {
        const [slice, base] = guide.actions[i];
        b.setAttribute("aria-pressed", String(idx === slice && ref === base));
      });
      el("base").textContent = label;
      el("list").innerHTML = rows
        .map(
          ([name, v, hint], i) =>
            `<div class="rp-pair"><div><strong>${enc(name)}</strong><b>${i === ref ? "Reference" : enc(signed(v - base))}</b></div><span>${enc(hint)}</span></div>`,
        )
        .join("");
      dom(d, ".rp-key").textContent =
        cur.name +
        " · ◆ Reference" +
        (rows.some((r) => r[3]) ? " · Whiskers show 95% intervals" : "");
      dom(d, ".rp-reading").textContent = cur.note || spec.reading;
      note.textContent = "";
      draw();
      const u = new URL(location.href);
      u.searchParams.set(route, idx + "." + ref);
      history.replaceState(history.state, "", u);
      if (idx || ref) note.textContent = "Showing " + cur.name + " compared with " + label + ".";
    }
    function exportRows() {
      const csv = [
        [
          "Slice",
          "Measure",
          "Group",
          "Value",
          "Low 95%",
          "High 95%",
          "Reference",
          "Difference",
          "Difference unit",
          "Details",
          "Source",
        ],
        ...rows.map(([name, v, detail, ci]) => [
          cur.name,
          metric,
          name,
          v,
          ci?.[0],
          ci?.[1],
          rows[ref][0],
          +(v - rows[ref][1]).toFixed(9),
          unit === "%" ? "pp" : unit.trim(),
          detail,
          spec.sourceUrl,
        ]),
      ];
      return (
        csv
          .map((row) => row.map((v) => '"' + String(v ?? "").replaceAll('"', '""') + '"').join(","))
          .join("\r\n") + "\r\n"
      );
    }
    const prior = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    d.showModal();
    update(idx, ref);
    const observer = new ResizeObserver(draw);
    observer.observe(plot);
    select.onchange = () => update(Number(select.value), ref);
    pick.onchange = () => update(idx, Number(pick.value));
    el("reset").onclick = () => {
      update(0, 0);
      note.textContent = "Original comparison restored.";
    };
    el("close").onclick = () => d.close();
    d.onclose = () => {
      observer.disconnect();
      d.remove();
      document.body.style.overflow = prior;
      const u = new URL(location.href);
      u.searchParams.delete(route);
      history.replaceState(history.state, "", u);
      if (origin?.isConnected) origin.focus({ preventScroll: true });
    };
    el("share").onclick = async () => {
      const link = viewUrl(idx, ref).href;
      try {
        await navigator.clipboard.writeText(link);
        note.textContent = "Comparison link copied. Includes only this slice and reference.";
      } catch {
        note.textContent = "Copy this link · " + link;
      }
    };
    el("csv").onclick = () => {
      download("comparison.csv", "text/csv;charset=utf-8", exportRows());
      note.textContent = "Saved the comparison and its source.";
    };
    el("image").onclick = () => {
      download(
        "comparison.svg",
        "image/svg+xml;charset=utf-8",
        chart(rows, ref, 1160, true, cur.name),
      );
      note.textContent = "Saved the chart with labels and source.";
    };
  }

  return mount;
}
const emptyGuide = { groups: [], actions: [], label: "" };
function start() {
  const host = document.querySelector("#follow-up");
  if (!host || host.childElementCount) return;
  const latest = { ...nextTest, accent: spec.accent };
  host.style.setProperty("--rp", spec.accent);
  host.style.setProperty("--rp-bg", spec.tint);
  const group = document.createElement("div");
  group.className = "checks";
  group.setAttribute("role", "region");
  group.setAttribute("aria-label", "Explore the evidence");
  const tagline = document.createElement("span");
  tagline.className = "rp-tag";
  tagline.textContent = latest.tag;
  const claim = document.createElement("span");
  claim.className = "rp-topic";
  claim.textContent = latest.teaser;
  group.append(tagline, claim);
  const actions = document.createElement("div");
  actions.className = "check-actions";
  group.append(actions);
  host.append(group);
  function link(key, route, description, config) {
    const open = explorer(description, config, route);
    const button = document.createElement("button");
    button.type = "button";
    button.dataset[key] = "open";
    button.setAttribute("aria-haspopup", "dialog");
    button.textContent = description.action;
    button.title = description.title;
    button.onclick = () => open(button);
    actions.append(button);
    return () => {
      const m = new URL(location.href).searchParams.get(route)?.match(/^(\d{1,3})\.(\d{1,3})$/);
      if (!m || !description.views[Number(m[1])]?.rows[Number(m[2])]) return false;
      open(button, Number(m[1]), Number(m[2]));
      return true;
    };
  }
  const current = link("new", "test", latest, emptyGuide);
  const earlier = link("rp", "replica", spec, guide);
  function enter() {
    if (new URL(location.href).searchParams.has("study")) return;
    if (!current()) earlier();
  }
  if (document.readyState === "complete") enter();
  else window.addEventListener("load", enter, { once: true });
}
start();
