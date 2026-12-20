// AI tutor chat panel. Talks to the tutor API (tutor-api/), which runs one
// Claude Managed Agent per module. Configure the API URL with extra.ai_tutor.api_url.
(function () {
  var ACTIONS = [
    ["Explain simply", "Explain simply: give me an overview of this module from first principles."],
    ["Quiz me", "Quiz me: 5 multiple-choice questions on this module, answers at the end."],
    ["Flashcards", "Flashcards: 10 cards on the key terms and ideas of this module."],
    ["Worked example", "Worked example: walk me through one realistic numeric example from this module."]
  ];

  function apiUrl() {
    var cfg = window.VARSITY_TUTOR || {};
    return (cfg.apiUrl || "").replace(/\/+$/, "");
  }

  // ---- Minimal, safe Markdown renderer (escapes all HTML first) -------------
  function esc(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function inline(s) {
    s = esc(s);
    s = s.replace(/`([^`]+)`/g, "<code>$1</code>");
    s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    s = s.replace(/(^|[^*])\*([^*\s][^*]*)\*/g, "$1<em>$2</em>");
    s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, function (_, text, url) {
      return '<a href="' + url + '" target="_blank" rel="noopener nofollow">' + text + "</a>";
    });
    return s;
  }
  function isRow(l) { return /^\s*\|.*\|\s*$/.test(l); }
  function cells(l) { return l.trim().replace(/^\||\|$/g, "").split("|").map(function (c) { return inline(c.trim()); }); }
  function markdown(src) {
    var lines = src.replace(/\r/g, "").split("\n"), out = [], i = 0;
    while (i < lines.length) {
      var l = lines[i];
      if (/^```/.test(l)) {
        var code = []; i++;
        while (i < lines.length && !/^```/.test(lines[i])) code.push(lines[i++]);
        i++; out.push("<pre><code>" + esc(code.join("\n")) + "</code></pre>"); continue;
      }
      var h = l.match(/^(#{1,4})\s+(.*)$/);
      if (h) { out.push("<h" + (h[1].length + 2) + ">" + inline(h[2]) + "</h" + (h[1].length + 2) + ">"); i++; continue; }
      if (isRow(l) && i + 1 < lines.length && /^\s*\|?\s*:?-{2,}/.test(lines[i + 1])) {
        var head = cells(l), rows = []; i += 2;
        while (i < lines.length && isRow(lines[i])) rows.push(cells(lines[i++]));
        out.push("<table><thead><tr><th>" + head.join("</th><th>") + "</th></tr></thead><tbody>" +
          rows.map(function (r) { return "<tr><td>" + r.join("</td><td>") + "</td></tr>"; }).join("") + "</tbody></table>");
        continue;
      }
      if (/^\s*([-*]|\d+\.)\s+/.test(l)) {
        var ordered = /^\s*\d+\./.test(l), items = [];
        while (i < lines.length && /^\s*([-*]|\d+\.)\s+/.test(lines[i])) items.push(inline(lines[i++].replace(/^\s*([-*]|\d+\.)\s+/, "")));
        var tag = ordered ? "ol" : "ul";
        out.push("<" + tag + "><li>" + items.join("</li><li>") + "</li></" + tag + ">"); continue;
      }
      if (!l.trim()) { i++; continue; }
      var para = [];
      while (i < lines.length && lines[i].trim() && !/^(```|#{1,4}\s|\s*([-*]|\d+\.)\s)/.test(lines[i]) && !isRow(lines[i])) para.push(lines[i++]);
      if (!para.length) para.push(lines[i++]);
      out.push("<p>" + inline(para.join(" ")) + "</p>");
    }
    return out.join("");
  }

  // ---- SSE over fetch -------------------------------------------------------
  function postStream(url, body, onEvent) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    }).then(function (res) {
      if (!res.ok) {
        return res.json().catch(function () { return {}; }).then(function (j) {
          throw new Error(j.detail || ("Request failed (" + res.status + ")"));
        });
      }
      var reader = res.body.getReader(), dec = new TextDecoder(), buf = "";
      function pump() {
        return reader.read().then(function (r) {
          if (r.done) return;
          buf += dec.decode(r.value, { stream: true });
          var parts = buf.split("\n\n"); buf = parts.pop();
          parts.forEach(function (p) {
            var line = p.split("\n").filter(function (x) { return x.indexOf("data: ") === 0; })[0];
            if (line) { try { onEvent(JSON.parse(line.slice(6))); } catch (e) { /* ignore bad frame */ } }
          });
          return pump();
        });
      }
      return pump();
    });
  }

  // ---- Panel ----------------------------------------------------------------
  function mount(el) {
    if (el.dataset.ready) return;
    el.dataset.ready = "1";
    var module = el.dataset.module, title = el.dataset.title, api = apiUrl();
    var key = "varsity-tutor-session:" + module;

    if (!api) {
      el.innerHTML = '<div class="vt-off">🤖 The AI tutor isn\'t connected on this copy of the site. ' +
        'See <a href="' + el.dataset.help + '">AI tutor setup</a>.</div>';
      return;
    }

    el.innerHTML =
      '<details class="vt-panel" open><summary>🤖 Ask the AI tutor about ' + esc(title) + '</summary>' +
      '<div class="vt-actions"></div><div class="vt-log" aria-live="polite"></div>' +
      '<form class="vt-form"><textarea rows="2" maxlength="2000" placeholder="Ask a question about this module…" aria-label="Your question"></textarea>' +
      '<button type="submit" class="md-button md-button--primary">Send</button></form>' +
      '<div class="vt-foot"><span class="vt-status"></span><button type="button" class="vt-new">New chat</button></div>' +
      '<p class="vt-note">AI answers can be wrong and aren\'t investment advice. Messages go to Anthropic\'s Claude to generate replies.</p>' +
      "</details>";

    var log = el.querySelector(".vt-log"), form = el.querySelector("form"), input = form.querySelector("textarea"),
      sendBtn = form.querySelector("button"), status = el.querySelector(".vt-status"), busy = false;

    ACTIONS.forEach(function (a) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "md-button vt-chip"; b.textContent = a[0];
      b.onclick = function () { ask(a[1], a[0]); };
      el.querySelector(".vt-actions").appendChild(b);
    });
    el.querySelector(".vt-new").onclick = function () {
      sessionStorage.removeItem(key); log.innerHTML = ""; status.textContent = "Started a new chat.";
    };
    form.onsubmit = function (e) { e.preventDefault(); var q = input.value.trim(); if (q) { input.value = ""; ask(q); } };
    input.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); }
    });

    function bubble(cls, html) {
      var d = document.createElement("div"); d.className = "vt-msg " + cls; d.innerHTML = html;
      log.appendChild(d); log.scrollTop = log.scrollHeight; return d;
    }

    function ask(text, label) {
      if (busy) return;
      busy = true; sendBtn.disabled = true; status.textContent = "Thinking…";
      bubble("vt-user", esc(label || text));
      var current = null, previews = {}, finals = {};
      function target() { if (!current) current = bubble("vt-bot", ""); return current; }
      function render() {
        var ids = Object.keys(finals).concat(Object.keys(previews).filter(function (k) { return !finals[k]; }));
        target().innerHTML = markdown(ids.map(function (k) { return finals[k] || previews[k]; }).join("\n\n"));
        log.scrollTop = log.scrollHeight;
      }
      postStream(api + "/api/chat", { module: module, message: text, session_id: sessionStorage.getItem(key) }, function (ev) {
        if (ev.type === "session") sessionStorage.setItem(key, ev.session_id);
        else if (ev.type === "delta") { previews[ev.id] = (previews[ev.id] || "") + ev.text; render(); }
        else if (ev.type === "message") { finals[ev.id] = ev.text; render(); }
        else if (ev.type === "status") status.textContent = ev.text + "…";
        else if (ev.type === "error") bubble("vt-err", esc(ev.text));
        else if (ev.type === "done") {
          var notes = {
            budget_reached: "This chat reached its usage limit. Start a new chat to continue.",
            refusal: "The tutor couldn't help with that request.",
            timeout: "That took too long and was stopped. Try a shorter question.",
            terminated: "This chat has ended. Start a new chat to continue."
          };
          if (notes[ev.reason]) {
            bubble("vt-err", notes[ev.reason]);
            if (ev.reason !== "refusal" && ev.reason !== "timeout") sessionStorage.removeItem(key);
          }
        }
      }).catch(function (err) {
        bubble("vt-err", esc(err.message || "Couldn't reach the tutor."));
      }).then(function () {
        busy = false; sendBtn.disabled = false; status.textContent = "";
      });
    }
  }

  function init() { document.querySelectorAll(".vt-tutor").forEach(mount); }
  if (window.document$ && typeof window.document$.subscribe === "function") window.document$.subscribe(init);
  else document.addEventListener("DOMContentLoaded", init);
})();
