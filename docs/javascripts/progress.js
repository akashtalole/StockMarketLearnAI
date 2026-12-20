// Chapter progress tracker. State is kept in localStorage only.
(function () {
  var KEY = "varsity-progress-v1";

  function load() {
    try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; }
  }
  function save(state) {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* storage unavailable */ }
  }
  function countFor(state, module) {
    var done = state[module] || {};
    return Object.keys(done).filter(function (k) { return done[k]; }).length;
  }
  function bar(done, total) {
    var pct = total ? Math.round((done / total) * 100) : 0;
    return '<span class="vp-bar"><span style="width:' + pct + '%"></span></span>' +
      '<span class="vp-text">' + done + " / " + total + " (" + pct + "%)</span>";
  }

  function render() {
    var state = load();
    document.querySelectorAll(".vp-check").forEach(function (box) {
      var m = box.dataset.module, id = box.dataset.id;
      box.checked = !!(state[m] && state[m][id]);
      box.onchange = function () {
        var s = load();
        s[m] = s[m] || {};
        if (box.checked) { s[m][id] = true; } else { delete s[m][id]; }
        save(s);
        renderSummaries(s);
      };
    });
    renderSummaries(state);

    document.querySelectorAll(".vp-reset").forEach(function (btn) {
      btn.onclick = function () {
        if (window.confirm("Clear all saved chapter progress in this browser?")) {
          save({});
          render();
        }
      };
    });
  }

  function renderSummaries(state) {
    document.querySelectorAll(".vp-summary, .vp-count").forEach(function (el) {
      var total = parseInt(el.dataset.total, 10) || 0;
      el.innerHTML = bar(Math.min(countFor(state, el.dataset.module), total), total);
    });
  }

  // Material's instant navigation swaps the page without a reload.
  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(render);
  } else {
    document.addEventListener("DOMContentLoaded", render);
  }
})();
