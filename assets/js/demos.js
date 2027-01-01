/* Interactive concept figures. Each one has a complete static state in the
   HTML, so these scripts only add stepping, selection and optional playback.
   Nothing here collects input or sends data anywhere. */
(function () {
  "use strict";

  var JE = window.JE || { motion: function () { return false; }, onMotion: function () {} };

  function all(scope, selector) { return Array.prototype.slice.call(scope.querySelectorAll(selector)); }
  function press(buttons, active) {
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b === active)); });
  }
  function label(button, playing, playText, pauseText) {
    button.setAttribute("aria-pressed", String(playing));
    button.textContent = playing ? pauseText : playText;
  }

  /* ------------------------------------------------ 01 reviewer findings */
  (function () {
    var fig = document.querySelector('[data-demo="review"]');
    if (!fig) { return; }
    var findings = all(fig, ".finding");
    var marks = all(fig, "mark");
    var playBtn = fig.querySelector("[data-review-play]");
    var index = 0;
    var playing = false;
    var timer = null;

    function select(i) {
      index = i;
      findings.forEach(function (f, k) {
        f.classList.toggle("is-active", k === i);
        f.setAttribute("aria-pressed", String(k === i));
      });
      var kind = findings[i].querySelector(".k-bad") ? "on-bad" : "on-warn";
      marks.forEach(function (m) {
        m.classList.remove("on-bad", "on-warn");
        if (Number(m.dataset.f) === i) { m.classList.add(kind); }
      });
    }
    function tick() {
      window.clearTimeout(timer);
      if (!playing) { return; }
      timer = window.setTimeout(function () {
        if (fig.classList.contains("live")) { select((index + 1) % findings.length); }
        tick();
      }, 3400);
    }
    function setPlaying(on) {
      playing = on;
      label(playBtn, playing, "Play walkthrough", "Pause walkthrough");
      tick();
    }

    findings.forEach(function (f, i) {
      f.addEventListener("click", function () { setPlaying(false); select(i); });
    });
    playBtn.hidden = false;
    playBtn.addEventListener("click", function () { setPlaying(!playing); });
    JE.onMotion(function (on) { if (!on) { setPlaying(false); } });
    select(0);
    setPlaying(JE.motion());
  })();

  /* ------------------------------------------------ 04 FPGA state stepper */
  (function () {
    var fig = document.querySelector('[data-demo="fpga"]');
    if (!fig) { return; }
    var hold = [2600, 1100, 2600, 1100];
    var names = ["S0, north-south green, east-west red", "S1, north-south yellow, east-west red",
      "S2, north-south red, east-west green", "S3, north-south red, east-west yellow"];
    var playBtn = fig.querySelector("[data-fpga-play]");
    var stepBtn = fig.querySelector("[data-fpga-step]");
    var status = fig.querySelector("[data-fpga-status]");
    var state = 0;
    var playing = false;
    var timer = null;

    function set(s, announce) {
      state = s;
      fig.dataset.s = String(s);
      if (announce && status) { status.textContent = "State " + names[s]; }
    }
    function tick() {
      window.clearTimeout(timer);
      if (!playing) { return; }
      timer = window.setTimeout(function () {
        if (fig.classList.contains("live")) { set((state + 1) % 4, false); }
        tick();
      }, hold[state]);
    }
    function setPlaying(on) {
      playing = on;
      label(playBtn, playing, "Play sequence", "Pause sequence");
      tick();
    }

    playBtn.hidden = false;
    stepBtn.hidden = false;
    playBtn.addEventListener("click", function () { setPlaying(!playing); });
    stepBtn.addEventListener("click", function () { setPlaying(false); set((state + 1) % 4, true); });
    JE.onMotion(function (on) { if (!on) { setPlaying(false); } });
    setPlaying(JE.motion());
  })();

  /* ------------------------------------------------ 05 password samples */
  (function () {
    var fig = document.querySelector('[data-demo="password"]');
    if (!fig) { return; }
    /* Synthetic samples, described by character class only. No real passwords. */
    var samples = [
      {
        desc: "One common word, all lower case.",
        map: "llllllll", score: 1, verdict: "Weak. It appears on common-password lists.",
        checks: [["warn", "Length", "8 characters"], ["bad", "Upper and lower case", "lower case only"],
          ["bad", "Digits", "none"], ["bad", "Symbols", "none"], ["ok", "Common patterns", "none found"],
          ["bad", "Common-password list", "match found"]],
        recs: ["Choose something that is not on common-password lists.", "Mix upper case, digits and symbols.",
          "Use a longer passphrase."]
      },
      {
        desc: "A capitalized word followed by a four-digit year.",
        map: "ulllllDDDD", score: 3, verdict: "Moderate. One predictable pattern.",
        checks: [["ok", "Length", "10 characters"], ["ok", "Upper and lower case", "both present"],
          ["ok", "Digits", "present"], ["warn", "Symbols", "none"], ["bad", "Common patterns", "word followed by a year"],
          ["ok", "Common-password list", "no match"]],
        recs: ["Add at least one symbol.", "Replace the word-plus-year pattern, which is easy to guess.",
          "A longer passphrase would score higher."]
      },
      {
        desc: "Unrelated words joined with digits and symbols.",
        map: "ulllSllllDDSulllSD", score: 5, verdict: "Strong on every check in this tool.",
        checks: [["ok", "Length", "18 characters"], ["ok", "Upper and lower case", "both present"],
          ["ok", "Digits", "present"], ["ok", "Symbols", "present"], ["ok", "Common patterns", "none found"],
          ["ok", "Common-password list", "no match"]],
        recs: ["No weaknesses found by these checks.", "Keep it unique to one account."]
      }
    ];
    var classes = { u: ["c-u", "upper case"], l: ["c-l", "lower case"], D: ["c-d", "digits"], S: ["c-s", "symbols"] };
    var buttons = all(fig, "[data-sample]");
    function part(name) { return fig.querySelector('[data-pw="' + name + '"]'); }
    function fill(el, items, build) {
      el.textContent = "";
      items.forEach(function (item) { el.appendChild(build(item)); });
    }

    function render(i) {
      var s = samples[i];
      part("desc").textContent = s.desc;
      var counts = {};
      fill(part("map"), s.map.split(""), function (ch) {
        var cell = document.createElement("i");
        cell.className = classes[ch][0];
        counts[classes[ch][1]] = (counts[classes[ch][1]] || 0) + 1;
        return cell;
      });
      part("map").setAttribute("aria-label", "Character classes: " + Object.keys(counts).map(function (k) {
        return counts[k] + " " + k;
      }).join(", ") + ". The characters are not shown.");
      part("score").textContent = String(s.score);
      part("meter").dataset.score = String(s.score);
      part("verdict").textContent = s.verdict;
      fill(part("checks"), s.checks, function (c) {
        var li = document.createElement("li");
        li.className = c[0];
        var a = document.createElement("span");
        var b = document.createElement("span");
        a.textContent = c[1];
        b.textContent = c[2];
        li.appendChild(a);
        li.appendChild(b);
        return li;
      });
      fill(part("recs"), s.recs, function (r) {
        var li = document.createElement("li");
        li.textContent = r;
        return li;
      });
      all(part("rows"), "tr").forEach(function (row, k) { row.classList.toggle("is-active", k === i); });
      press(buttons, buttons[i]);
    }
    buttons.forEach(function (b, i) { b.addEventListener("click", function () { render(i); }); });
  })();

  /* ------------------------------------------------ 10 expression stepper */
  (function () {
    var fig = document.querySelector('[data-demo="expr"]');
    if (!fig) { return; }
    var PREC = { "^": 4, "*": 3, "/": 3, "+": 2, "-": 2 };
    var WORD = { "+": "add", "-": "subtract", "*": "multiply", "/": "divide", "^": "raise to the power" };
    var exprButtons = all(fig, "[data-expr]");
    var playBtn = fig.querySelector("[data-expr-play]");
    var stepBtn = fig.querySelector("[data-expr-step]");
    var resetBtn = fig.querySelector("[data-expr-reset]");
    function el(name) { return fig.querySelector('[data-expr-el="' + name + '"]'); }

    function tokenize(text) { return text.match(/\d+(?:\.\d+)?|[-+*/^()]/g) || []; }
    function isNum(tok) { return /^\d/.test(tok); }
    function fmt(value) { return String(Math.round(value * 1e9) / 1e9); }
    function apply(op, a, b) {
      if (op === "+") { return a + b; }
      if (op === "-") { return a - b; }
      if (op === "*") { return a * b; }
      if (op === "/") { return a / b; }
      return Math.pow(a, b);
    }

    /* Build every snapshot of the walk-through once, then just show them. */
    function build(text) {
      var tokens = tokenize(text);
      var ops = [];
      var out = [];
      var vals = [];
      var steps = [];
      function snap(used, cur, msg, fresh) {
        steps.push({ used: used, cur: cur, ops: ops.slice().reverse(), out: out.slice(), vals: vals.slice().reverse(),
          msg: msg, fresh: fresh || "" });
      }
      snap(0, -1, "Start. Read the infix expression one token at a time, left to right.");
      tokens.forEach(function (tok, i) {
        if (isNum(tok)) {
          out.push(tok);
          snap(i + 1, i, "Read " + tok + ". A number goes straight to the output.", "out");
        } else if (tok === "(") {
          ops.push(tok);
          snap(i + 1, i, "Read ( and push it. It marks where this group began.", "ops");
        } else if (tok === ")") {
          while (ops.length && ops[ops.length - 1] !== "(") {
            var moved = ops.pop();
            out.push(moved);
            snap(i + 1, i, "Read ). Pop " + moved + " to the output until the matching ( is found.", "out");
          }
          ops.pop();
          snap(i + 1, i, "Discard the matching (. The group is complete.");
        } else {
          while (ops.length) {
            var top = ops[ops.length - 1];
            if (top === "(") { break; }
            var higher = PREC[top] > PREC[tok];
            var equalLeft = PREC[top] === PREC[tok] && tok !== "^";
            if (!higher && !equalLeft) { break; }
            out.push(ops.pop());
            snap(i, i, top + " on the stack binds at least as tightly as " + tok + ", so pop it to the output first.", "out");
          }
          var why = "";
          if (ops.length && ops[ops.length - 1] !== "(") {
            why = tok === "^" && ops[ops.length - 1] === "^"
              ? " ^ groups from the right, so the earlier ^ stays put."
              : " It binds tighter than " + ops[ops.length - 1] + ", which stays underneath.";
          }
          ops.push(tok);
          snap(i + 1, i, "Read " + tok + " and push it onto the operator stack." + why, "ops");
        }
      });
      while (ops.length) {
        var rest = ops.pop();
        out.push(rest);
        snap(tokens.length, -1, "Input finished. Pop " + rest + " to the output.", "out");
      }
      var postfix = out.slice();
      postfix.forEach(function (tok) {
        if (isNum(tok)) {
          vals.push(tok);
          snap(tokens.length, -1, "Evaluate: push " + tok + ".", "vals");
        } else {
          var b = Number(vals.pop());
          var a = Number(vals.pop());
          var r = fmt(apply(tok, a, b));
          vals.push(r);
          snap(tokens.length, -1, "Evaluate: pop " + fmt(a) + " and " + fmt(b) + ", " + WORD[tok] + ", push " + r + ".", "vals");
        }
      });
      snap(tokens.length, -1, "Finished. The stack holds one value, the result.");
      return { text: text, tokens: tokens, steps: steps, postfix: postfix, result: vals[0] };
    }

    function token(text, cls) {
      var li = document.createElement("li");
      li.textContent = text;
      if (cls) { li.className = cls; }
      return li;
    }
    function drawStack(target, items, fresh, emptyWord) {
      target.textContent = "";
      items.forEach(function (item, k) {
        var cls = [];
        if (k === 0) { cls.push("stack-top"); if (fresh) { cls.push("new"); } }
        if (!isNum(item)) { cls.push("op"); }
        target.appendChild(token(item, cls.join(" ")));
      });
      target.appendChild(token(items.length ? "NULL" : emptyWord, "stack-null"));
    }

    var run = build("2+3*4");
    var at = run.steps.length - 1;
    var playing = false;
    var timer = null;

    function draw() {
      var s = run.steps[at];
      var input = el("input");
      input.textContent = "";
      run.tokens.forEach(function (tok, k) {
        var cls = [];
        if (!isNum(tok)) { cls.push("op"); }
        if (k === s.cur) { cls.push("cur"); } else if (k < s.used) { cls.push("used"); }
        input.appendChild(token(tok, cls.join(" ")));
      });
      var output = el("output");
      output.textContent = "";
      s.out.forEach(function (tok, k) {
        var cls = [];
        if (!isNum(tok)) { cls.push("op"); }
        if (s.fresh === "out" && k === s.out.length - 1) { cls.push("new"); }
        output.appendChild(token(tok, cls.join(" ")));
      });
      drawStack(el("ops"), s.ops, s.fresh === "ops", "empty");
      drawStack(el("vals"), s.vals, s.fresh === "vals", "empty");
      el("msg").textContent = s.msg;
      var done = at === run.steps.length - 1;
      el("console").textContent = "infix    " + run.text + "\npostfix  " + (s.out.length ? s.out.join(" ") : "…") +
        "\nresult   " + (done ? run.result : "…");
    }
    function tick() {
      window.clearTimeout(timer);
      if (!playing) { return; }
      timer = window.setTimeout(function () {
        if (at < run.steps.length - 1) { at += 1; draw(); tick(); } else { setPlaying(false); }
      }, 1250);
    }
    function setPlaying(on) {
      playing = on;
      label(playBtn, playing, "Play", "Pause");
      tick();
    }

    exprButtons.forEach(function (b) {
      b.addEventListener("click", function () {
        press(exprButtons, b);
        run = build(b.dataset.expr);
        if (JE.motion()) { at = 0; draw(); setPlaying(true); } else { at = run.steps.length - 1; setPlaying(false); draw(); }
      });
    });
    [playBtn, stepBtn, resetBtn].forEach(function (b) { b.hidden = false; });
    playBtn.addEventListener("click", function () {
      if (!playing && at === run.steps.length - 1) { at = 0; draw(); }
      setPlaying(!playing);
    });
    stepBtn.addEventListener("click", function () {
      setPlaying(false);
      at = at === run.steps.length - 1 ? 0 : at + 1;
      draw();
    });
    resetBtn.addEventListener("click", function () { setPlaying(false); at = 0; draw(); });
    JE.onMotion(function (on) { if (!on) { setPlaying(false); } });
    draw();
    window.JE_exprCheck = function (text) { var r = build(text); return { postfix: r.postfix.join(" "), result: r.result }; };
  })();

  /* ------------------------------------------------ 02 and 03: one state at a time */
  [["agent", "case"], ["finance", "view"]].forEach(function (pair) {
    var fig = document.querySelector('[data-demo="' + pair[0] + '"]');
    if (!fig) { return; }
    var buttons = all(fig, "button[data-" + pair[1] + "]");
    buttons.forEach(function (b) {
      b.addEventListener("click", function () { fig.dataset[pair[1]] = b.dataset[pair[1]]; press(buttons, b); });
    });
  });

  /* ------------------------------------------------ 06 packet paths */
  (function () {
    var fig = document.querySelector('[data-demo="net"]');
    if (!fig) { return; }
    var buttons = all(fig, "button[data-path]");
    buttons.forEach(function (b) {
      b.addEventListener("click", function () { fig.dataset.path = b.dataset.path; press(buttons, b); });
    });
  })();
})();
