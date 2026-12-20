// Interactive visual explainers. Each <div class="vx" data-widget="name"> is
// mounted by the matching function in WIDGETS. No external libraries.
(function () {
  "use strict";

  // ------------------------------------------------------------------ utils
  var SVGNS = "http://www.w3.org/2000/svg";

  function h(tag, attrs, parent, text) {
    var n = document.createElement(tag);
    for (var k in attrs || {}) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    if (parent) parent.appendChild(n);
    return n;
  }
  function s(tag, attrs, parent, text) {
    var n = document.createElementNS(SVGNS, tag);
    for (var k in attrs || {}) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    if (parent) parent.appendChild(n);
    return n;
  }
  function range(a, b, n) {
    var out = [];
    for (var i = 0; i < n; i++) out.push(a + ((b - a) * i) / (n - 1));
    return out;
  }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }

  var inr0 = new Intl.NumberFormat("en-IN", { maximumFractionDigits: 0 });
  var inr2 = new Intl.NumberFormat("en-IN", { maximumFractionDigits: 2, minimumFractionDigits: 2 });
  function rupees(v) { return (v < 0 ? "−₹" : "₹") + inr0.format(Math.abs(Math.round(v))); }
  function rupees2(v) { return (v < 0 ? "−₹" : "₹") + inr2.format(Math.abs(v)); }
  function compactRupees(v) {
    var a = Math.abs(v), sign = v < 0 ? "−" : "";
    if (a >= 1e7) return sign + "₹" + (a / 1e7).toFixed(a >= 1e8 ? 1 : 2).replace(/\.0+$/, "") + " Cr";
    if (a >= 1e5) return sign + "₹" + (a / 1e5).toFixed(a >= 1e6 ? 1 : 2).replace(/\.0+$/, "") + " L";
    if (a >= 1e3) return sign + "₹" + (a / 1e3).toFixed(a >= 1e4 ? 0 : 1).replace(/\.0$/, "") + "K";
    return sign + "₹" + Math.round(a);
  }
  function pct(v, d) { return (v * 100).toFixed(d == null ? 1 : d) + "%"; }
  function num(v, d) { return inr2.format(+v.toFixed(d == null ? 2 : d)).replace(/\.00$/, ""); }

  // Normal distribution
  function normPdf(x) { return Math.exp(-0.5 * x * x) / Math.sqrt(2 * Math.PI); }
  function normCdf(x) {
    // Abramowitz & Stegun 26.2.17, |error| < 7.5e-8
    var t = 1 / (1 + 0.2316419 * Math.abs(x));
    var d = normPdf(x) * t * (0.319381530 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429))));
    return x >= 0 ? 1 - d : d;
  }

  // Black-Scholes (no dividends). T in years, r and sigma as decimals.
  function bs(type, S, K, T, r, sigma) {
    if (T <= 0 || sigma <= 0) {
      var intrinsic = type === "call" ? Math.max(S - K, 0) : Math.max(K - S, 0);
      var itm = type === "call" ? S > K : S < K;
      return { price: intrinsic, delta: itm ? (type === "call" ? 1 : -1) : 0, gamma: 0, theta: 0, vega: 0 };
    }
    var sq = Math.sqrt(T);
    var d1 = (Math.log(S / K) + (r + 0.5 * sigma * sigma) * T) / (sigma * sq);
    var d2 = d1 - sigma * sq;
    var disc = K * Math.exp(-r * T);
    var common = -(S * normPdf(d1) * sigma) / (2 * sq);
    if (type === "call") {
      return {
        price: S * normCdf(d1) - disc * normCdf(d2),
        delta: normCdf(d1),
        gamma: normPdf(d1) / (S * sigma * sq),
        theta: (common - r * disc * normCdf(d2)) / 365,
        vega: (S * normPdf(d1) * sq) / 100
      };
    }
    return {
      price: disc * normCdf(-d2) - S * normCdf(-d1),
      delta: normCdf(d1) - 1,
      gamma: normPdf(d1) / (S * sigma * sq),
      theta: (common + r * disc * normCdf(-d2)) / 365,
      vega: (S * normPdf(d1) * sq) / 100
    };
  }

  // Seeded PRNG so simulations are reproducible
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // Nice axis ticks
  function ticks(min, max, count) {
    if (min === max) { min -= 1; max += 1; }
    var span = max - min, step = Math.pow(10, Math.floor(Math.log10(span / count)));
    var err = (count * step) / span;
    if (err <= 0.15) step *= 10; else if (err <= 0.35) step *= 5; else if (err <= 0.75) step *= 2;
    var lo = Math.floor(min / step) * step, hi = Math.ceil(max / step) * step, out = [];
    for (var v = lo; v <= hi + step / 2; v += step) out.push(+v.toPrecision(12));
    return out;
  }

  // ------------------------------------------------------------------ controls
  function controls(root) { return h("div", { class: "vx-controls" }, root); }

  function slider(parent, o, onChange) {
    var row = h("label", { class: "vx-field" }, parent);
    var top = h("span", { class: "vx-field-top" }, row);
    h("span", { class: "vx-field-label" }, top, o.label);
    var out = h("output", { class: "vx-field-value" }, top);
    var input = h("input", { type: "range", min: o.min, max: o.max, step: o.step, value: o.value }, row);
    input.setAttribute("aria-label", o.label);
    function sync() { out.textContent = o.fmt ? o.fmt(+input.value) : input.value; }
    input.addEventListener("input", function () { sync(); onChange(); });
    sync();
    return {
      get value() { return +input.value; },
      set: function (v) { input.value = v; sync(); }
    };
  }

  function choice(parent, o, onChange) {
    var row = h("div", { class: "vx-field" }, parent);
    h("span", { class: "vx-field-label" }, row, o.label);
    var group = h("div", { class: "vx-seg", role: "radiogroup", "aria-label": o.label }, row);
    var value = o.value, buttons = [];
    o.options.forEach(function (opt) {
      var b = h("button", { type: "button", role: "radio" }, group, opt[1]);
      b.dataset.value = opt[0];
      b.addEventListener("click", function () { set(opt[0]); onChange(); });
      buttons.push(b);
    });
    function set(v) {
      value = v;
      buttons.forEach(function (b) {
        var on = b.dataset.value === String(v);
        b.setAttribute("aria-checked", on ? "true" : "false");
        b.classList.toggle("is-on", on);
      });
    }
    set(value);
    return { get value() { return value; }, set: set };
  }

  function dropdown(parent, o, onChange) {
    var row = h("label", { class: "vx-field" }, parent);
    h("span", { class: "vx-field-label" }, row, o.label);
    var sel = h("select", {}, row);
    o.options.forEach(function (opt) {
      var op = h("option", { value: opt[0] }, sel, opt[1]);
      if (opt[0] === o.value) op.selected = true;
    });
    sel.addEventListener("change", onChange);
    return { get value() { return sel.value; } };
  }

  function tiles(parent) {
    var wrap = h("div", { class: "vx-tiles" }, parent);
    return function (items) {
      wrap.textContent = "";
      items.forEach(function (it) {
        var t = h("div", { class: "vx-tile" }, wrap);
        h("div", { class: "vx-tile-label" }, t, it.label);
        h("div", { class: "vx-tile-value" + (it.tone ? " vx-" + it.tone : "") }, t, it.value);
        if (it.note) h("div", { class: "vx-tile-note" }, t, it.note);
      });
    };
  }

  function note(parent, cls) {
    var p = h("p", { class: "vx-note " + (cls || "") }, parent);
    return function (text) { p.textContent = text; };
  }

  // ------------------------------------------------------------------ line chart
  // opts: { x:[], series:[{name, color, values:[], area, dash}], xFmt, yFmt,
  //         xTitle, yTitle, refs:[{y,label}], vrefs:[{x,label}], markers:[{x,y,label,color}],
  //         shadeZero, bands:[{x0,x1,strength}], includeZero, yMin, yMax, caption, tableRows }
  function lineChart(parent) {
    var wrap = h("figure", { class: "vx-chart" }, parent);
    var legend = h("div", { class: "vx-legend" }, wrap);
    var box = h("div", { class: "vx-plot" }, wrap);
    var tip = h("div", { class: "vx-tip", role: "status" }, box);
    var cap = h("figcaption", { class: "vx-caption" }, wrap);
    var details = h("details", { class: "vx-table" }, wrap);
    h("summary", {}, details, "Show the data as a table");
    var tableHost = h("div", {}, details);
    var W = 640, H = 300, M = { l: 64, r: 20, t: 14, b: 42 };
    var uid = "vx" + Math.random().toString(36).slice(2, 8);

    function draw(o) {
      var svgOld = box.querySelector("svg");
      if (svgOld) box.removeChild(svgOld);
      var svg = s("svg", { viewBox: "0 0 " + W + " " + H, role: "img", "aria-label": o.caption || "Chart" });
      box.insertBefore(svg, tip);

      var xs = o.x, xmin = xs[0], xmax = xs[xs.length - 1];
      var all = [];
      o.series.forEach(function (se) { se.values.forEach(function (v) { if (isFinite(v)) all.push(v); }); });
      (o.refs || []).forEach(function (r) { all.push(r.y); });
      (o.markers || []).forEach(function (m) { all.push(m.y); });
      if (o.includeZero) all.push(0);
      var ymin = o.yMin != null ? o.yMin : Math.min.apply(null, all);
      var ymax = o.yMax != null ? o.yMax : Math.max.apply(null, all);
      var yt = ticks(ymin, ymax, 5);
      if (o.yMin == null) ymin = yt[0];
      if (o.yMax == null) ymax = yt[yt.length - 1];
      yt = yt.filter(function (v) { return v >= ymin - 1e-9 && v <= ymax + 1e-9; });
      var pw = W - M.l - M.r, ph = H - M.t - M.b;
      function X(v) { return M.l + ((v - xmin) / (xmax - xmin)) * pw; }
      function Y(v) { return M.t + (1 - (v - ymin) / (ymax - ymin)) * ph; }

      // clip to plot
      var defs = s("defs", {}, svg);
      var clip = s("clipPath", { id: uid + "-clip" }, defs);
      s("rect", { x: M.l, y: M.t, width: pw, height: ph }, clip);

      // grid + y ticks
      var g = s("g", { class: "vx-grid" }, svg);
      yt.forEach(function (v) {
        s("line", { x1: M.l, x2: W - M.r, y1: Y(v), y2: Y(v), class: Math.abs(v) < 1e-9 ? "vx-zero" : "" }, g);
        s("text", { x: M.l - 8, y: Y(v) + 4, "text-anchor": "end", class: "vx-tick" }, g, (o.yFmt || String)(v));
      });
      // x ticks
      var xt = o.xTicks || ticks(xmin, xmax, 6).filter(function (v) { return v >= xmin && v <= xmax; });
      xt.forEach(function (v) {
        s("text", { x: X(v), y: H - M.b + 18, "text-anchor": "middle", class: "vx-tick" }, g, (o.xFmt || String)(v));
      });
      s("line", { x1: M.l, x2: W - M.r, y1: H - M.b, y2: H - M.b, class: "vx-axis" }, g);
      if (o.xTitle) s("text", { x: M.l + pw / 2, y: H - 6, "text-anchor": "middle", class: "vx-axis-title" }, g, o.xTitle);
      if (o.yTitle) s("text", { x: 14, y: M.t + ph / 2, "text-anchor": "middle", class: "vx-axis-title", transform: "rotate(-90 14 " + (M.t + ph / 2) + ")" }, g, o.yTitle);

      var plot = s("g", { "clip-path": "url(#" + uid + "-clip)" }, svg);

      function pathFor(values) {
        var d = "", pen = false;
        values.forEach(function (v, i) {
          if (!isFinite(v)) { pen = false; return; }
          d += (pen ? "L" : "M") + X(xs[i]).toFixed(1) + "," + Y(v).toFixed(1);
          pen = true;
        });
        return d;
      }
      function areaFor(values, base) {
        return pathFor(values) + "L" + X(xmax) + "," + Y(base) + "L" + X(xmin) + "," + Y(base) + "Z";
      }

      // profit/loss wash for payoff charts
      if (o.shadeZero) {
        var se0 = o.series[0], z = clamp(0, ymin, ymax);
        var cu = s("clipPath", { id: uid + "-up" }, defs);
        s("rect", { x: M.l, y: M.t, width: pw, height: Math.max(Y(z) - M.t, 0) }, cu);
        var cd = s("clipPath", { id: uid + "-dn" }, defs);
        s("rect", { x: M.l, y: Y(z), width: pw, height: Math.max(H - M.b - Y(z), 0) }, cd);
        s("path", { d: areaFor(se0.values, z), class: "vx-wash-good", "clip-path": "url(#" + uid + "-up)" }, plot);
        s("path", { d: areaFor(se0.values, z), class: "vx-wash-bad", "clip-path": "url(#" + uid + "-dn)" }, plot);
        if (z < ymax) s("text", { x: M.l + 8, y: M.t + 14, class: "vx-region" }, plot, "Profit");
        if (z > ymin) s("text", { x: M.l + 8, y: H - M.b - 8, class: "vx-region" }, plot, "Loss");
      }
      // bands under the first series (e.g. ±1 SD)
      (o.bands || []).forEach(function (b, bi) {
        var cb = s("clipPath", { id: uid + "-b" + bi }, defs);
        s("rect", { x: X(b.x0), y: M.t, width: Math.max(X(b.x1) - X(b.x0), 0), height: ph }, cb);
        s("path", { d: areaFor(o.series[0].values, ymin), class: "vx-band", style: "fill-opacity:" + b.strength, "clip-path": "url(#" + uid + "-b" + bi + ")" }, plot);
      });

      o.series.forEach(function (se) {
        if (se.area) s("path", { d: areaFor(se.values, Math.max(ymin, 0)), style: "fill:var(--vx-" + se.color + ");fill-opacity:.1;stroke:none" }, plot);
      });
      // reference lines
      (o.refs || []).forEach(function (r) {
        s("line", { x1: M.l, x2: W - M.r, y1: Y(r.y), y2: Y(r.y), class: "vx-ref" }, svg);
        s("text", { x: W - M.r - 4, y: Y(r.y) - 6, "text-anchor": "end", class: "vx-ref-label" }, svg, r.label);
      });
      (o.vrefs || []).forEach(function (r) {
        s("line", { x1: X(r.x), x2: X(r.x), y1: M.t, y2: H - M.b, class: "vx-ref" }, svg);
        var anchor = X(r.x) > M.l + pw * 0.75 ? "end" : "start";
        s("text", { x: X(r.x) + (anchor === "end" ? -6 : 6), y: M.t + 12, "text-anchor": anchor, class: "vx-ref-label" }, svg, r.label);
      });
      o.series.forEach(function (se) {
        s("path", { d: pathFor(se.values), class: "vx-line" + (se.dash ? " vx-dash" : ""), style: "stroke:var(--vx-" + se.color + ")" }, plot);
      });
      (o.markers || []).forEach(function (m) {
        s("circle", { cx: X(m.x), cy: Y(m.y), r: 5, class: "vx-dot", style: "fill:var(--vx-" + (m.color || "s1") + ")" }, svg);
        if (m.label) {
          var right = X(m.x) > M.l + pw * 0.7;
          s("text", { x: X(m.x) + (right ? -10 : 10), y: Y(m.y) - 10, "text-anchor": right ? "end" : "start", class: "vx-mark-label" }, svg, m.label);
        }
      });

      // legend (2+ series)
      legend.textContent = "";
      if (o.series.length > 1) {
        o.series.forEach(function (se) {
          var item = h("span", { class: "vx-legend-item" }, legend);
          h("span", { class: "vx-key" + (se.dash ? " vx-key-dash" : ""), style: "border-color:var(--vx-" + se.color + ")" }, item);
          h("span", {}, item, se.name);
        });
      }
      cap.textContent = o.caption || "";

      // hover / keyboard crosshair
      var cross = s("line", { y1: M.t, y2: H - M.b, class: "vx-cross", visibility: "hidden" }, svg);
      var dots = o.series.map(function (se) {
        return s("circle", { r: 4.5, class: "vx-dot", visibility: "hidden", style: "fill:var(--vx-" + se.color + ")" }, svg);
      });
      var hit = s("rect", { x: M.l, y: M.t, width: pw, height: ph, class: "vx-hit", tabindex: 0 }, svg);
      hit.setAttribute("aria-label", "Chart readout. Use the left and right arrow keys to move along the x axis.");
      var idx = -1;
      function show(i) {
        idx = clamp(i, 0, xs.length - 1);
        var px = X(xs[idx]);
        cross.setAttribute("x1", px); cross.setAttribute("x2", px); cross.setAttribute("visibility", "visible");
        tip.textContent = "";
        h("div", { class: "vx-tip-x" }, tip, (o.tipX || o.xFmt || String)(xs[idx]));
        o.series.forEach(function (se, k) {
          var v = se.values[idx];
          if (!isFinite(v)) { dots[k].setAttribute("visibility", "hidden"); return; }
          dots[k].setAttribute("cx", px); dots[k].setAttribute("cy", Y(v)); dots[k].setAttribute("visibility", "visible");
          var row = h("div", { class: "vx-tip-row" }, tip);
          h("span", { class: "vx-key", style: "border-color:var(--vx-" + se.color + ")" }, row);
          h("strong", {}, row, (o.tipY || o.yFmt || String)(v));
          h("span", { class: "vx-tip-name" }, row, se.name);
        });
        tip.style.display = "block";
        var rect = svg.getBoundingClientRect(), scale = rect.width / W;
        var left = px * scale + 12;
        if (left + tip.offsetWidth > rect.width) left = px * scale - tip.offsetWidth - 12;
        tip.style.left = Math.max(0, left) + "px";
        tip.style.top = M.t * scale + "px";
      }
      function hide() {
        cross.setAttribute("visibility", "hidden");
        dots.forEach(function (d) { d.setAttribute("visibility", "hidden"); });
        tip.style.display = "none";
      }
      function nearest(evt) {
        var rect = svg.getBoundingClientRect();
        var vx = xmin + (((evt.clientX - rect.left) * (W / rect.width) - M.l) / pw) * (xmax - xmin);
        var best = 0;
        for (var i = 1; i < xs.length; i++) if (Math.abs(xs[i] - vx) < Math.abs(xs[best] - vx)) best = i;
        return best;
      }
      hit.addEventListener("pointermove", function (e) { show(nearest(e)); });
      hit.addEventListener("pointerdown", function (e) { show(nearest(e)); });
      hit.addEventListener("pointerleave", hide);
      hit.addEventListener("blur", hide);
      hit.addEventListener("focus", function () { show(idx < 0 ? Math.floor(xs.length / 2) : idx); });
      hit.addEventListener("keydown", function (e) {
        var step = Math.max(1, Math.round(xs.length / 40));
        if (e.key === "ArrowRight") { show(idx + step); e.preventDefault(); }
        if (e.key === "ArrowLeft") { show(idx - step); e.preventDefault(); }
      });
      hide();

      // table view
      tableHost.textContent = "";
      var table = h("table", {}, tableHost), thead = h("thead", {}, table), tr = h("tr", {}, thead);
      h("th", {}, tr, o.xTitle || "x");
      o.series.forEach(function (se) { h("th", {}, tr, se.name); });
      var tbody = h("tbody", {}, table);
      var rows = o.tableRows || sampleIdx(xs.length, 12);
      rows.forEach(function (i) {
        var r = h("tr", {}, tbody);
        h("td", {}, r, (o.tipX || o.xFmt || String)(xs[i]));
        o.series.forEach(function (se) { h("td", {}, r, isFinite(se.values[i]) ? (o.tipY || o.yFmt || String)(se.values[i]) : "–"); });
      });
    }
    return { draw: draw };
  }

  function sampleIdx(n, k) {
    if (n <= k) return range(0, n - 1, n).map(Math.round);
    var out = [];
    for (var i = 0; i < k; i++) out.push(Math.round((i * (n - 1)) / (k - 1)));
    return out;
  }

  // ================================================================== WIDGETS
  var WIDGETS = {};

  // 1. Compounding and SIP -----------------------------------------------------
  WIDGETS.compounding = function (root) {
    var c = controls(root);
    var sip = slider(c, { label: "Monthly SIP", min: 500, max: 100000, step: 500, value: 10000, fmt: rupees }, render);
    var ret = slider(c, { label: "Expected return (per year)", min: 1, max: 18, step: 0.5, value: 12, fmt: function (v) { return v + "%"; } }, render);
    var yrs = slider(c, { label: "Years", min: 1, max: 40, step: 1, value: 20, fmt: function (v) { return v + " yrs"; } }, render);
    var step = slider(c, { label: "Yearly step-up in SIP", min: 0, max: 20, step: 1, value: 0, fmt: function (v) { return v + "%"; } }, render);
    var infl = slider(c, { label: "Inflation (per year)", min: 0, max: 10, step: 0.5, value: 6, fmt: function (v) { return v + "%"; } }, render);
    var t = tiles(root), chart = lineChart(root);

    function render() {
      var r = ret.value / 100 / 12, n = yrs.value, x = [0], value = [0], invested = [0];
      var bal = 0, put = 0, monthly = sip.value;
      for (var y = 1; y <= n; y++) {
        for (var m = 0; m < 12; m++) { bal = (bal + monthly) * (1 + r); put += monthly; }
        x.push(y); value.push(bal); invested.push(put);
        monthly *= 1 + step.value / 100;
      }
      var real = bal / Math.pow(1 + infl.value / 100, n);
      t([
        { label: "You invest", value: compactRupees(put) },
        { label: "Value after " + n + " years", value: compactRupees(bal) },
        { label: "Growth from compounding", value: compactRupees(bal - put), note: pct((bal - put) / bal, 0) + " of the final value" },
        { label: "In today's money", value: compactRupees(real), note: "after " + infl.value + "% inflation a year" }
      ]);
      chart.draw({
        x: x,
        series: [
          { name: "Portfolio value", color: "s1", values: value, area: true },
          { name: "Amount invested", color: "s2", values: invested }
        ],
        xFmt: function (v) { return "Yr " + v; }, tipX: function (v) { return "End of year " + v; },
        yFmt: compactRupees, tipY: rupees, xTitle: "Years", includeZero: true,
        caption: "Monthly SIP invested at the start of each month, compounded monthly. Returns are assumed constant; real returns vary year to year."
      });
    }
    render();
  };

  // 2. Candlestick anatomy -----------------------------------------------------
  WIDGETS.candlestick = function (root) {
    var presets = {
      "Bullish marubozu": [20, 81, 19, 80], "Bearish marubozu": [80, 81, 19, 20], "Doji": [50, 78, 22, 50.5],
      "Hammer": [62, 66, 15, 65], "Shooting star": [38, 85, 34, 35], "Spinning top": [48, 75, 25, 54]
    };
    var bar = h("div", { class: "vx-presets" }, root);
    h("span", { class: "vx-field-label" }, bar, "Try a pattern:");
    Object.keys(presets).forEach(function (name) {
      var b = h("button", { type: "button", class: "md-button vx-chip" }, bar, name);
      b.addEventListener("click", function () {
        var p = presets[name]; o.set(p[0]); hi.set(p[1]); lo.set(p[2]); cl.set(p[3]); render();
      });
    });
    var c = controls(root), fmt = function (v) { return "₹" + v; };
    var o = slider(c, { label: "Open", min: 0, max: 100, step: 0.5, value: 40, fmt: fmt }, render);
    var hi = slider(c, { label: "High", min: 0, max: 100, step: 0.5, value: 85, fmt: fmt }, render);
    var lo = slider(c, { label: "Low", min: 0, max: 100, step: 0.5, value: 30, fmt: fmt }, render);
    var cl = slider(c, { label: "Close", min: 0, max: 100, step: 0.5, value: 70, fmt: fmt }, render);
    var stage = h("div", { class: "vx-candle-stage" }, root);
    var verdict = h("div", { class: "vx-verdict" }, root);

    function classify(O, H, L, C) {
      var range = H - L, body = Math.abs(C - O), up = H - Math.max(O, C), dn = Math.min(O, C) - L;
      var dir = C > O ? "bullish" : C < O ? "bearish" : "neutral";
      if (range <= 0) return ["No range", "Open, high, low and close are all equal: no trading range."];
      if (body <= 0.1 * range) {
        if (up <= 0.1 * range) return ["Dragonfly doji", "Open and close sit at the high. Sellers pushed price down, buyers brought it all the way back. Indecision, leaning bullish after a fall."];
        if (dn <= 0.1 * range) return ["Gravestone doji", "Open and close sit at the low. Buyers pushed price up, sellers pushed it all the way back. Indecision, leaning bearish after a rise."];
        return ["Doji", "Open and close are almost equal. Neither side won the session: a sign of indecision, more meaningful after a strong trend."];
      }
      if (body >= 0.9 * range) return [dir === "bullish" ? "Bullish marubozu" : "Bearish marubozu", dir === "bullish" ? "Little or no shadow: buyers were in control from open to close. Strong bullish sentiment." : "Little or no shadow: sellers were in control from open to close. Strong bearish sentiment."];
      if (dn >= 2 * body && up <= 0.15 * range) return ["Hammer / hanging man", "A small body near the high and a long lower shadow. After a downtrend it's a hammer (possible bullish reversal); after an uptrend the same shape is a hanging man (possible bearish reversal)."];
      if (up >= 2 * body && dn <= 0.15 * range) return ["Shooting star / inverted hammer", "A small body near the low and a long upper shadow. After an uptrend it's a shooting star (possible bearish reversal); after a downtrend it's an inverted hammer."];
      if (body <= 0.35 * range && up >= 0.5 * body && dn >= 0.5 * body) return ["Spinning top", "A small body with shadows on both sides. Buyers and sellers were roughly balanced: indecision."];
      return [dir === "bullish" ? "Bullish candle" : "Bearish candle", dir === "bullish" ? "Close above open: buyers gained ground over the session." : "Close below open: sellers gained ground over the session."];
    }

    function render() {
      var O = o.value, C = cl.value;
      var H = Math.max(hi.value, O, C), L = Math.min(lo.value, O, C);
      var W = 640, Hh = 300, top = 20, bot = 280;
      function Y(v) { return bot - (v / 100) * (bot - top); }
      stage.textContent = "";
      var svg = s("svg", { viewBox: "0 0 " + W + " " + Hh, role: "img" }, stage);
      svg.setAttribute("aria-label", "Candle with open " + O + ", high " + H + ", low " + L + ", close " + C);
      [0, 25, 50, 75, 100].forEach(function (v) {
        s("line", { x1: 60, x2: 580, y1: Y(v), y2: Y(v), class: "vx-gridline" }, svg);
        s("text", { x: 52, y: Y(v) + 4, "text-anchor": "end", class: "vx-tick" }, svg, "₹" + v);
      });
      var cx = 300, bw = 56, bull = C >= O;
      var color = C > O ? "good" : C < O ? "bad" : "ink2";
      s("line", { x1: cx, x2: cx, y1: Y(H), y2: Y(L), class: "vx-wick", style: "stroke:var(--vx-" + color + ")" }, svg);
      s("rect", { x: cx - bw / 2, y: Y(Math.max(O, C)), width: bw, height: Math.max(Y(Math.min(O, C)) - Y(Math.max(O, C)), 2), rx: 3, style: "fill:var(--vx-" + color + ")" }, svg);
      function callout(v, label, side) {
        var x1 = side > 0 ? cx + bw / 2 + 6 : cx - bw / 2 - 6, x2 = side > 0 ? x1 + 40 : x1 - 40;
        s("line", { x1: x1, x2: x2, y1: Y(v), y2: Y(v), class: "vx-leader" }, svg);
        s("text", { x: x2 + (side > 0 ? 6 : -6), y: Y(v) + 4, "text-anchor": side > 0 ? "start" : "end", class: "vx-mark-label" }, svg, label + " ₹" + v);
      }
      callout(H, "High", 1); callout(L, "Low", 1);
      callout(O, "Open", -1); callout(C, "Close", -1);
      function brace(a, b, label) {
        if (Math.abs(Y(a) - Y(b)) < 14) return;
        var x = 470;
        s("path", { d: "M" + x + "," + Y(a) + "h8V" + Y(b) + "h-8", class: "vx-leader", fill: "none" }, svg);
        s("text", { x: x + 14, y: (Y(a) + Y(b)) / 2 + 4, class: "vx-tick" }, svg, label);
      }
      brace(H, Math.max(O, C), "Upper shadow");
      brace(Math.max(O, C), Math.min(O, C), "Body");
      brace(Math.min(O, C), L, "Lower shadow");
      var res = classify(O, H, L, C);
      verdict.textContent = "";
      h("strong", {}, verdict, res[0] + (C > O ? " · close above open (green)" : C < O ? " · close below open (red)" : ""));
      h("p", {}, verdict, res[1]);
      if (hi.value < Math.max(O, C) || lo.value > Math.min(O, C)) h("p", { class: "vx-note" }, verdict, "The high can't be below the body and the low can't be above it, so they were adjusted to fit.");
      void bull;
    }
    render();
  };

  // 3. Futures leverage and M2M ---------------------------------------------
  WIDGETS["futures-leverage"] = function (root) {
    var paths = {
      rise: [0.4, 0.6, -0.2, 0.5, 0.3, 0.7, -0.1, 0.4, 0.5, 0.6],
      choppy: [1.2, -1.5, 0.8, -1.1, 1.4, -0.9, 0.6, -1.3, 1.0, -0.4],
      fall: [-0.8, -1.2, 0.3, -1.9, -2.4, 0.5, -1.6, -0.7, 0.9, -1.1]
    };
    var c = controls(root);
    var side = choice(c, { label: "Position", value: "long", options: [["long", "Long (buy)"], ["short", "Short (sell)"]] }, render);
    var scen = choice(c, { label: "Illustrative price path", value: "choppy", options: [["rise", "Gradual rise"], ["choppy", "Choppy"], ["fall", "Sharp fall"]] }, render);
    var entry = slider(c, { label: "Entry price", min: 1000, max: 50000, step: 100, value: 24000, fmt: rupees }, render);
    var qty = slider(c, { label: "Quantity (one lot)", min: 1, max: 1500, step: 1, value: 75, fmt: function (v) { return v + " units"; } }, render);
    var mrg = slider(c, { label: "Initial margin", min: 5, max: 40, step: 0.5, value: 12, fmt: function (v) { return v + "% of contract value"; } }, render);
    var t = tiles(root), chart = lineChart(root);
    var tbl = h("div", { class: "vx-mini-table" }, root);

    function render() {
      var moves = paths[scen.value], dir = side.value === "long" ? 1 : -1;
      var cv = entry.value * qty.value, margin = cv * mrg.value / 100, maint = margin * 0.75;
      var price = entry.value, bal = margin, x = [0], balance = [margin], rows = [], firstCall = null;
      moves.forEach(function (m, i) {
        var next = price * (1 + m / 100), mtm = (next - price) * qty.value * dir;
        bal += mtm; price = next;
        x.push(i + 1); balance.push(bal);
        if (firstCall === null && bal < maint) firstCall = i + 1;
        rows.push([i + 1, price, mtm, bal]);
      });
      var pnl = bal - margin, move = price / entry.value - 1;
      t([
        { label: "Contract value", value: rupees(cv) },
        { label: "Margin blocked", value: rupees(margin), note: "leverage " + (100 / mrg.value).toFixed(1) + "×" },
        { label: "Price change", value: (move >= 0 ? "+" : "−") + pct(Math.abs(move), 2) },
        { label: "P&L on margin", value: (pnl >= 0 ? "+" : "−") + pct(Math.abs(pnl / margin), 1), note: rupees(pnl), tone: pnl >= 0 ? "good" : "bad" }
      ]);
      chart.draw({
        x: x,
        series: [{ name: "Margin account balance", color: "s1", values: balance }],
        refs: [{ y: maint, label: "Maintenance margin (illustrative 75%) " + compactRupees(maint) }],
        markers: firstCall ? [{ x: firstCall, y: balance[firstCall], label: "Margin call: top up", color: "bad" }] : [],
        xFmt: function (v) { return "Day " + v; }, yFmt: compactRupees, tipY: rupees, xTitle: "Trading day", includeZero: false,
        caption: "Profit or loss is settled into your account every day (mark-to-market). Price path is illustrative, not real data. Exchanges set actual margins and lot sizes."
      });
      tbl.textContent = "";
      var table = h("table", {}, tbl), hr = h("tr", {}, h("thead", {}, table));
      ["Day", "Settlement price", "Daily M2M", "Balance"].forEach(function (n) { h("th", {}, hr, n); });
      var tb = h("tbody", {}, table);
      rows.forEach(function (r) {
        var tr = h("tr", {}, tb);
        h("td", {}, tr, r[0]); h("td", {}, tr, rupees2(r[1])); h("td", {}, tr, rupees(r[2])); h("td", {}, tr, rupees(r[3]));
      });
    }
    render();
  };

  // 4. Option payoff builder -------------------------------------------------
  var STRATS = {
    "long-call": ["Long call", [["call", 1, 0]]],
    "long-put": ["Long put", [["put", 1, 0]]],
    "short-call": ["Short call", [["call", -1, 0]]],
    "short-put": ["Short put", [["put", -1, 0]]],
    "bull-call": ["Bull call spread", [["call", 1, 0], ["call", -1, 1]]],
    "bear-put": ["Bear put spread", [["put", 1, 0], ["put", -1, -1]]],
    "long-straddle": ["Long straddle", [["call", 1, 0], ["put", 1, 0]]],
    "short-straddle": ["Short straddle", [["call", -1, 0], ["put", -1, 0]]],
    "long-strangle": ["Long strangle", [["call", 1, 1], ["put", 1, -1]]],
    "short-strangle": ["Short strangle", [["call", -1, 1], ["put", -1, -1]]],
    "iron-condor": ["Iron condor", [["put", 1, -2], ["put", -1, -1], ["call", -1, 1], ["call", 1, 2]]]
  };
  WIDGETS["option-payoff"] = function (root) {
    var c = controls(root);
    var strat = dropdown(c, { label: "Strategy", value: root.dataset.strategy || "bull-call", options: Object.keys(STRATS).map(function (k) { return [k, STRATS[k][0]]; }) }, render);
    var spot = slider(c, { label: "Spot price today", min: 5000, max: 50000, step: 100, value: 24000, fmt: rupees }, render);
    var width = slider(c, { label: "Strike gap between legs", min: 50, max: 1500, step: 50, value: 200, fmt: rupees }, render);
    var iv = slider(c, { label: "Implied volatility", min: 5, max: 60, step: 1, value: 14, fmt: function (v) { return v + "%"; } }, render);
    var days = slider(c, { label: "Days to expiry", min: 1, max: 90, step: 1, value: 15, fmt: function (v) { return v + " days"; } }, render);
    var qty = slider(c, { label: "Quantity (one lot)", min: 1, max: 1500, step: 1, value: 75, fmt: function (v) { return v + " units"; } }, render);
    var t = tiles(root), chart = lineChart(root), legs = h("div", { class: "vx-mini-table" }, root);

    function render() {
      var S = spot.value, step = 50, atm = Math.round(S / step) * step, T = days.value / 365, sig = iv.value / 100, r = 0.065;
      var spec = STRATS[strat.value][1].map(function (l) {
        var K = atm + l[2] * width.value, prem = bs(l[0], S, K, T, r, sig).price;
        return { type: l[0], side: l[1], K: K, prem: prem };
      });
      function payoff(P) {
        return spec.reduce(function (sum, l) {
          var intrinsic = l.type === "call" ? Math.max(P - l.K, 0) : Math.max(l.K - P, 0);
          return sum + l.side * (intrinsic - l.prem) * qty.value;
        }, 0);
      }
      var lo = S * 0.88, hiP = S * 1.12, x = range(lo, hiP, 241), y = x.map(payoff);
      var net = spec.reduce(function (sum, l) { return sum - l.side * l.prem; }, 0) * qty.value;
      // Payoff is piecewise linear with kinks at the strikes, so its extremes over
      // prices >= 0 are at 0, at a strike, or unbounded to the right.
      var far = S * 100, slopeR = payoff(far + 1) - payoff(far);
      var cands = [0].concat(spec.map(function (l) { return l.K; }), [far]).map(payoff);
      var maxProfit = slopeR > 1e-9 ? "Unlimited" : rupees(Math.max.apply(null, cands));
      var maxLoss = slopeR < -1e-9 ? "Unlimited" : rupees(Math.min.apply(null, cands));
      var bes = [];
      for (var i = 1; i < x.length; i++) {
        if ((y[i - 1] < 0) !== (y[i] < 0)) bes.push(x[i - 1] + (x[i] - x[i - 1]) * (-y[i - 1] / (y[i] - y[i - 1])));
      }
      t([
        { label: net < 0 ? "Net premium paid" : "Net premium received", value: rupees(Math.abs(net)) },
        { label: "Max profit (at expiry)", value: maxProfit },
        { label: "Max loss (at expiry)", value: maxLoss },
        { label: "Breakeven", value: bes.length ? bes.map(function (b) { return inr0.format(Math.round(b)); }).join(" and ") : "None in view" }
      ]);
      chart.draw({
        x: x,
        series: [{ name: "Profit or loss at expiry", color: "s1", values: y }],
        shadeZero: true, includeZero: true,
        vrefs: [{ x: S, label: "Spot now " + inr0.format(S) }],
        markers: bes.map(function (b) { return { x: b, y: 0, color: "ink2" }; }),
        xFmt: function (v) { return inr0.format(Math.round(v / 10) * 10); }, tipX: function (v) { return "Expiry at " + rupees(v); },
        yFmt: compactRupees, tipY: rupees, xTitle: "Underlying price at expiry", yTitle: "P&L (₹)",
        caption: "Premiums are estimated with Black-Scholes from the volatility and days you set (6.5% interest, no dividends), so they're illustrative. Payoff ignores brokerage and taxes."
      });
      legs.textContent = "";
      var table = h("table", {}, legs), hr = h("tr", {}, h("thead", {}, table));
      ["Leg", "Strike", "Estimated premium"].forEach(function (n) { h("th", {}, hr, n); });
      var tb = h("tbody", {}, table);
      spec.forEach(function (l) {
        var tr = h("tr", {}, tb);
        h("td", {}, tr, (l.side > 0 ? "Buy " : "Sell ") + l.type);
        h("td", {}, tr, inr0.format(l.K));
        h("td", {}, tr, rupees2(l.prem));
      });
    }
    render();
  };

  // 5. Option Greeks ----------------------------------------------------------
  WIDGETS["option-greeks"] = function (root) {
    var c = controls(root);
    var type = choice(c, { label: "Option", value: "call", options: [["call", "Call"], ["put", "Put"]] }, render);
    var spot = slider(c, { label: "Spot price", min: 5000, max: 50000, step: 50, value: 24000, fmt: rupees }, render);
    var strike = slider(c, { label: "Strike price", min: 5000, max: 50000, step: 50, value: 24200, fmt: rupees }, render);
    var days = slider(c, { label: "Days to expiry", min: 1, max: 120, step: 1, value: 20, fmt: function (v) { return v + " days"; } }, render);
    var iv = slider(c, { label: "Implied volatility", min: 5, max: 80, step: 1, value: 15, fmt: function (v) { return v + "%"; } }, render);
    var rate = slider(c, { label: "Interest rate", min: 0, max: 12, step: 0.25, value: 6.5, fmt: function (v) { return v + "%"; } }, render);
    var t = tiles(root), chart = lineChart(root), say = note(root, "vx-insight");

    function render() {
      var S = spot.value, K = strike.value, T = days.value / 365, sig = iv.value / 100, r = rate.value / 100, ty = type.value;
      var g = bs(ty, S, K, T, r, sig);
      var intrinsic = ty === "call" ? Math.max(S - K, 0) : Math.max(K - S, 0);
      var money = Math.abs(S - K) < S * 0.005 ? "at the money" : (ty === "call" ? S > K : S < K) ? "in the money" : "out of the money";
      t([
        { label: "Premium", value: rupees2(g.price), note: "intrinsic " + rupees2(intrinsic) + " + time " + rupees2(g.price - intrinsic) },
        { label: "Delta", value: g.delta.toFixed(2), note: "premium moves ₹" + Math.abs(g.delta).toFixed(2) + " per ₹1" },
        { label: "Gamma", value: g.gamma.toFixed(5), note: "change in delta per ₹1" },
        { label: "Theta", value: rupees2(g.theta), note: "per day, all else equal" },
        { label: "Vega", value: rupees2(g.vega), note: "per 1% change in volatility" }
      ]);
      say("This " + ty + " is " + money + ". " +
        (money === "at the money" ? "At the money, time value and gamma are at their highest, and theta bites hardest close to expiry." :
          money === "in the money" ? "Deep in the money, the option behaves more like the underlying: delta approaches " + (ty === "call" ? "1" : "−1") + "." :
            "Out of the money, the premium is all time value, and it decays towards zero as expiry approaches."));
      var x = range(S * 0.9, S * 1.1, 161);
      chart.draw({
        x: x,
        series: [
          { name: "Premium today (" + days.value + " days left)", color: "s1", values: x.map(function (p) { return bs(ty, p, K, T, r, sig).price; }) },
          { name: "Value at expiry (intrinsic)", color: "s2", values: x.map(function (p) { return ty === "call" ? Math.max(p - K, 0) : Math.max(K - p, 0); }) }
        ],
        vrefs: [{ x: K, label: "Strike " + inr0.format(K) }],
        markers: [{ x: S, y: g.price, label: "Now " + rupees2(g.price) }],
        includeZero: true,
        xFmt: function (v) { return inr0.format(Math.round(v / 10) * 10); }, tipX: function (v) { return "Spot " + rupees(v); },
        yFmt: function (v) { return "₹" + inr0.format(v); }, tipY: rupees2, xTitle: "Underlying price", yTitle: "Option value (₹)",
        caption: "Black-Scholes values, no dividends. The gap between the two lines is time value: it shrinks every day until expiry."
      });
    }
    render();
  };

  // 6. Volatility and the normal distribution -----------------------------------
  WIDGETS["volatility-ranges"] = function (root) {
    var c = controls(root);
    var spot = slider(c, { label: "Spot price", min: 1000, max: 50000, step: 100, value: 24000, fmt: rupees }, render);
    var iv = slider(c, { label: "Annual volatility", min: 5, max: 80, step: 1, value: 14, fmt: function (v) { return v + "%"; } }, render);
    var days = slider(c, { label: "Days ahead", min: 1, max: 365, step: 1, value: 30, fmt: function (v) { return v + " days"; } }, render);
    var target = slider(c, { label: "Price level to test", min: 1000, max: 60000, step: 50, value: 25000, fmt: rupees }, render);
    var t = tiles(root), chart = lineChart(root);

    function render() {
      var S = spot.value, sd = S * (iv.value / 100) * Math.sqrt(days.value / 365);
      var x = range(S - 3.2 * sd, S + 3.2 * sd, 241);
      var y = x.map(function (p) { return normPdf((p - S) / sd); });
      var X = clamp(target.value, x[0], x[x.length - 1]);
      var pAbove = 1 - normCdf((target.value - S) / sd);
      t([
        { label: "1 SD move (" + days.value + " days)", value: "±" + rupees(sd), note: "±" + pct(sd / S, 1) },
        { label: "~68% chance between", value: inr0.format(Math.round(S - sd)) + "–" + inr0.format(Math.round(S + sd)) },
        { label: "~95% chance between", value: inr0.format(Math.round(S - 2 * sd)) + "–" + inr0.format(Math.round(S + 2 * sd)) },
        { label: "Chance of closing above " + inr0.format(target.value), value: pct(pAbove, 1) }
      ]);
      chart.draw({
        x: x,
        series: [{ name: "Likelihood", color: "s1", values: y }],
        bands: [{ x0: S - 2 * sd, x1: S + 2 * sd, strength: 0.12 }, { x0: S - sd, x1: S + sd, strength: 0.22 }],
        vrefs: [{ x: X, label: "Test level " + inr0.format(target.value) }],
        yMin: 0, xTicks: [-2, -1, 0, 1, 2].map(function (k) { return S + k * sd; }),
        xFmt: function (v) { return inr0.format(Math.round(v)); }, tipX: function (v) { return "Price " + rupees(v) + " (" + ((v - S) / sd).toFixed(2) + " SD)"; },
        yFmt: function () { return ""; }, tipY: function (v) { return "Relative likelihood " + v.toFixed(2); },
        xTitle: "Price after " + days.value + " days (ticks at −2, −1, 0, +1, +2 SD)",
        caption: "Assumes returns are normally distributed, as the options module does. The darker band is ±1 SD (about 68%); the lighter band is ±2 SD (about 95%). Real markets have fatter tails."
      });
    }
    render();
  };

  // 7. Bond price vs yield ------------------------------------------------------
  WIDGETS["bond-yield"] = function (root) {
    var c = controls(root);
    var coupon = slider(c, { label: "Coupon rate", min: 0, max: 12, step: 0.05, value: 7.1, fmt: function (v) { return v.toFixed(2) + "%"; } }, render);
    var mat = slider(c, { label: "Long bond maturity", min: 3, max: 40, step: 1, value: 10, fmt: function (v) { return v + " years"; } }, render);
    var yld = slider(c, { label: "Market yield now", min: 3, max: 14, step: 0.05, value: 7.1, fmt: function (v) { return v.toFixed(2) + "%"; } }, render);
    var t = tiles(root), chart = lineChart(root);

    function price(cpn, years, y) {
      var n = Math.round(years * 2), c2 = cpn / 2, y2 = y / 2, p = 0;
      for (var i = 1; i <= n; i++) p += c2 / Math.pow(1 + y2, i);
      return p + 100 / Math.pow(1 + y2, n);
    }
    function modDur(cpn, years, y) {
      var e = 0.0001;
      return (price(cpn, years, y - e) - price(cpn, years, y + e)) / (2 * price(cpn, years, y) * e);
    }
    function render() {
      var cp = coupon.value, Y0 = yld.value / 100, x = range(0.03, 0.14, 221);
      var long = x.map(function (y) { return price(cp, mat.value, y); });
      var short = x.map(function (y) { return price(cp, 2, y); });
      var pL = price(cp, mat.value, Y0), pS = price(cp, 2, Y0);
      var dL = modDur(cp, mat.value, Y0), dS = modDur(cp, 2, Y0);
      var upL = price(cp, mat.value, Y0 + 0.01) / pL - 1, upS = price(cp, 2, Y0 + 0.01) / pS - 1;
      t([
        { label: mat.value + "-year bond price", value: rupees2(pL), note: "per ₹100 face value" },
        { label: "2-year bond price", value: rupees2(pS), note: "per ₹100 face value" },
        { label: "If yields rise 1%", value: pct(upL, 1).replace("-", "−") + " / " + pct(upS, 1).replace("-", "−"), note: mat.value + "-year / 2-year price change" },
        { label: "Modified duration", value: dL.toFixed(1) + " / " + dS.toFixed(1), note: mat.value + "-year / 2-year" }
      ]);
      chart.draw({
        x: x,
        series: [
          { name: mat.value + "-year bond", color: "s1", values: long },
          { name: "2-year bond", color: "s2", values: short }
        ],
        refs: [{ y: 100, label: "Par ₹100" }],
        vrefs: [{ x: Y0, label: "Yield now " + (Y0 * 100).toFixed(2) + "%" }],
        markers: [{ x: Y0, y: pL, color: "s1" }, { x: Y0, y: pS, color: "s2" }],
        xFmt: function (v) { return (v * 100).toFixed(0) + "%"; }, tipX: function (v) { return "Yield " + (v * 100).toFixed(2) + "%"; },
        yFmt: function (v) { return "₹" + v; }, tipY: rupees2, xTitle: "Market yield", yTitle: "Price (₹ per ₹100)",
        caption: "Both bonds pay the same coupon twice a year. When the market yield equals the coupon, the price is ₹100 (par). Longer maturity means a steeper curve: more price change for the same move in yields."
      });
    }
    render();
  };

  // 8. Diversification --------------------------------------------------------
  WIDGETS.diversification = function (root) {
    var c = controls(root);
    var sa = slider(c, { label: "Volatility of stock A", min: 5, max: 60, step: 1, value: 30, fmt: function (v) { return v + "%"; } }, render);
    var sb = slider(c, { label: "Volatility of stock B", min: 5, max: 60, step: 1, value: 20, fmt: function (v) { return v + "%"; } }, render);
    var rho = slider(c, { label: "Correlation between A and B", min: -1, max: 1, step: 0.05, value: 0.2, fmt: function (v) { return v.toFixed(2); } }, render);
    var w = slider(c, { label: "Weight in stock A", min: 0, max: 100, step: 1, value: 50, fmt: function (v) { return v + "% A, " + (100 - v) + "% B"; } }, render);
    var t = tiles(root), chart = lineChart(root);

    function vol(wa) {
      var a = sa.value / 100, b = sb.value / 100, wb = 1 - wa;
      return Math.sqrt(Math.max(wa * wa * a * a + wb * wb * b * b + 2 * wa * wb * rho.value * a * b, 0));
    }
    function render() {
      var x = range(0, 1, 101), y = x.map(vol), lin = x.map(function (wa) { return wa * sa.value / 100 + (1 - wa) * sb.value / 100; });
      var minI = 0;
      y.forEach(function (v, i) { if (v < y[minI]) minI = i; });
      var wa = w.value / 100, pv = vol(wa), naive = wa * sa.value / 100 + (1 - wa) * sb.value / 100;
      t([
        { label: "Portfolio volatility", value: pct(pv, 1), note: "at " + w.value + "% in A" },
        { label: "Risk removed by diversifying", value: pct(naive - pv, 1), note: "vs " + pct(naive, 1) + " with no diversification" },
        { label: "Lowest-risk mix", value: Math.round(x[minI] * 100) + "% A", note: "volatility " + pct(y[minI], 1) }
      ]);
      chart.draw({
        x: x,
        series: [
          { name: "Portfolio volatility", color: "s1", values: y },
          { name: "If correlation were +1 (no diversification)", color: "s2", values: lin, dash: true }
        ],
        markers: [{ x: wa, y: pv, label: "Your mix " + pct(pv, 1) }],
        yMin: 0, includeZero: true,
        xFmt: function (v) { return Math.round(v * 100) + "% A"; }, yFmt: function (v) { return pct(v, 0); }, tipY: function (v) { return pct(v, 1); },
        xTitle: "Share of the portfolio in stock A", yTitle: "Annual volatility",
        caption: "Two-stock portfolio. The lower the correlation, the further the blue curve dips below the dashed line: that dip is the benefit of diversification."
      });
    }
    render();
  };

  // 9. Position sizing simulator -----------------------------------------------
  WIDGETS["position-sizing"] = function (root) {
    var c = controls(root);
    var risk = slider(c, { label: "Risk per trade", min: 0.25, max: 25, step: 0.25, value: 2, fmt: function (v) { return v + "% of capital"; } }, render);
    var win = slider(c, { label: "Win rate", min: 20, max: 80, step: 1, value: 45, fmt: function (v) { return v + "%"; } }, render);
    var rr = slider(c, { label: "Reward : risk", min: 0.5, max: 4, step: 0.1, value: 1.8, fmt: function (v) { return v.toFixed(1) + " : 1"; } }, render);
    var n = slider(c, { label: "Number of trades", min: 20, max: 300, step: 10, value: 100, fmt: function (v) { return v + " trades"; } }, render);
    var t = tiles(root), chart = lineChart(root);
    var reseed = h("button", { type: "button", class: "md-button vx-chip" }, root, "Run a new simulation");
    var seed = 7;
    reseed.addEventListener("click", function () { seed += 1; render(); });

    function render() {
      var rnd = mulberry32(seed), N = n.value, P = 400, f = risk.value / 100, p = win.value / 100, R = rr.value;
      var finals = [], dds = [], ruined = 0, cols = [];
      for (var k = 0; k <= N; k++) cols.push([]);
      for (var j = 0; j < P; j++) {
        var eq = 100, peak = 100, dd = 0;
        cols[0].push(eq);
        for (var i = 1; i <= N; i++) {
          eq *= rnd() < p ? 1 + f * R : 1 - f;
          peak = Math.max(peak, eq); dd = Math.max(dd, 1 - eq / peak);
          cols[i].push(eq);
        }
        finals.push(eq); dds.push(dd);
        if (eq < 50) ruined++;
      }
      function q(arr, qq) { var a = arr.slice().sort(function (m, k2) { return m - k2; }); return a[Math.floor(qq * (a.length - 1))]; }
      var x = range(0, N, N + 1);
      var exp = p * R - (1 - p);
      var kelly = p - (1 - p) / R;
      t([
        { label: "Edge per trade", value: (exp >= 0 ? "+" : "") + exp.toFixed(2) + "R", note: exp > 0 ? "positive expectancy" : "negative expectancy: no sizing fixes this", tone: exp > 0 ? "good" : "bad" },
        { label: "Median ending capital", value: "₹" + inr0.format(q(finals, 0.5)), note: "starting from ₹100" },
        { label: "Median worst drawdown", value: pct(q(dds, 0.5), 0) },
        { label: "Runs that lost half or more", value: pct(ruined / P, 0) },
        { label: "Kelly fraction", value: kelly > 0 ? pct(kelly, 1) : "0%", note: "growth-optimal risk; traders often use a fraction of it" }
      ]);
      chart.draw({
        x: x,
        series: [
          { name: "Lucky runs (90th percentile)", color: "s3", values: cols.map(function (col) { return q(col, 0.9); }) },
          { name: "Median run", color: "s1", values: cols.map(function (col) { return q(col, 0.5); }) },
          { name: "Unlucky runs (10th percentile)", color: "s2", values: cols.map(function (col) { return q(col, 0.1); }) }
        ],
        refs: [{ y: 100, label: "Starting capital ₹100" }],
        includeZero: true,
        xFmt: function (v) { return Math.round(v); }, tipX: function (v) { return "After " + Math.round(v) + " trades"; },
        yFmt: function (v) { return "₹" + inr0.format(v); }, tipY: function (v) { return "₹" + inr0.format(v); },
        xTitle: "Trade number", yTitle: "Capital (₹)",
        caption: "Simulated: 400 random sequences of trades with the win rate and reward:risk you set, each trade risking a fixed share of current capital. Not a forecast."
      });
    }
    render();
  };

  // ------------------------------------------------------------------ mount
  function init() {
    document.querySelectorAll(".vx[data-widget]").forEach(function (el) {
      if (el.dataset.ready) return;
      var fn = WIDGETS[el.dataset.widget];
      if (!fn) return;
      el.dataset.ready = "1";
      try { fn(el); } catch (e) { el.textContent = "This explainer couldn't load."; if (window.console) console.error(e); }
    });
  }
  if (window.document$ && typeof window.document$.subscribe === "function") window.document$.subscribe(init);
  else document.addEventListener("DOMContentLoaded", init);
})();
