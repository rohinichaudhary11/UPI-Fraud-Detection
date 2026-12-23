(() => {
  const content = document.getElementById("main-content");
  const sidebar = document.getElementById("sidebar");
  if (!content) return;

  const overviewSections = [
    document.getElementById("overview"),
    content.querySelector(":scope > .cards"),
    content.querySelector(":scope > .dashboard"),
    content.querySelector(":scope > .split"),
  ].filter(Boolean);
  overviewSections.forEach((section) => section.dataset.dashboardView = "overview");

  const viewSections = {
    overview: overviewSections,
    analysis: [document.getElementById("analysis")].filter(Boolean),
    history: [document.getElementById("history")].filter(Boolean),
    batch: [document.getElementById("batch-analysis")].filter(Boolean),
  };
  Object.entries(viewSections).forEach(([view, sections]) => {
    sections.forEach((section) => {
      section.dataset.dashboardView = view;
      section.classList.add(`dashboard-view-${view}`);
    });
  });

  const copy = {
    overview: ["Overview", "Your UPI transaction security, at a glance."],
    analysis: ["Transaction analysis", "Run a clear, explainable fraud-risk check."],
    history: ["Transaction history", "Review the analyses saved in this browser session."],
    batch: ["Batch CSV analysis", "Analyze up to 100 synthetic transactions at once."],
  };
  const title = document.querySelector(".topbar h1");
  const subtitle = document.querySelector(".topbar p");
  const navLinks = [...document.querySelectorAll(".nav a")];

  function viewFromHref(href) {
    const id = (href || "").replace(/^#/, "");
    if (id === "batch-analysis") return "batch";
    if (id === "analysis" || id === "how-it-works" || id === "about") return "analysis";
    if (id === "history") return "history";
    return "overview";
  }

  function setVisible(view, focusId) {
    Object.entries(viewSections).forEach(([name, sections]) => {
      sections.forEach((section) => section.classList.toggle("is-visible", name === view));
    });
    navLinks.forEach((link) => link.classList.toggle("active", viewFromHref(link.getAttribute("href")) === view));
    if (title && copy[view]) title.textContent = copy[view][0];
    if (subtitle && copy[view]) subtitle.textContent = copy[view][1];
    sidebar?.classList.remove("open");
    window.scrollTo({ top: 0, behavior: "smooth" });
    if (focusId) {
      window.setTimeout(() => document.getElementById(focusId)?.scrollIntoView({ behavior: "smooth", block: "start" }), 80);
    }
  }

  function handleNavigation(event) {
    const link = event.currentTarget;
    const id = (link.getAttribute("href") || "").replace(/^#/, "");
    if (!id) return;
    event.preventDefault();
    const view = viewFromHref(link.getAttribute("href"));
    setVisible(view, ["how-it-works", "about"].includes(id) ? id : null);
    window.history.replaceState(null, "", `#${id}`);
  }

  document.querySelectorAll(".nav a, .content a[href^='#']").forEach((link) => {
    link.addEventListener("click", handleNavigation);
  });

  const hash = window.location.hash.replace(/^#/, "");
  setVisible(viewFromHref(hash), ["how-it-works", "about"].includes(hash) ? hash : null);
})();
