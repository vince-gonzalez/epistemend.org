/* ============================================================
   EPISTEMEND — the Voynich picture maker
   F-Keys Creative LLC | www.f-keys.com
   ------------------------------------------------------------
   1. spell()   — ordinary words to Gonzaleph keys
   2. draw()    — the signs, on a vellum leaf, on a canvas
   3. buttons   — copy, save, description, post
   4. link      — #t= carries the words; a visitor reveals them
   Nothing typed here is sent to this site or stored.
   ============================================================ */
(function () {
  "use strict";
  var MAX = 140;
  // Keys the alphabet has no sign for borrow the nearest shape.
  var BORROW = { b: "8", d: "T", w: "uu", z: "Z", "0": "o", "1": "i", "6": "$" };
  var PLAIN = /[acefghijklmnopqrstuvxy2345789 \n]/;

  function spell(s) {
    var out = "", i, c;
    s = s.toLowerCase();
    if (s.normalize) s = s.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    for (i = 0; i < s.length; i++) {
      c = s.charAt(i);
      if (BORROW[c]) out += BORROW[c];
      else if (PLAIN.test(c)) out += c;
      else if (c === "-" || c === "/") out += " ";
    }
    return out;
  }
  function pack(s) {
    return btoa(unescape(encodeURIComponent(s))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  }
  function unpack(s) {
    try { return decodeURIComponent(escape(atob(s.replace(/-/g, "+").replace(/_/g, "/")))).slice(0, MAX); }
    catch (e) { return ""; }
  }

  // Front page: the name box carries its words to the maker.
  var gate = document.getElementById("vgate");
  if (gate) {
    var gi = document.getElementById("vname"), gp = document.getElementById("vshow"), first = gp.textContent;
    gi.addEventListener("input", function () { gp.textContent = spell(gi.value).trim() || first; });
    gate.addEventListener("submit", function (e) {
      e.preventDefault();
      location.href = "/voynich/" + (gi.value.trim() ? "#w=" + pack(gi.value.trim()) : "");
    });
  }

  var box = document.getElementById("vtext");
  if (!box) return;
  var cv = document.getElementById("vpic"), g = cv.getContext("2d"), say = document.getElementById("vsay"),
    exact = document.getElementById("vexact"), dark = document.getElementById("vdark"),
    gift = document.getElementById("vgift"), reveal = document.getElementById("vreveal");
  var W = 1200, H = 675, FACE = "Gonzaleph";

  function keys() { return exact.checked ? box.value : spell(box.value); }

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
    var text = keys().trim() || "tal ar am c'car otar al89", night = dark.checked, size, lines = null, i, y;
    ground(night);
    var width = W - 200, height = H - 150;
    for (size = 230; size >= 24; size -= 4) {
      lines = wrap(text, size, width);
      if (lines && lines.length * size * 1.42 <= height) break;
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
    cv.setAttribute("aria-label", describe());
  }
  function describe() {
    var t = box.value.trim();
    if (!gift.hidden) return "A message written in Voynich signs.";
    return t ? "Voynich signs that spell: " + t : "A line of Voynich signs.";
  }
  function png(cb) { cv.toBlob(cb, "image/png"); }
  function tell(s) { say.textContent = s; }

  box.addEventListener("input", function () { tell(""); draw(); });
  exact.addEventListener("change", draw);
  dark.addEventListener("change", draw);

  document.getElementById("vcopy").addEventListener("click", function () {
    if (!window.ClipboardItem || !navigator.clipboard || !navigator.clipboard.write) {
      tell("This browser can't copy pictures. Use Save picture instead."); return;
    }
    navigator.clipboard.write([new ClipboardItem({ "image/png": new Promise(function (ok) { png(ok); }) })]).then(
      function () { tell("Picture copied. Paste it into your post."); },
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
  document.getElementById("valt").addEventListener("click", function () {
    var d = describe();
    if (!navigator.clipboard || !navigator.clipboard.writeText) { tell(d); return; }
    navigator.clipboard.writeText(d).then(function () { tell("Copied: " + d); }, function () { tell(d); });
  });
  document.getElementById("vpost").addEventListener("click", function () {
    var t = box.value.trim(), url = "https://epistemend.org/voynich/" + (t && !exact.checked ? "#t=" + pack(t) : "");
    window.open("https://x.com/intent/post?text=" + encodeURIComponent("can you read this?") +
      "&url=" + encodeURIComponent(url), "_blank", "noopener");
    tell("Paste the picture into the post before you send it.");
  });
  Array.prototype.forEach.call(document.querySelectorAll("[data-say]"), function (b) {
    b.addEventListener("click", function () { exact.checked = false; box.value = b.getAttribute("data-say"); tell(""); draw(); });
  });

  function arrive() {
    var m = /^#([tw])=([\w-]+)$/.exec(location.hash), words = m ? unpack(m[2]) : "";
    if (!words) return;
    exact.checked = false; box.value = words;
    gift.hidden = m[1] !== "t"; document.body.classList.toggle("sealed", m[1] === "t"); draw();
  }
  reveal.addEventListener("click", function () {
    gift.hidden = true; document.body.classList.remove("sealed"); draw();
    tell("It says: " + box.value); box.focus();
  });
  window.addEventListener("hashchange", arrive);

  function start() { arrive(); draw(); }
  if (document.fonts && document.fonts.load) document.fonts.load("60px " + FACE, "aokt").then(start, start);
  else window.onload = start;
})();
