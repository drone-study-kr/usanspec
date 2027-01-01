/* 우산스펙 공용 스크립트: 이벤트 슬롯, 신청 링크, 확인 기한 표시 */
(() => {
  "use strict";
  const cfg = window.USANSPEC_CONFIG || {}, D = document;
  const queue = [], ga = /^G-[A-Z0-9]+$/.test(cfg.ga4 || "") ? cfg.ga4 : "";
  if (ga) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", ga, { send_page_view: false });
    const s = D.createElement("script");
    s.async = true; s.src = "https://www.googletagmanager.com/gtag/js?id=" + ga;
    D.head.append(s);
  }
  /* Microsoft Clarity: 화면 이용 흐름(히트맵·세션 재생). 이미 실렸으면 건너뛴다 */
  const cl = /^[a-z0-9]+$/i.test(cfg.clarity || "") ? cfg.clarity : "";
  if (cl && !window.clarity) {
    (function (c, l, a, r, i, t, y) {
      c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments); };
      t = l.createElement(r); t.async = 1; t.src = "https://www.clarity.ms/tag/" + i;
      y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y);
    })(window, document, "clarity", "script", cl);
  }
  const page = (D.body.dataset.page || "home");
  function track(name, params) {
    const p = Object.assign({ page }, params);
    queue.push({ name, params: p, at: Date.now() });
    if (queue.length > 100) queue.shift();
    if (ga) try { window.gtag("event", name, p); } catch (e) { /* 측정 실패는 화면에 영향을 주지 않는다 */ }
  }
  window.usanspecEvents = { mode: ga ? "live" : "standby", queue, track };

  track("landing_view", { lang: D.documentElement.lang || "ko" });

  D.addEventListener("click", e => {
    const a = e.target.closest && e.target.closest("[data-cta]");
    if (a) track("cta_click", { cta: a.dataset.cta });
  }, true);

  /* 신청 링크: 설정값으로 교체. 전용 폼이 연결되면 문의 채널 안내 문구는 숨긴다 */
  const ok = u => /^https:\/\//.test(u || "");
  D.querySelectorAll("[data-url]").forEach(a => { const u = cfg[a.dataset.url]; if (ok(u)) a.href = u; });
  if (![cfg.notifyUrl, cfg.classUrl].some(u => /\/contact\.html$/.test(u || ""))) D.querySelectorAll("[data-contact-note]").forEach(n => { n.hidden = true; });

  /* 확인 기한이 지난 배지 (한국 시간 기준) */
  const today = new Date(Date.now() + 324e5).toISOString().slice(0, 10);
  D.querySelectorAll("[data-check-due]").forEach(b => {
    if (b.dataset.checkDue < today) { b.classList.add("over"); const t = b.querySelector("[data-due-label]"); if (t) t.textContent = "재확인 기한 지남"; }
  });

  /* 문제 풀이 완료: 결과 화면이 새로 나타나거나 모든 문항이 채점된 순간 한 번 */
  const box = D.querySelector("#p-quiz, #tool");
  if (box && window.MutationObserver) {
    const done = () => {
      if (box.querySelector("#result, .res .big, .score strong")) return true;
      const n = box.querySelectorAll("#qnums button");
      return n.length > 0 && [...n].every(b => b.classList.contains("ok") || b.classList.contains("no"));
    };
    let was = done(), touched = false, due = 0;
    addEventListener("pointerdown", () => { touched = true; }, true);
    addEventListener("keydown", () => { touched = true; }, true);
    new MutationObserver(() => {
      if (due) return;
      due = setTimeout(() => { due = 0; const d = done(); if (d && !was && touched) track("quiz_complete", {}); was = d; }, 60);
    }).observe(box, { childList: true, subtree: true, attributes: true, attributeFilter: ["class"] });
  }

  /* 실습 화면에서 허브로 내려가기 */
  D.querySelectorAll("[data-to-hub]").forEach(b => b.addEventListener("click", () => {
    const h = D.getElementById("hub"); if (!h) return;
    h.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
    const t = h.querySelector("h2"); if (t) { t.tabIndex = -1; t.focus({ preventScroll: true }); }
  }));
})();
