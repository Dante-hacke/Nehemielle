document.addEventListener("DOMContentLoaded", () => {
  // Remplace ce numéro par le vrai numéro WhatsApp de DM Boutique (ex: 243812345678)
  const WHATSAPP_NUMBER = "243970455658";

  // --- 1. FILTRAGE PAR CATÉGORIE ET STATUT ---
  const categoryButtons = document.querySelectorAll(".filter-btn");
  const statusButtons = document.querySelectorAll(".status-btn");
  const productCards = document.querySelectorAll(".product-card");

  let activeCategory = "all";
  let activeStatus = "all";

  function applyFilters() {
    productCards.forEach((card) => {
      const cardCat = card.dataset.category || "";
      const cardStatus = card.dataset.status || "";

      const matchCat = activeCategory === "all" || cardCat === activeCategory;
      const matchStatus = activeStatus === "all" || cardStatus === activeStatus;

      card.style.display = matchCat && matchStatus ? "" : "none";
    });
  }

  categoryButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      categoryButtons.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      activeCategory = btn.dataset.category;
      applyFilters();
    });
  });

  statusButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      statusButtons.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      activeStatus = btn.dataset.status;
      applyFilters();
    });
  });

  // --- 2. BOUTONS COMMANDE WHATSAPP ---
  const whatsappButtons = document.querySelectorAll(".btn-whatsapp");
  whatsappButtons.forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      const productName = btn.dataset.product || "Article";
      const productPrice = btn.dataset.price || "";
      const productStatus = btn.dataset.status || "";

      const message =
        `Bonjour DM Boutique ! Je souhaite commander : *${productName}*` +
        (productPrice ? ` (${productPrice})` : "") +
        (productStatus ? ` - Statut : ${productStatus}` : "") +
        `. Merci !`;

      const url = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(message)}`;
      window.open(url, "_blank", "noopener,noreferrer");
    });
  });

  // --- 3. ANIMATION D'APPARITION AU SCROLL ---
  const revealElements = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && revealElements.length > 0) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08 }
    );

    revealElements.forEach((el) => observer.observe(el));

    // Sécurité : affiche tout si l'utilisateur n'a pas encore scrollé
    setTimeout(() => {
      revealElements.forEach((el) => el.classList.add("is-visible"));
    }, 800);
  } else {
    revealElements.forEach((el) => el.classList.add("is-visible"));
  }
});