/* Nahal Honey — single-page storefront */
(function () {
  "use strict";

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const money = (n) => "Rs. " + Number(n || 0).toLocaleString("en-US", { maximumFractionDigits: 0 });
  const STORE = JSON.parse($("#store-data").textContent);
  const PRODUCTS = STORE.products;
  const byId = new Map(PRODUCTS.map((p) => [p.id, p]));
  const selected = {}; // productId -> variant index

  const ICON = {
    star: '<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="2"><path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.123 2.123 0 0 0 1.595 1.16l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.123 2.123 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.122 2.122 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.122 2.122 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.122 2.122 0 0 0 1.597-1.16z"/></svg>',
    eye: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"/><circle cx="12" cy="12" r="3"/></svg>',
    check: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M20 6 9 17l-5-5"/></svg>',
    cart: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="8" cy="21" r="1"/><circle cx="19" cy="21" r="1"/><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/></svg>',
    left: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="m15 18-6-6 6-6"/></svg>',
    right: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="m9 18 6-6-6-6"/></svg>',
    minus: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M5 12h14"/></svg>',
    plus: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M5 12h14"/><path d="M12 5v14"/></svg>',
    trash: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M10 11v6"/><path d="M14 11v6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M3 6h18"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>',
    bag: '<svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 10a4 4 0 0 1-8 0"/><path d="M3.103 6.034h17.794"/><path d="M3.4 5.467a2 2 0 0 0-.4 1.2V20a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6.667a2 2 0 0 0-.4-1.2l-2-2.667A2 2 0 0 0 17 2H7a2 2 0 0 0-1.6.8z"/></svg>',
    shield: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/></svg>',
    heart: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 9.5a5.5 5.5 0 0 1 9.591-3.676.56.56 0 0 0 .818 0A5.49 5.49 0 0 1 22 9.5c0 2.29-1.5 4-3 5.5l-5.492 5.313a2 2 0 0 1-3 .019L5 15c-1.5-1.5-3-3.2-3-5.5"/></svg>',
    truck: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/></svg>',
  };

  /* ================= header / nav ================= */
  const navLinks = $$("#pillNav a, #mobileNav a");
  const setActive = (hash) => navLinks.forEach((a) => a.classList.toggle("active", a.getAttribute("href") === hash));
  navLinks.forEach((a) => a.addEventListener("click", () => {
    setActive(a.getAttribute("href"));
    $("#mobileNav").classList.remove("open");
    $("#menuBtn").classList.remove("open");
  }));
  $("#menuBtn").addEventListener("click", () => {
    $("#mobileNav").classList.toggle("open");
    $("#menuBtn").classList.toggle("open");
  });
  $("#year").textContent = new Date().getFullYear();

  // navbar hides while scrolling down; it comes back when the cursor moves to the top of the
  // screen (or onto the bar), when scrolling up (phones have no cursor), or near the top of the page
  const header = $(".header");
  const setBarH = () => header.style.setProperty("--bar-h", $(".header-bar", header).offsetHeight + "px");
  setBarH(); window.addEventListener("resize", setBarH);
  let lastY = window.scrollY, hoverTop = false, scrolledUp = false;
  const updateHeader = () => {
    const y = window.scrollY;
    const show = y < 120 || hoverTop || scrolledUp || $("#mobileNav").classList.contains("open");
    header.classList.toggle("nav-hidden", !show);
    header.classList.toggle("nav-peek", show && y >= 120);
  };
  window.addEventListener("scroll", () => {
    const y = window.scrollY;
    if (Math.abs(y - lastY) > 6) { scrolledUp = y < lastY; lastY = y; }
    updateHeader();
  }, { passive: true });
  document.addEventListener("mousemove", (e) => {
    const over = e.clientY < 70 || (!header.classList.contains("nav-hidden") && e.clientY < header.offsetHeight + 10); // 70px = the strip plus a little
    if (over !== hoverTop) { hoverTop = over; updateHeader(); }
  });
  document.addEventListener("mouseleave", () => { hoverTop = false; updateHeader(); });

  /* ================= hero slider ================= */
  const slides = $$(".hero-slide");
  const dots = $$(".hero-dots button");
  let heroIdx = 0, heroTimer;
  function showSlide(n) {
    heroIdx = (n + slides.length) % slides.length;
    slides.forEach((s, i) => s.classList.toggle("active", i === heroIdx));
    dots.forEach((d, i) => d.classList.toggle("active", i === heroIdx));
    const s = slides[heroIdx];
    $("#heroTitle").textContent = s.dataset.title;
    $("#heroDesc").textContent = s.dataset.desc;
    const t = $("#heroText");
    t.classList.remove("anim"); void t.offsetWidth; t.classList.add("anim");
  }
  function autoplay() { clearInterval(heroTimer); if (slides.length > 1) heroTimer = setInterval(() => showSlide(heroIdx + 1), 3000); }
  $$("[data-hero]").forEach((b) => b.addEventListener("click", () => { showSlide(heroIdx + (b.dataset.hero === "next" ? 1 : -1)); autoplay(); }));
  dots.forEach((d, i) => d.addEventListener("click", () => { showSlide(i); autoplay(); }));
  autoplay();

  /* ================= products ================= */
  let search = "", sort = "featured", activeCat = "All";
  const variantOf = (p) => p.variants[selected[p.id] || 0] || p.variants[0];
  const presentCats = STORE.categories.filter((c) => PRODUCTS.some((p) => p.category === c));

  function renderTabs() {
    $("#catTabs").innerHTML = ["All", ...presentCats].map((c) =>
      `<button data-cat="${esc(c)}" class="${c === activeCat ? "active" : ""}">${c === "All" ? "All Items" : esc(c)}</button>`).join("");
  }

  function badge(v) {
    if (v.oos) return `<span class="badge badge-oos">OUT OF STOCK</span>`;
    if (v.old) return `<span class="badge badge-sale">-${Math.round(((v.old - v.price) / v.old) * 100)}% OFF</span>`;
    return "";
  }

  function cardHTML(p) {
    const v = variantOf(p);
    const idx = selected[p.id] || 0;
    return `<div class="card" data-id="${p.id}">
      <div>
        <div class="card-media">
          <img src="${esc(p.image)}" alt="${esc(p.alt || p.name)}" width="310" height="388" loading="lazy" class="${v.oos ? "oos" : ""}" data-quick>
          ${badge(v)}
          <button class="quick" data-quick>${ICON.eye} Quick View</button>
        </div>
        <div class="card-body">
          <div class="card-meta">
            <span class="cat-chip">${esc(p.category || "Honey")}</span>
            <span class="sizes">${p.variants.length} size${p.variants.length > 1 ? "s" : ""}</span>
          </div>
          <h3 data-quick>${esc(p.name)}</h3>
          <h4 dir="rtl">${esc(p.urdu)}</h4>
          <p class="card-desc">${esc(p.description)}</p>
          <div class="weights">
            <span class="label">Select Weight:</span>
            <div class="weight-grid">${p.variants.map((w, i) =>
              `<button data-w="${i}" class="${i === idx ? "active" : ""}">${i === idx ? ICON.check : ""}${esc(w.weight)}</button>`).join("")}</div>
          </div>
        </div>
      </div>
      <div class="card-foot">
        <div><span class="price-label">Price</span>
          <div class="prices">${v.old ? `<span class="old" dir="ltr">${money(v.old)}</span>` : ""}<span class="price" dir="ltr">${money(v.price)}</span></div>
        </div>
        <button class="add-btn" data-add ${v.oos ? "disabled" : ""}>${ICON.cart} ${v.oos ? "Out of Stock" : "Add"}</button>
      </div>
    </div>`;
  }

  function rowHTML(title, list) {
    return `<div class="cat-row">
      <div class="bar mb-6"><h3>${esc(title)}</h3>
        <div class="row-arrows">
          <button class="round-btn" data-scroll="left" aria-label="Scroll left">${ICON.left}</button>
          <button class="round-btn" data-scroll="right" aria-label="Scroll right">${ICON.right}</button>
        </div>
      </div>
      <div class="carousel">${list.map(cardHTML).join("")}</div>
    </div>`;
  }

  function filtered() {
    const q = search.trim().toLowerCase();
    return PRODUCTS
      .filter((p) => !q || p.name.toLowerCase().includes(q) || (p.description || "").toLowerCase().includes(q) || (p.urdu || "").includes(search.trim()))
      .filter((p) => activeCat === "All" || p.category === activeCat)
      .sort((a, b) => {
        const pa = variantOf(a).price, pb = variantOf(b).price;
        if (sort === "low-to-high") return pa - pb;
        if (sort === "high-to-low") return pb - pa;
        const oa = a.order || 9999, ob = b.order || 9999;
        return oa === ob ? new Date(b.created) - new Date(a.created) : oa - ob;
      });
  }

  function renderProducts() {
    const list = filtered();
    const box = $("#productRows");
    if (!PRODUCTS.length) { box.innerHTML = `<div class="state">Products are coming soon.</div>`; return; }
    if (!list.length) { box.innerHTML = `<div class="state">No products found matching your search.</div>`; return; }
    if (activeCat === "All") {
      box.innerHTML = presentCats.map((c) => {
        const items = list.filter((p) => p.category === c);
        return items.length ? rowHTML(c, items) : "";
      }).join("");
    } else {
      box.innerHTML = rowHTML(activeCat, list);
    }
  }

  function refreshCard(id) {
    const old = $(`.card[data-id="${id}"]`);
    if (!old) return;
    const tmp = document.createElement("div");
    tmp.innerHTML = cardHTML(byId.get(id));
    old.replaceWith(tmp.firstElementChild);
  }

  $("#search").addEventListener("input", (e) => { search = e.target.value; renderProducts(); });
  $("#sort").addEventListener("change", (e) => { sort = e.target.value; renderProducts(); });
  $("#catTabs").addEventListener("click", (e) => {
    const b = e.target.closest("[data-cat]");
    if (!b) return;
    activeCat = b.dataset.cat;
    renderTabs(); renderProducts();
  });
  $("#productRows").addEventListener("click", (e) => {
    const scroll = e.target.closest("[data-scroll]");
    if (scroll) {
      const track = scroll.closest(".cat-row").querySelector(".carousel");
      track.scrollBy({ left: (scroll.dataset.scroll === "left" ? -1 : 1) * track.clientWidth * 0.75, behavior: "smooth" });
      return;
    }
    const card = e.target.closest(".card");
    if (!card) return;
    const p = byId.get(Number(card.dataset.id));
    const w = e.target.closest("[data-w]");
    if (w) { selected[p.id] = Number(w.dataset.w); refreshCard(p.id); return; }
    if (e.target.closest("[data-add]")) { addToCart(p, variantOf(p)); return; }
    if (e.target.closest("[data-quick]")) openQuickView(p);
  });

  /* ================= quick view ================= */
  const qv = $("#quickView");
  function openQuickView(p) {
    const v = variantOf(p);
    $("#qvBody").innerHTML = `
      <div class="qv-media"><img src="${esc(p.image)}" alt="${esc(p.alt || p.name)}" class="${v.oos ? "oos" : ""}">${badge(v)}<span class="qv-weight">${esc(v.weight)}</span></div>
      <div class="qv-info">
        <div>
          <span class="cat-chip">${esc(p.category || "Honey")}</span>
          <h2>${esc(p.name)}</h2>
          ${p.urdu ? `<h3 dir="rtl">${esc(p.urdu)}</h3>` : ""}
          <div class="qv-price">${v.old ? `<span class="old">${money(v.old)}</span>` : ""}<span class="now">${money(v.price)}</span></div>
        </div>
        <div class="qv-desc">${esc(p.description)}</div>
        ${(p.facts || []).length ? `<dl class="qv-facts">${p.facts.map(([k, val]) => `<dt>${esc(k)}</dt><dd>${esc(val)}</dd>`).join("")}</dl>` : ""}
        <div class="qv-perks">
          <div>${ICON.truck}<span>Cash on Delivery nationwide</span></div>
          <div>${ICON.shield}<span>Available sizes: ${p.variants.map((x) => esc(x.weight)).join(", ")}</span></div>
        </div>
        <button class="btn-dark block" id="qvAdd" ${v.oos ? "disabled" : ""}>${ICON.cart} ${v.oos ? "Out of Stock" : "Add to Cart"}</button>
      </div>`;
    $("#qvAdd").addEventListener("click", () => { addToCart(p, v); closeModal(qv); });
    qv.hidden = false;
    document.body.style.overflow = "hidden";
    const url = new URL(location); url.searchParams.set("product", p.id); history.replaceState(null, "", url);
  }
  function closeModal(m) {
    m.hidden = true;
    if ($("#cartDrawer").hidden) document.body.style.overflow = "";
    if (m === qv) { const url = new URL(location); url.searchParams.delete("product"); history.replaceState(null, "", url); }
    if (m === $("#checkout") && !$("#checkoutDone").hidden) resetCheckout();
  }
  $$(".modal").forEach((m) => {
    m.addEventListener("click", (e) => { if (e.target === m || e.target.closest("[data-close-modal]")) closeModal(m); });
  });

  /* ================= cart ================= */
  const KEY = "nahal_cart";
  let cart;
  try { cart = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { cart = []; }
  // drop lines whose product/variant no longer exists, refresh prices
  cart = cart.filter((l) => {
    const p = byId.get(l.product_id);
    const v = p && p.variants.find((x) => x.id === l.variant_id);
    if (!v || v.oos) return false;
    Object.assign(l, { price: v.price, name: p.name, urdu: p.urdu, image: p.image, weight: v.weight, category_id: p.category_id });
    return true;
  });

  const save = () => { localStorage.setItem(KEY, JSON.stringify(cart)); renderCart(); };
  const subtotal = () => cart.reduce((s, l) => s + l.price * l.qty, 0);
  function delivery() {
    const sub = subtotal();
    if (!cart.length || (STORE.free_over && sub >= STORE.free_over)) return 0;
    let charge = STORE.default_delivery;
    cart.forEach((l) => {
      const r = STORE.rates.find((x) => x.category_id === l.category_id && x.weight.trim().toLowerCase() === l.weight.trim().toLowerCase());
      if (r && r.charge > charge) charge = r.charge;
    });
    return charge;
  }

  function addToCart(p, v) {
    if (v.oos) return;
    const line = cart.find((l) => l.variant_id === v.id);
    if (line) line.qty = Math.min(50, line.qty + 1);
    else cart.push({ variant_id: v.id, product_id: p.id, name: p.name, urdu: p.urdu, image: p.image, weight: v.weight, price: v.price, category_id: p.category_id, qty: 1 });
    save();
    openCart();
  }

  const drawer = $("#cartDrawer");
  function openCart() { drawer.hidden = false; document.body.style.overflow = "hidden"; }
  function closeCart() { drawer.hidden = true; document.body.style.overflow = ""; }
  $$("[data-open-cart]").forEach((b) => b.addEventListener("click", openCart));
  $$("[data-close-cart]").forEach((b) => b.addEventListener("click", closeCart));
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    const open = $$(".modal").find((m) => !m.hidden);
    if (open) closeModal(open); else if (!drawer.hidden) closeCart();
  });

  function renderCart() {
    const count = cart.reduce((s, l) => s + l.qty, 0);
    const badgeEl = $(".cart-count");
    badgeEl.hidden = !count; badgeEl.textContent = count;
    const box = $("#cartItems");
    if (!cart.length) {
      box.innerHTML = `<div class="empty">${ICON.bag}<b>Your cart is empty</b><span>Explore our honey harvest and add something sweet!</span></div>`;
      $("#cartFoot").hidden = true;
      return;
    }
    box.innerHTML = cart.map((l) => `<div class="line" data-v="${l.variant_id}">
      <img src="${esc(l.image)}" alt="${esc(l.name)}">
      <div class="line-info">
        <h4>${esc(l.name)}</h4>
        ${l.urdu ? `<h5 dir="rtl">${esc(l.urdu)}</h5>` : ""}
        <small>${esc(l.weight)}</small>
        <span class="lp" dir="ltr">${money(l.price)}</span>
        <div class="qty"><button data-q="-1" aria-label="Decrease">${ICON.minus}</button><span>${l.qty}</span><button data-q="1" aria-label="Increase">${ICON.plus}</button></div>
      </div>
      <button class="trash" data-remove aria-label="Remove">${ICON.trash}</button>
    </div>`).join("");
    const d = delivery();
    $("#cartSubtotal").textContent = money(subtotal());
    $("#cartDelivery").textContent = d === 0 ? "Free" : money(d);
    $("#cartTotal").textContent = money(subtotal() + d);
    $("#cartFoot").hidden = false;
  }
  $("#cartItems").addEventListener("click", (e) => {
    const row = e.target.closest("[data-v]");
    if (!row) return;
    const vid = Number(row.dataset.v);
    const line = cart.find((l) => l.variant_id === vid);
    const q = e.target.closest("[data-q]");
    if (q) { line.qty += Number(q.dataset.q); if (line.qty <= 0) cart = cart.filter((l) => l !== line); save(); }
    else if (e.target.closest("[data-remove]")) { cart = cart.filter((l) => l !== line); save(); }
  });

  /* ================= checkout ================= */
  const co = $("#checkout");
  const form = $("#orderForm");
  function resetCheckout() { $("#checkoutForm").hidden = false; $("#checkoutDone").hidden = true; }
  $("#openCheckout").addEventListener("click", () => {
    resetCheckout();
    $("#coTotal").textContent = money(subtotal() + delivery());
    $("#coError").hidden = true;
    co.hidden = false;
  });
  function csrf() { const m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/); return m ? decodeURIComponent(m[1]) : ""; }
  function showErrors(errors) {
    $$(".field", form).forEach((f) => { f.classList.remove("invalid"); $(".err", f)?.remove(); });
    const general = [];
    Object.entries(errors || {}).forEach(([name, msgs]) => {
      const input = form.elements[name];
      if (input) {
        const f = input.closest(".field");
        f.classList.add("invalid");
        f.insertAdjacentHTML("beforeend", `<div class="err">${esc(msgs.join(" "))}</div>`);
      } else general.push(...msgs);
    });
    $("#coError").hidden = !general.length;
    $("#coError").textContent = general.join(" ");
  }
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = $("#placeOrder");
    btn.disabled = true; btn.textContent = "Placing Order...";
    try {
      const res = await fetch("/api/orders/", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf() },
        body: JSON.stringify({
          customer: Object.fromEntries(new FormData(form)),
          items: cart.map((l) => ({ variant_id: l.variant_id, qty: l.qty })),
        }),
      });
      const data = await res.json();
      if (data.ok) {
        $("#doneNumber").textContent = "#" + data.order_number;
        $("#checkoutForm").hidden = true; $("#checkoutDone").hidden = false;
        form.reset(); showErrors({});
        cart = []; save(); closeCart(); document.body.style.overflow = "hidden";
      } else showErrors(data.errors);
    } catch (err) {
      showErrors({ __all__: ["Failed to place order. Please try again."] });
    }
    btn.disabled = false; btn.textContent = "Confirm Order (Cash on Delivery)";
  });

  /* ================= reviews ================= */
  // auto slider: one review at a time; every 2 seconds the next one slides in from the right.
  // A copy of the first review sits at the end so the loop keeps moving left instead of rewinding.
  const rvSlider = $("#rvSlider");
  if (rvSlider) {
    const track = $(".rv-track", rvSlider);
    const count = $$(".rv-slide", rvSlider).length;
    const rvDots = $$("#rvDots button");
    let rvIdx = 0, rvTimer = null;
    if (count > 1) track.appendChild(track.firstElementChild.cloneNode(true)).setAttribute("aria-hidden", "true");
    const place = (i, animate) => {
      track.classList.toggle("no-anim", !animate);
      track.style.transform = `translateX(-${i * 100}%)`;
      if (!animate) void track.offsetWidth; // apply the jump before the next animated move
    };
    const goReview = (n) => {
      // still sitting on the copy (the jump back was missed, e.g. tab in the background): reset first
      if (rvIdx >= count) { place(0, false); rvIdx = 0; if (n > count) n -= count; }
      if (n < 0) { place(count, false); n = count - 1; } // backwards from the first: jump to the copy, then slide
      rvIdx = Math.min(n, count);
      place(rvIdx, true);
      rvDots.forEach((d, i) => d.classList.toggle("active", i === rvIdx % count));
    };
    track.addEventListener("transitionend", (e) => {
      if (e.target === track && rvIdx === count) { rvIdx = 0; place(0, false); }
    });
    const startReviews = () => { clearInterval(rvTimer); if (count > 1) rvTimer = setInterval(() => goReview(rvIdx + 1), 2000); };
    const stopReviews = () => clearInterval(rvTimer);
    rvDots.forEach((d, i) => d.addEventListener("click", () => { goReview(i); startReviews(); }));
    rvSlider.addEventListener("mouseenter", stopReviews);
    rvSlider.addEventListener("mouseleave", startReviews);
    let sx = null;
    rvSlider.addEventListener("touchstart", (e) => { sx = e.touches[0].clientX; stopReviews(); }, { passive: true });
    rvSlider.addEventListener("touchend", (e) => {
      if (sx !== null && count > 1) { const dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 40) goReview(rvIdx + (dx < 0 ? 1 : -1)); }
      sx = null; startReviews();
    });
    startReviews();
  }

  // "Write a Review" pop-up
  $$("[data-open-review]").forEach((b) => b.addEventListener("click", () => {
    $("#reviewForm").hidden = false;
    $("#reviewDone").hidden = true;
    $("#reviewModal").hidden = false;
    document.body.style.overflow = "hidden";
    setTimeout(() => $("#rvName").focus(), 50);
  }));

  const reviewForm = $("#reviewForm");
  if (reviewForm) {
    reviewForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const btn = $("#rvSubmit"), err = $("#rvError");
      $$(".field", reviewForm).forEach((f) => { f.classList.remove("invalid"); $(".err", f)?.remove(); });
      err.hidden = true;
      btn.disabled = true; btn.textContent = "Submitting...";
      try {
        const res = await fetch("/api/reviews/", {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-CSRFToken": csrf() },
          body: JSON.stringify(Object.fromEntries(new FormData(reviewForm))),
        });
        const data = await res.json();
        if (data.ok) {
          reviewForm.hidden = true;
          reviewForm.reset();
          $("#reviewDone").hidden = false;
        } else {
          const general = [];
          Object.entries(data.errors || {}).forEach(([name, msgs]) => {
            const input = reviewForm.elements[name];
            const f = input && (input.closest ? input.closest(".field") : null);
            if (f) { f.classList.add("invalid"); f.insertAdjacentHTML("beforeend", `<div class="err">${esc(msgs.join(" "))}</div>`); }
            else general.push(...msgs);
          });
          if (general.length) { err.textContent = general.join(" "); err.hidden = false; }
        }
      } catch (ex) {
        err.textContent = "Could not send your review. Please try again."; err.hidden = false;
      }
      btn.disabled = false; btn.textContent = "Submit Review";
    });
  }

  /* ================= about book ================= */
  const pages = $$(".book-page .page");
  let pageIdx = 0;
  function showPage() {
    $("#pageTitle").textContent = pages[pageIdx].dataset.title;
    $("#pageText").textContent = pages[pageIdx].textContent;
    $("#pageNum").textContent = `— ${pageIdx + 1} of ${pages.length} —`;
    const sheet = $("#bookPage"); sheet.classList.remove("turn"); void sheet.offsetWidth; sheet.classList.add("turn");
    $("#pagePrev").disabled = pageIdx === 0;
    $("#pageNext").disabled = pageIdx === pages.length - 1;
  }
  const openBook = () => { $("#bookClosed").hidden = true; $("#bookOpen").hidden = false; showPage(); };
  $("#bookClosed").addEventListener("click", openBook);
  $("#bookClosed").addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") openBook(); });
  $("#bookClose").addEventListener("click", () => { $("#bookOpen").hidden = true; $("#bookClosed").hidden = false; pageIdx = 0; });
  $("#pagePrev").addEventListener("click", () => { if (pageIdx > 0) { pageIdx--; showPage(); } });
  $("#pageNext").addEventListener("click", () => { if (pageIdx < pages.length - 1) { pageIdx++; showPage(); } });

  /* ================= WhatsApp greeting bubble ================= */
  const waChat = $("#waChat");
  if (waChat && !sessionStorage.getItem("nahal_wa_closed")) {
    setTimeout(() => {
      waChat.classList.add("show");                               // pop in with "typing..." dots
      setTimeout(() => waChat.classList.add("typed"), 1500);      // then reveal the message
    }, 2000);
  }
  $("#waChatClose")?.addEventListener("click", () => {
    waChat.classList.remove("show");
    sessionStorage.setItem("nahal_wa_closed", "1");               // don't show again this visit
  });

  /* ================= init ================= */
  renderTabs();
  renderProducts();
  renderCart();
  const deep = Number(new URLSearchParams(location.search).get("product"));
  if (deep && byId.has(deep)) openQuickView(byId.get(deep));
})();
