// Optional Pages analytics. Consent applies to this page load only.
(() => {
  const home = "https://s977043.github.io/PlanGate/";
  const id = document.currentScript.dataset.measurementId;
  const body = document.querySelector(".markdown-body");
  const occupied = () => "gtag" in window || "dataLayer" in window;
  if (location.origin + location.pathname !== home || !body ||
      !/^G-[A-Z0-9]{10}$/.test(id || "") || occupied() ||
      navigator.globalPrivacyControl || navigator.doNotTrack === "1" ||
      document.getElementById("pg-consent")) return;

  const events = new Map([
    [home + "pages/guides/first-plan.html", "pg_first_plan_click"],
    [home + "pages/guides/getting-started.html", "pg_setup_click"],
  ]);
  const panel = document.createElement("aside");
  panel.id = "pg-consent";
  panel.lang = "ja";
  panel.textContent = "導入案内の改善のため、今回のページ表示、導入リンクのクリック、滞在時間や端末情報などを Google Analytics に送信してもよいですか？ セッション終了まで Cookie を使用します。停止後も既に送信した情報と Cookie は削除されません。 ";
  function button(label, action) {
    const element = document.createElement("button");
    element.type = "button";
    element.textContent = label;
    element.addEventListener("click", action, { once: true });
    panel.append(element);
  }
  button("同意する", () => {
    if (occupied()) return panel.remove();
    window.dataLayer = [];
    function gtag() { window.dataLayer.push(arguments); }
    const send = name => gtag("event", name, { send_to: id });
    gtag("js", new Date());
    gtag("config", id, {
      send_page_view: false,
      page_location: home,
      page_referrer: "",
      cookie_path: "/PlanGate/",
      cookie_prefix: "plangate",
      cookie_expires: 0,
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
    });
    send("page_view");
    function track(event) {
      const link = event.target.closest("a");
      if (!link || link.closest(
        "header, nav, aside, footer, [role=navigation], [role=complementary], [role=banner], [role=contentinfo]"
      )) return;
      const name = events.get(link.href);
      if (name) send(name);
    }
    body.addEventListener("click", track);
    panel.replaceChildren();
    button("以降の計測を停止", () => {
      window["ga-disable-" + id] = true;
      body.removeEventListener("click", track);
      panel.remove();
    });
    const tag = document.createElement("script");
    tag.referrerPolicy = "no-referrer";
    tag.src = "https://www.googletagmanager.com/gtag/js?id=" + id;
    document.head.append(tag);
  });
  button("同意しない", () => panel.remove());
  body.prepend(panel);
})();
