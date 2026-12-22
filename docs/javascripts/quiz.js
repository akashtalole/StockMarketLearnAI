// Module quizzes. Questions are embedded in each module page as JSON
// (generated from data/quizzes.yml). Best scores are kept in localStorage only.
(function () {
  "use strict";
  var KEY = "varsity-quiz-v1";
  var PASS = 0.7;

  function load() {
    try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; }
  }
  function save(state) {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* storage unavailable */ }
  }
  function h(tag, attrs, parent, text) {
    var n = document.createElement(tag);
    for (var k in attrs || {}) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    if (parent) parent.appendChild(n);
    return n;
  }
  function shuffle(a) {
    a = a.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }
  function pct(x) { return Math.round(x * 100) + "%"; }

  function bestText(rec) {
    if (!rec) return "Not attempted yet";
    return "Best score " + rec.best + "/" + rec.total + " (" + pct(rec.best / rec.total) + ")" +
      (rec.best / rec.total >= PASS ? ", passed" : "") + " · " + rec.attempts + (rec.attempts === 1 ? " attempt" : " attempts");
  }

  function mount(el) {
    if (el.dataset.ready) return;
    el.dataset.ready = "1";
    var data;
    try { data = JSON.parse(el.querySelector("script[type='application/json']").textContent); }
    catch (e) { el.textContent = "This quiz couldn't load."; return; }
    var module = el.dataset.module, body = h("div", { class: "vq-body" }, el);
    var uid = "vq-" + module;

    function start() {
      body.textContent = "";
      var head = h("div", { class: "vq-head" }, body);
      h("span", { class: "vq-best-line" }, head, bestText(load()[module]));
      h("span", { class: "vq-pass" }, head, "Pass mark " + pct(PASS));

      var form = h("form", { class: "vq-form", novalidate: "" }, body);
      var questions = shuffle(data.map(function (q, i) { return { q: q, i: i }; }));
      var blocks = questions.map(function (item, n) {
        var fs = h("fieldset", { class: "vq-q" }, form);
        h("legend", {}, fs, (n + 1) + ". " + item.q.q);
        var opts = shuffle(item.q.options.map(function (text, k) { return { text: text, correct: k === 0 }; }));
        var labels = opts.map(function (opt, k) {
          var lab = h("label", { class: "vq-opt" }, fs);
          var input = h("input", { type: "radio", name: uid + "-" + n, value: String(k) }, lab);
          h("span", {}, lab, opt.text);
          input.addEventListener("change", update);
          return { el: lab, input: input, correct: opt.correct };
        });
        return { fs: fs, labels: labels, explain: item.q.explain };
      });

      var foot = h("div", { class: "vq-foot" }, form);
      var submit = h("button", { type: "submit", class: "md-button md-button--primary" }, foot, "Check answers");
      var count = h("span", { class: "vq-count", "aria-live": "polite" }, foot);

      function answered() {
        return blocks.filter(function (b) { return b.labels.some(function (l) { return l.input.checked; }); }).length;
      }
      function update() {
        var n = answered();
        count.textContent = n + " of " + blocks.length + " answered";
        submit.disabled = n < blocks.length;
      }
      update();

      form.addEventListener("submit", function (e) {
        e.preventDefault();
        if (answered() < blocks.length) return;
        var score = 0;
        blocks.forEach(function (b) {
          var chosen = b.labels.filter(function (l) { return l.input.checked; })[0];
          var right = chosen && chosen.correct;
          if (right) score++;
          b.fs.classList.add(right ? "is-right" : "is-wrong");
          b.labels.forEach(function (l) {
            l.input.disabled = true;
            if (l.correct) l.el.classList.add("vq-correct");
            else if (l === chosen) l.el.classList.add("vq-chosen-wrong");
          });
          var p = h("p", { class: "vq-explain" }, b.fs);
          h("strong", {}, p, right ? "Correct. " : "Not quite. ");
          p.appendChild(document.createTextNode(b.explain));
        });

        var state = load(), rec = state[module] || { best: 0, total: blocks.length, attempts: 0 };
        rec.attempts += 1;
        rec.total = blocks.length;
        rec.last = score;
        if (score > rec.best) rec.best = score;
        state[module] = rec;
        save(state);
        refreshBadges();

        var passed = score / blocks.length >= PASS;
        var result = h("div", { class: "vq-result " + (passed ? "is-pass" : "is-fail"), role: "status", tabindex: "-1" });
        body.insertBefore(result, form);
        h("strong", {}, result, "You scored " + score + "/" + blocks.length + " (" + pct(score / blocks.length) + "). ");
        result.appendChild(document.createTextNode(score === blocks.length
          ? "Perfect score. On to the next module."
          : passed
          ? "Passed. Review the ones you missed below, then move on to the next module."
          : "Below the pass mark. Read the explanations, revisit the study notes and chapters, then try again."));
        submit.remove();
        count.textContent = bestText(rec);
        var again = h("button", { type: "button", class: "md-button" }, foot, "Retake with new order");
        again.addEventListener("click", function () { start(); el.scrollIntoView({ behavior: "smooth", block: "start" }); });
        result.focus({ preventScroll: true });
        result.scrollIntoView({ behavior: "smooth", block: "center" });
      });
    }
    start();
  }

  function refreshBadges() {
    var state = load();
    document.querySelectorAll(".vq-badge").forEach(function (el) {
      var rec = state[el.dataset.module];
      el.textContent = "";
      if (!rec) { el.textContent = "–"; el.className = "vq-badge"; return; }
      var passed = rec.best / rec.total >= PASS;
      el.className = "vq-badge " + (passed ? "is-pass" : "is-fail");
      el.textContent = pct(rec.best / rec.total) + (passed ? " ✓ passed" : " · retake");
    });
    document.querySelectorAll(".vq-summary").forEach(function (el) {
      var mods = el.dataset.modules.split(","), passed = 0, tried = 0;
      mods.forEach(function (m) { var r = state[m]; if (r) { tried++; if (r.best / r.total >= PASS) passed++; } });
      el.textContent = "You've passed " + passed + " of " + mods.length + " module quizzes (" + tried + " attempted).";
    });
  }

  function init() {
    document.querySelectorAll(".vq[data-module]").forEach(mount);
    refreshBadges();
    document.querySelectorAll(".vq-reset").forEach(function (btn) {
      btn.onclick = function () {
        if (window.confirm("Clear all saved quiz scores in this browser?")) { save({}); refreshBadges(); }
      };
    });
  }
  if (window.document$ && typeof window.document$.subscribe === "function") window.document$.subscribe(init);
  else document.addEventListener("DOMContentLoaded", init);
})();
