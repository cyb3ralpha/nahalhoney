/* =========================================================
   Nahal — interactions
   ========================================================= */
(function () {
  "use strict";

  /* ---------- Mobile / Dropdown menu ---------- */
  const navToggle = document.getElementById("navToggle");
  const mainNav   = document.getElementById("mainNav");

  if (navToggle && mainNav) {
    navToggle.addEventListener("click", () => {
      const open = mainNav.classList.toggle("open");
      navToggle.classList.toggle("open", open);
      navToggle.setAttribute("aria-expanded", String(open));
      navToggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    });

    // Close menu when a link is clicked
    mainNav.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        mainNav.classList.remove("open");
        navToggle.classList.remove("open");
        navToggle.setAttribute("aria-expanded", "false");
        navToggle.setAttribute("aria-label", "Open menu");
      });
    });
  }

  /* ---------- Smooth scroll with sticky header offset ---------- */
  const header = document.getElementById("siteHeader");
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener("click", function (e) {
      const id = this.getAttribute("href");
      if (!id || id === "#") return;
      const target = document.querySelector(id);
      if (!target) return;
      e.preventDefault();
      const offset = header ? header.offsetHeight + 10 : 0;
      const top = target.getBoundingClientRect().top + window.pageYOffset - offset;
      window.scrollTo({ top, behavior: "smooth" });
    });
  });

  /* ---------- Reveal on scroll ---------- */
  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && reveals.length) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("in-view");
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
    );
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("in-view"));
  }

  /* ---------- Back to top ---------- */
  const backTop = document.getElementById("backTop");
  if (backTop) {
    backTop.addEventListener("click", () => {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  /* ---------- Contact form (demo) ---------- */
  const form = document.getElementById("contactForm");
  const feedback = document.getElementById("formFeedback");

  const setError = (field, message) => {
    const err = document.querySelector(`.error[data-for="${field}"]`);
    if (err) err.textContent = message || "";
  };

  const validEmail = (v) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);

  if (form) {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      feedback.textContent = "";
      feedback.className = "form-feedback";

      const name    = form.name.value.trim();
      const email   = form.email.value.trim();
      const subject = form.subject.value.trim();
      const message = form.message.value.trim();

      ["name", "email", "subject", "message"].forEach((f) => setError(f, ""));

      let ok = true;
      if (name.length < 2)          { setError("name", "Please enter your name."); ok = false; }
      if (!validEmail(email))       { setError("email", "Please enter a valid email."); ok = false; }
      if (subject.length < 3)       { setError("subject", "Please add a subject."); ok = false; }
      if (message.length < 10)      { setError("message", "Please write a short message (min 10 characters)."); ok = false; }

      if (!ok) {
        feedback.textContent = "Please check the highlighted fields.";
        feedback.classList.add("error");
        return;
      }

      // Demo only — no backend delivery.
      feedback.textContent =
        "Thank you, " + name + "! This is a demonstration form — your message was not actually sent.";
      feedback.classList.add("success");
      form.reset();
    });
  }
    /* ---------- Hero Image Slider ---------- */
  const slides = document.querySelectorAll('.hero-slide');
  if (slides.length > 0) {
    let currentSlide = 0;
    
    setInterval(() => {
      // Remove active class from current slide
      slides[currentSlide].classList.remove('active');
      
      // Move to next slide
      currentSlide = (currentSlide + 1) % slides.length;
      
      // Add active class to new slide
      slides[currentSlide].classList.add('active');
    }, 3000); // 3000ms = 3 seconds (change image every 3s)
  }
    /* ---------- Product Tabs Logic ---------- */
  const tabBtns = document.querySelectorAll(".tab-btn");
  const tabContents = document.querySelectorAll(".product-grid-wrapper");

  if (tabBtns.length > 0) {
    tabBtns.forEach(btn => {
      btn.addEventListener("click", () => {
        // Remove active class from all buttons and contents
        tabBtns.forEach(b => b.classList.remove("active"));
        tabContents.forEach(c => c.classList.remove("active"));

        // Add active class to clicked button
        btn.classList.add("active");
        
        // Show target content
        const targetId = btn.getAttribute("data-target");
        document.getElementById(targetId).classList.add("active");
      });
    });
  }
    /* ---------- Product Page Price Update Logic ---------- */
  const weightBtns = document.querySelectorAll(".weight-btn");
  const dynamicPrice = document.getElementById("dynamic-price");
  const dynamicOldPrice = document.getElementById("dynamic-old-price");
  const dynamicDiscount = document.getElementById("dynamic-discount");

  if (weightBtns.length > 0 && dynamicPrice) {
    weightBtns.forEach(btn => {
      btn.addEventListener("click", function() {
        weightBtns.forEach(b => b.classList.remove("active"));
        this.classList.add("active");

        const newPrice = parseInt(this.getAttribute("data-price"));
        const newOldPrice = parseInt(this.getAttribute("data-old"));

        const formatNumber = (num) => num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
        
        // Calculate percentage
        const discountPercent = Math.round(((newOldPrice - newPrice) / newOldPrice) * 100);

        dynamicPrice.textContent = "Rs. " + formatNumber(newPrice);
        dynamicOldPrice.textContent = "Rs. " + formatNumber(newOldPrice);
        
        if(dynamicDiscount) {
          dynamicDiscount.textContent = "-" + discountPercent + "%";
        }
      });
    });
  }
  
})();