(function () {
  "use strict";

  var root = document.documentElement;
  var body = document.body;
  var mqDesktop = window.matchMedia("(min-width: 1025px)");
  var sidebar = document.getElementById("sidebar");
  var overlay = document.getElementById("overlay");
  var menuBtn = document.getElementById("menuBtn");
  var sidebarClose = document.getElementById("sidebarClose");
  var themeBtn = document.getElementById("themeToggle");
  var toc = document.getElementById("toc");
  var tocSearch = document.getElementById("tocSearch");
  var tocExpand = document.getElementById("tocExpand");
  var progressBar = document.getElementById("progressBar");
  var crumbCurrent = document.getElementById("crumbCurrent");
  var backTop = document.getElementById("backTop");

  /* ---------------------------------------------------------------- Theme */
  function setTheme(theme, announce) {
    root.dataset.theme = theme;
    try { localStorage.setItem("es1036-theme", theme); } catch (e) {}
    if (themeBtn) {
      var isDark = theme === "dark";
      themeBtn.setAttribute("aria-pressed", String(isDark));
      themeBtn.setAttribute("aria-label", isDark ? "切换到日间模式" : "切换到黑夜模式");
      themeBtn.setAttribute("title", isDark ? "日间模式" : "黑夜模式");
      var label = themeBtn.querySelector(".label");
      if (label) label.textContent = isDark ? "日间" : "黑夜";
    }
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#0d1015" : "#f6f5f0");
  }

  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      setTheme(root.dataset.theme === "dark" ? "light" : "dark", true);
      try {
        var url = new URL(window.location.href);
        if (url.searchParams.has("theme")) {
          url.searchParams.delete("theme");
          window.history.replaceState(null, "", url.toString());
        }
      } catch (e) {}
    });
  }
  setTheme(root.dataset.theme === "dark" ? "dark" : "light", false);

  /* -------------------------------------------------------------- Sidebar */
  function isMobileNav() { return !mqDesktop.matches; }

  function setSidebarOpen(open) {
    if (isMobileNav()) {
      body.classList.toggle("nav-open", open);
      if (menuBtn) menuBtn.setAttribute("aria-expanded", String(open));
    } else {
      body.classList.toggle("sidebar-collapsed", !open);
      if (menuBtn) menuBtn.setAttribute("aria-expanded", String(open));
      try { localStorage.setItem("es1036-sidebar", open ? "open" : "closed"); } catch (e) {}
    }
  }

  try {
    if (mqDesktop.matches && localStorage.getItem("es1036-sidebar") === "closed") {
      body.classList.add("sidebar-collapsed");
    }
  } catch (e) {}

  if (menuBtn) {
    menuBtn.setAttribute(
      "aria-expanded",
      String(isMobileNav() ? false : !body.classList.contains("sidebar-collapsed"))
    );
    menuBtn.addEventListener("click", function () {
      if (isMobileNav()) {
        setSidebarOpen(!body.classList.contains("nav-open"));
      } else {
        setSidebarOpen(body.classList.contains("sidebar-collapsed"));
      }
    });
  }
  if (sidebarClose) sidebarClose.addEventListener("click", function () { setSidebarOpen(false); });
  if (overlay) overlay.addEventListener("click", function () { setSidebarOpen(false); });

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      if (body.classList.contains("nav-open")) setSidebarOpen(false);
    }
    var tag = (e.target && e.target.tagName || "").toLowerCase();
    var typing = tag === "input" || tag === "textarea" || tag === "select" || (e.target && e.target.isContentEditable);
    if (e.key === "/" && !typing && !e.metaKey && !e.ctrlKey && !e.altKey) {
      e.preventDefault();
      if (isMobileNav()) setSidebarOpen(true);
      else setSidebarOpen(true);
      if (tocSearch) { tocSearch.focus(); tocSearch.select(); }
    }
  });

  /* --------------------------------------------------------- TOC collapse */
  var groups = Array.prototype.slice.call(document.querySelectorAll(".toc-group"));

  function refreshExpandLabel() {
    if (!tocExpand) return;
    var allOpen = groups.length > 0 && groups.every(function (g) {
      return g.classList.contains("open");
    });
    tocExpand.textContent = allOpen ? "全部收起" : "全部展开";
  }

  groups.forEach(function (group) {
    var unitLink = group.querySelector(".toc-unit-link");
    if (unitLink) {
      unitLink.addEventListener("click", function () {
        group.classList.add("open");
        var t = group.querySelector(".toc-toggle");
        if (t) t.setAttribute("aria-expanded", "true");
        refreshExpandLabel();
      });
    }
    var toggle = group.querySelector(".toc-toggle");
    if (!toggle) return;
    toggle.addEventListener("click", function (e) {
      e.preventDefault();
      e.stopPropagation();
      var open = group.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
      refreshExpandLabel();
    });
  });

  if (tocExpand) {
    tocExpand.addEventListener("click", function () {
      var allOpen = groups.every(function (g) { return g.classList.contains("open"); });
      groups.forEach(function (g) {
        g.classList.toggle("open", !allOpen);
        var t = g.querySelector(".toc-toggle");
        if (t) t.setAttribute("aria-expanded", String(!allOpen));
      });
      refreshExpandLabel();
    });
  }
  refreshExpandLabel();

  /* ------------------------------------------------------------ TOC filter */
  var savedOpenState = null;

  function clearFilter() {
    if (!tocSearch) return;
    groups.forEach(function (g) { g.classList.remove("hidden"); });
    Array.prototype.forEach.call(toc.querySelectorAll(".toc-link"), function (a) {
      a.classList.remove("hidden");
    });
    if (savedOpenState) {
      groups.forEach(function (g, i) {
        g.classList.toggle("open", !!savedOpenState[i]);
        var t = g.querySelector(".toc-toggle");
        if (t) t.setAttribute("aria-expanded", String(!!savedOpenState[i]));
      });
      savedOpenState = null;
    }
    refreshExpandLabel();
  }

  if (tocSearch) {
    tocSearch.addEventListener("input", function () {
      var q = tocSearch.value.trim().toLowerCase();
      if (!q) { clearFilter(); return; }

      if (!savedOpenState) {
        savedOpenState = groups.map(function (g) { return g.classList.contains("open"); });
      }

      groups.forEach(function (group) {
        var unitLink = group.querySelector(".toc-unit-link");
        var unitText = unitLink ? unitLink.textContent.toLowerCase() : "";
        var unitMatch = unitText.indexOf(q) !== -1;
        var links = Array.prototype.slice.call(group.querySelectorAll(".toc-link"));
        var childMatch = false;

        links.forEach(function (a) {
          var match = unitMatch || a.textContent.toLowerCase().indexOf(q) !== -1;
          a.classList.toggle("hidden", !match);
          if (match) childMatch = true;
        });

        group.classList.toggle("hidden", !unitMatch && !childMatch);
        group.classList.add("open");
        var toggle = group.querySelector(".toc-toggle");
        if (toggle) toggle.setAttribute("aria-expanded", "true");
      });

      refreshExpandLabel();
    });
  }

  /* ------------------------------------------------------------ Scrollspy */
  var headings = Array.prototype.slice.call(document.querySelectorAll("main h2[id], main h3[id]"));
  var tocLinks = {};
  Array.prototype.forEach.call(document.querySelectorAll(".toc-link, .toc-unit-link"), function (a) {
    tocLinks[a.getAttribute("href").slice(1)] = a;
  });
  var qnItems = Array.prototype.slice.call(document.querySelectorAll(".qn-item"));
  var qnById = {};
  qnItems.forEach(function (a) { qnById[a.getAttribute("data-target")] = a; });

  var lastUnitId = headings.length ? headings[0].id : "";
  var ticking = false;

  function updateScrollState() {
    ticking = false;
    var y = window.scrollY || window.pageYOffset || 0;
    var vh = window.innerHeight || root.clientHeight;
    var docH = Math.max(document.body.scrollHeight, root.scrollHeight);
    var maxScroll = Math.max(1, docH - vh);
    var pct = Math.min(100, Math.max(0, (y / maxScroll) * 100));
    if (progressBar) progressBar.style.width = pct.toFixed(2) + "%";

    var current = headings.length ? headings[0] : null;
    var threshold = 118;
    for (var i = 0; i < headings.length; i++) {
      if (headings[i].getBoundingClientRect().top <= threshold) current = headings[i];
      else break;
    }
    if (y + vh >= docH - 6 && headings.length) current = headings[headings.length - 1];

    if (current) {
      // Walk back to the owning chapter for the right-hand rail.
      var idx = headings.indexOf(current);
      var unit = null;
      for (var j = idx; j >= 0; j--) {
        if (headings[j].tagName === "H2") { unit = headings[j]; break; }
      }
      if (unit) {
        lastUnitId = unit.id;
        var label = unit.getAttribute("data-toc") || unit.textContent.trim();
        if (crumbCurrent) crumbCurrent.textContent = y < 120 ? "开始" : label;
      }

      var activeLink = tocLinks[current.id];
      Array.prototype.forEach.call(document.querySelectorAll(".toc-link.active, .toc-unit-link.active"), function (a) {
        a.classList.remove("active");
      });
      if (activeLink) {
        activeLink.classList.add("active");
        var parentGroup = activeLink.closest(".toc-group");
        if (parentGroup) {
          var unitLink = parentGroup.querySelector(".toc-unit-link");
          if (unitLink) unitLink.classList.add("active");
          if (!parentGroup.classList.contains("open") && !savedOpenState) {
            parentGroup.classList.add("open");
            var t = parentGroup.querySelector(".toc-toggle");
            if (t) t.setAttribute("aria-expanded", "true");
          }
        }
      }

      qnItems.forEach(function (a) { a.classList.remove("active"); });
      var qn = qnById[lastUnitId];
      if (qn) qn.classList.add("active");
    }

    if (backTop) backTop.classList.toggle("show", y > 680);
  }

  function onScroll() {
    if (!ticking) {
      ticking = true;
      window.requestAnimationFrame(updateScrollState);
    }
  }

  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  if (mqDesktop.addEventListener) {
    mqDesktop.addEventListener("change", function () {
      body.classList.remove("nav-open");
      if (menuBtn) {
        menuBtn.setAttribute(
          "aria-expanded",
          String(isMobileNav() ? false : !body.classList.contains("sidebar-collapsed"))
        );
      }
      updateScrollState();
    });
  }
  updateScrollState();

  /* --------------------------------------------------------- Copy buttons */
  function fallbackCopy(text) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.top = "-1000px";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    ta.setSelectionRange(0, ta.value.length);
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () {
        if (!fallbackCopy(text)) throw new Error("copy failed");
      });
    }
    return new Promise(function (resolve, reject) {
      if (fallbackCopy(text)) resolve();
      else reject(new Error("copy failed"));
    });
  }

  document.addEventListener("click", function (e) {
    var btn = e.target.closest ? e.target.closest(".copy-btn") : null;
    if (!btn) return;
    var block = btn.closest(".code-block");
    var code = block ? block.querySelector("code") : null;
    if (!code) return;

    var label = btn.querySelector(".copy-label");
    var old = label ? label.textContent : "";
    copyText(code.textContent).then(function () {
      btn.classList.add("copied");
      if (label) label.textContent = "已复制";
      window.setTimeout(function () {
        btn.classList.remove("copied");
        if (label) label.textContent = old || "复制";
      }, 1600);
    }).catch(function () {
      if (label) label.textContent = "复制失败";
      window.setTimeout(function () { if (label) label.textContent = old || "复制"; }, 1600);
    });
  });

  /* ------------------------------------------------------ Syntax highlight */
  var JAVA_KEYWORDS = new Set([
    "abstract", "assert", "boolean", "break", "byte", "case", "catch", "char",
    "class", "const", "continue", "default", "do", "double", "else", "enum",
    "extends", "final", "finally", "float", "for", "goto", "if", "implements",
    "import", "instanceof", "int", "interface", "long", "native", "new",
    "package", "private", "protected", "public", "return", "short", "static",
    "strictfp", "super", "switch", "synchronized", "this", "throw", "throws",
    "transient", "try", "void", "volatile", "while", "true", "false", "null",
    "var", "record", "sealed", "permits", "non-sealed", "yield"
  ]);

  function escapeHTML(s) {
    return s.replace(/[&<>"']/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch];
    });
  }

  function highlightJava(code) {
    var src = code.textContent;
    var re = /(\/\/[^\n]*|\/\*[\s\S]*?\*\/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|@[A-Za-z_$][\w$]*|\b\d+(?:\.\d+)?[fFdDlL]?\b|\b[A-Za-z_$][\w$]*\b)/g;
    var out = "";
    var last = 0;
    var m;
    while ((m = re.exec(src)) !== null) {
      out += escapeHTML(src.slice(last, m.index));
      var tok = m[0];
      var cls = "";
      if (tok.slice(0, 2) === "//" || tok.slice(0, 2) === "/*") cls = "tok-com";
      else if (tok.charAt(0) === '"' || tok.charAt(0) === "'") cls = "tok-str";
      else if (tok.charAt(0) === "@") cls = "tok-ann";
      else if (/^\d/.test(tok)) cls = "tok-num";
      else if (JAVA_KEYWORDS.has(tok)) cls = "tok-kw";
      else if (/^[A-Z]/.test(tok)) cls = "tok-type";
      out += cls ? '<span class="' + cls + '">' + escapeHTML(tok) + "</span>" : escapeHTML(tok);
      last = re.lastIndex;
    }
    out += escapeHTML(src.slice(last));
    code.innerHTML = out;
  }

  Array.prototype.forEach.call(document.querySelectorAll('.code-block[data-lang="java"] code'), function (code) {
    // Preserve exact copy text even after spans are inserted (textContent remains identical).
    highlightJava(code);
  });

  /* ------------------------------------------------------------- Anchors */
  Array.prototype.forEach.call(document.querySelectorAll("main h2[id], main h3[id]"), function (h) {
    var a = document.createElement("a");
    a.className = "anchor";
    a.href = "#" + h.id;
    a.textContent = "#";
    a.setAttribute("aria-hidden", "true");
    a.setAttribute("tabindex", "-1");
    h.appendChild(a);
  });

  /* ------------------------------------------------------- Mobile nav links */
  Array.prototype.forEach.call(document.querySelectorAll("#toc a, .qn-item, .hero a, .backtop"), function (a) {
    a.addEventListener("click", function () {
      if (body.classList.contains("nav-open")) setSidebarOpen(false);
    });
  });

  /* ----------------------------------------------------------- Print open */
  window.addEventListener("beforeprint", function () {
    Array.prototype.forEach.call(document.querySelectorAll("details.qa:not([open])"), function (d) {
      d.dataset.closedForPrint = "1";
      d.open = true;
    });
  });
  window.addEventListener("afterprint", function () {
    Array.prototype.forEach.call(document.querySelectorAll('details.qa[data-closed-for-print="1"]'), function (d) {
      d.open = false;
      delete d.dataset.closedForPrint;
    });
  });

  /* -------------------------------------------------------------- Theme OS */
  if (window.matchMedia) {
    var prefersDark = window.matchMedia("(prefers-color-scheme: dark)");
    if (prefersDark.addEventListener) {
      prefersDark.addEventListener("change", function (e) {
        var stored = null;
        try { stored = localStorage.getItem("es1036-theme"); } catch (err) {}
        if (!stored) setTheme(e.matches ? "dark" : "light", false);
      });
    }
  }
})();
