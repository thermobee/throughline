// Plan builder. Runs entirely in the browser against /graph.json.
//
// No answer leaves this page: build-doc.md s12 q1 asked whether the cross-check works
// without account linking, and this file is the answer.
//
// The clause logic here must stay identical to checks.py. Both are exercised by the
// same fixtures in tests/.

(function () {
  "use strict";

  var graph = null;
  var form = document.getElementById("questionnaire");
  var target = document.getElementById("plan");
  if (!form || !target) return;

  fetch("/graph.json")
    .then(function (r) { return r.json(); })
    .then(function (data) { graph = data; render(); })
    .catch(function () {
      target.innerHTML =
        '<p class="warn">Could not load the program graph. ' +
        'The full order is at <a href="/sequence/">the sequence</a>.</p>';
    });

  form.addEventListener("change", render);
  form.addEventListener("reset", function () { window.setTimeout(render, 0); });

  function answers() {
    var out = {};
    var data = new FormData(form);
    data.forEach(function (value, key) {
      if (value !== "") out[key] = value;
    });
    return out;
  }

  function clauseMatches(clause, given) {
    return Object.keys(clause).every(function (questionId) {
      var value = given[questionId];
      return value !== undefined && clause[questionId].indexOf(value) !== -1;
    });
  }

  function byId(id) {
    return graph.nodes.filter(function (n) { return n.id === id; })[0];
  }

  function excluded(node, given) {
    return node.excluded_by.some(function (blocker) {
      return blocker === "odsp" && given.q_odsp_status === "receiving";
    });
  }

  function surfaced(given) {
    return graph.nodes.filter(function (node) {
      if (!node.surface_when.length) return false;
      if (excluded(node, given)) return false;
      return node.surface_when.some(function (clause) { return clauseMatches(clause, given); });
    });
  }

  function closure(ids) {
    var out = ids.slice();
    for (var i = 0; i < out.length; i++) {
      var node = byId(out[i]);
      if (!node) continue;
      node.requires.forEach(function (dep) {
        if (out.indexOf(dep) === -1) out.push(dep);
      });
    }
    return out;
  }

  // Kahn's algorithm, tie-broken by sequence_weight then id, matching graph.py.
  function ordered(ids) {
    var present = ids.filter(function (id) { return !!byId(id); });
    var incoming = {};
    present.forEach(function (id) {
      var node = byId(id);
      var deps = node.requires.concat(node.sequence_after).filter(function (d) {
        return present.indexOf(d) !== -1;
      });
      incoming[id] = deps.filter(function (d, i, a) { return a.indexOf(d) === i; });
    });

    var sortKey = function (a, b) {
      var na = byId(a), nb = byId(b);
      return na.sequence_weight - nb.sequence_weight || (a < b ? -1 : a > b ? 1 : 0);
    };

    var ready = present.filter(function (id) { return !incoming[id].length; }).sort(sortKey);
    var result = [];
    while (ready.length) {
      var current = ready.shift();
      result.push(current);
      delete incoming[current];
      var freed = [];
      Object.keys(incoming).forEach(function (other) {
        var at = incoming[other].indexOf(current);
        if (at !== -1) {
          incoming[other].splice(at, 1);
          if (!incoming[other].length) freed.push(other);
        }
      });
      ready = ready.concat(freed).sort(sortKey);
    }
    // Anything left is in a cycle. Validation blocks that at build time; append rather
    // than silently dropping a program from someone's plan.
    return result.concat(Object.keys(incoming));
  }

  function satisfied(depId, given) {
    if (depId === "dtc") return given.q_dtc_status === "approved";
    if (depId === "file-tax-return") return given.q_filed_return === "yes";
    if (depId === "odsp") return given.q_odsp_status === "receiving";
    return false;
  }

  function esc(text) {
    return String(text).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function render() {
    if (!graph) return;
    var given = answers();
    var html = "";

    if (!Object.keys(given).length) {
      target.innerHTML =
        '<p class="empty">Answer a question above and the plan appears here. ' +
        'Nothing is sent anywhere.</p>';
      return;
    }

    var hits = graph.checks
      .filter(function (c) { return clauseMatches(c.when, given); })
      .sort(function (a, b) {
        var rank = { critical: 0, high: 1, info: 2 };
        return (rank[a.severity] - rank[b.severity]) || (a.id < b.id ? -1 : 1);
      });

    if (hits.length) {
      html += '<h2>Check these first</h2>';
      hits.forEach(function (c) {
        html += '<article class="check sev-' + esc(c.severity) + '">';
        html += '<h3>' + esc(c.title) + ' <span class="tag sev">' + esc(c.severity) + "</span></h3>";
        html += "<p>" + esc(c.say) + "</p>";
        if (c.then) html += '<p class="then"><strong>Then:</strong> ' + esc(c.then) + "</p>";
        if (c.links.length) {
          html += '<p class="links">' + c.links.map(function (id) {
            var n = byId(id);
            return n ? '<a href="' + esc(n.url) + '">' + esc(n.short_name) + "</a>" : "";
          }).join(" &middot; ") + "</p>";
        }
        html += "</article>";
      });
    }

    var ids = closure(surfaced(given).map(function (n) { return n.id; }));
    var plan = ordered(ids);

    if (plan.length) {
      html += "<h2>In this order</h2>";
      html += '<ol class="sequence">';
      plan.forEach(function (id, index) {
        var node = byId(id);
        var blocked = node.requires.filter(function (d) { return !satisfied(d, given); });
        var isDone = satisfied(node.id, given);
        html += '<li class="step ' + esc(node.jurisdiction) +
                (isDone ? " done" : blocked.length ? " blocked" : "") + '">';
        html += '<div class="step-head"><span class="pos">' + (index + 1) + "</span>";
        html += '<h3><a href="' + esc(node.url) + '">' + esc(node.name) + "</a></h3>";
        html += '<span class="tag">' + esc(node.jurisdiction) + "</span>";
        if (node.gateway) html += '<span class="tag gateway">Gateway</span>';
        html += "</div>";

        if (satisfied(node.id, given)) {
          html += '<p class="opens done">Already done, according to your answers.</p>';
        } else if (blocked.length) {
          html += '<p class="requires">Cannot start yet. Requires ' + blocked.map(function (d) {
            var b = byId(d);
            return b ? '<a href="' + esc(b.url) + '">' + esc(b.short_name) + "</a>" : esc(d);
          }).join(", ") + " first.</p>";
        } else if (node.gateway && node.unlocks.length) {
          html += '<p class="opens">Ready now. Approval here opens ' + node.unlocks.length + " further programs.</p>";
        } else {
          html += '<p class="opens">Ready now.</p>';
        }

        if (node.apply_route) html += "<p>" + esc(node.apply_route) + "</p>";
        if (node.third_party_who && node.third_party_who !== "None") {
          html += '<p class="tp">Needs a third party: ' + esc(node.third_party_who) + "</p>";
        }
        if (node.timeline) html += '<p class="timing">' + esc(node.timeline) + "</p>";
        html += "</li>";
      });
      html += "</ol>";
    } else {
      html += '<p class="empty">Nothing surfaced from these answers. That is a result worth ' +
              'reporting if it looks wrong: see <a href="/sequence/">the full sequence</a>.</p>';
    }

    html += '<p class="caveat">This is not a determination of eligibility. It is a reading ' +
            'order. Confirm everything against the official pages linked on each program.</p>';

    target.innerHTML = html;
  }
})();
