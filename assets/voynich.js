/* ============================================================
   EPISTEMEND — the sign setter
   F-Keys Creative LLC | www.f-keys.com
   ------------------------------------------------------------
   1. keys()    — what was typed, less any key no sign uses
   2. draw()    — the signs, on a vellum leaf, on a canvas
   3. signs     — press a sign in the table to add it
   4. buttons   — copy, share, save, link
   No letter is ever swapped for a sign it does not type.
   Nothing typed here is sent to this site or stored.
   ============================================================ */
(function () {
  "use strict";
  var box = document.getElementById("vtext");
  if (!box) return;
  var MAX = 140, W = 1200, H = 675, FACE = "Gonzaleph", SAMPLE = "tal ar am c'car otar al89";
  // Every character the font has a glyph or a joining rule for.
  var KEY = /[$&'()\-\/2345789=>?@CEHKLOPRSTYZ^_`acefghijklmnopqrstuvxy| \n\u2018\u2019]/;
  var cv = document.getElementById("vpic"), g = cv.getContext("2d"), say = document.getElementById("vsay"),
    dark = document.getElementById("vdark");

  function tell(s) { say.textContent = s; }
  function keys() {
    var out = "", none = [], i, c;
    for (i = 0; i < box.value.length; i++) {
      c = box.value.charAt(i);
      if (KEY.test(c)) out += c; else if (none.indexOf(c) < 0) none.push(c);
    }
    return { text: out, none: none };
  }
  function pack(s) {
    return btoa(unescape(encodeURIComponent(s))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  }
  function unpack(s) {
    try { return decodeURIComponent(escape(atob(s.replace(/-/g, "+").replace(/_/g, "/")))).slice(0, MAX); }
    catch (e) { return ""; }
  }

  function wrap(text, size, width) {
    g.font = size + "px " + FACE;
    var lines = [], paras = text.split("\n"), p, i, words, line, t;
    for (p = 0; p < paras.length; p++) {
      words = paras[p].split(/ +/); line = "";
      for (i = 0; i < words.length; i++) {
        if (!words[i]) continue;
        if (g.measureText(words[i]).width > width) return null;
        t = line ? line + " " + words[i] : words[i];
        if (line && g.measureText(t).width > width) { lines.push(line); line = words[i]; } else line = t;
      }
      lines.push(line);
    }
    return lines;
  }
  function ground(night) {
    var i, s = 7, r, grad = g.createLinearGradient(0, 0, W, 0);
    if (night) { g.fillStyle = "#17110b"; g.fillRect(0, 0, W, H); }
    else {
      grad.addColorStop(0, "#dccaa6"); grad.addColorStop(0.14, "#e9dcc0");
      grad.addColorStop(0.88, "#e9dcc0"); grad.addColorStop(1, "#d8c59f");
      g.fillStyle = grad; g.fillRect(0, 0, W, H);
      for (i = 0; i < 900; i++) {
        s = (s * 16807) % 2147483647; r = s / 2147483647;
        g.fillStyle = "rgba(120,80,36," + (0.02 + r * 0.06).toFixed(3) + ")";
        g.fillRect((s % 1201), ((s >> 9) % 676), 1 + (s % 4), 1 + (s % 3));
      }
    }
    g.strokeStyle = night ? "rgba(200,152,58,.35)" : "rgba(125,84,44,.4)"; g.lineWidth = 1.5;
    [52, 60, W - 60, W - 52].forEach(function (x) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); });
    g.fillStyle = night ? "rgba(200,152,58,.5)" : "rgba(52,30,12,.65)";
    for (i = 30; i < H - 20; i += 34) { g.beginPath(); g.arc(W - 24, i, 2.4, 0, 7); g.fill(); }
  }
  function draw() {
    var k = keys(), text = k.text.trim() || SAMPLE, night = dark.checked, size, lines = null, i, y;
    ground(night);
    for (size = 230; size >= 24; size -= 4) {
      lines = wrap(text, size, W - 200);
      if (lines && lines.length * size * 1.42 <= H - 150) break;
    }
    if (size < 24) size = 24;
    if (!lines) lines = [text];
    g.font = size + "px " + FACE; g.textAlign = "center"; g.textBaseline = "alphabetic";
    g.fillStyle = night ? "#e9dcc0" : "#2a1a0e";
    y = (H - 50) / 2 - (lines.length - 1) * size * 0.71 + size * 0.36;
    for (i = 0; i < lines.length; i++) g.fillText(lines[i], W / 2, y + i * size * 1.42);
    g.font = "22px \"Palatino Linotype\",Palatino,Georgia,serif";
    g.fillStyle = night ? "#c8983a" : "#6b4a2a";
    g.textAlign = "left"; g.fillText("The Gonzalez Voynich Alphabet", 84, H - 30);
    g.textAlign = "right"; g.fillText("epistemend.org/voynich", W - 84, H - 30);
    cv.setAttribute("aria-label", "Voynich signs, typed as: " + text);
    return k;
  }
  function typed() {
    var k = draw();
    tell(k.none.length ? "No sign is typed with " + k.none.join(" ") + ", so it is left out." : "");
  }
  box.addEventListener("input", typed);
  dark.addEventListener("change", typed);

  // A pressed sign goes in at the cursor. The slash keeps it from joining its neighbour.
  Array.prototype.forEach.call(document.querySelectorAll(".signs button"), function (b) {
    b.addEventListener("click", function () {
      var k = b.getAttribute("data-k"), at = box.selectionStart, end = box.selectionEnd,
        before = box.value.slice(0, at), after = box.value.slice(end);
      if (/[^\s\/]$/.test(before)) k = "/" + k;
      if (/^[^\s\/]/.test(after)) k += "/";
      if (before.length + k.length + after.length > MAX) { tell("That is as many as fit."); return; }
      box.value = before + k + after; box.setSelectionRange(at + k.length, at + k.length);
      draw(); tell(b.getAttribute("data-n") + " added.");
    });
  });

  function png(cb) { cv.toBlob(cb, "image/png"); }
  document.getElementById("vcopy").addEventListener("click", function () {
    if (!window.ClipboardItem || !navigator.clipboard || !navigator.clipboard.write) {
      tell("This browser can't copy pictures. Use Save picture instead."); return;
    }
    navigator.clipboard.write([new ClipboardItem({ "image/png": new Promise(function (ok) { png(ok); }) })]).then(
      function () { tell("Picture copied."); },
      function () { tell("The browser refused the copy. Use Save picture instead."); });
  });
  document.getElementById("vsave").addEventListener("click", function () {
    png(function (b) {
      var a = document.createElement("a"), u = URL.createObjectURL(b);
      a.href = u; a.download = "voynich.png"; document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(u); }, 4000); tell("Picture saved.");
    });
  });
  // Phones hand the picture straight to another app.
  var share = document.getElementById("vshare");
  function file(b) { return new File([b], "voynich.png", { type: "image/png" }); }
  if (navigator.canShare && window.File && navigator.canShare({ files: [file(new Blob(["x"]))] })) {
    share.hidden = false;
    share.addEventListener("click", function () {
      png(function (b) {
        navigator.share({ files: [file(b)] }).then(function () { tell(""); }, function (e) {
          if (e && e.name !== "AbortError") tell("Sharing didn't open. Use Save picture instead.");
        });
      });
    });
  }
  document.getElementById("vlink").addEventListener("click", function () {
    var t = keys().text.trim(), url = "https://epistemend.org/voynich/" + (t ? "#t=" + pack(t) : "");
    if (!navigator.clipboard || !navigator.clipboard.writeText) { tell(url); return; }
    navigator.clipboard.writeText(url).then(function () { tell("Link copied."); }, function () { tell(url); });
  });

  function arrive() {
    var m = /^#t=([\w-]+)$/.exec(location.hash), t = m ? unpack(m[1]) : "";
    if (t) { box.value = t; typed(); }
  }
  window.addEventListener("hashchange", arrive);
  function start() { arrive(); draw(); }
  if (document.fonts && document.fonts.load) document.fonts.load("60px " + FACE, "aokt").then(start, start);
  else window.onload = start;
})();
