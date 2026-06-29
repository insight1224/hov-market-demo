document.addEventListener("DOMContentLoaded", () => {
  const menuButton = document.getElementById("mobileMenuButton");
  const mobileNavigation = document.getElementById("mobileNavigation");

  if (menuButton && mobileNavigation) {
    menuButton.addEventListener("click", () => {
      const isOpen = mobileNavigation.classList.toggle("is-open");

      menuButton.classList.toggle("is-active", isOpen);
      menuButton.setAttribute("aria-expanded", String(isOpen));
    });
  }

  document.querySelectorAll(".flash-close").forEach((button) => {
    button.addEventListener("click", () => {
      button.closest(".flash-message")?.remove();
    });
  });

  const newsletterForm = document.querySelector(".newsletter-form");

  if (newsletterForm) {
    newsletterForm.addEventListener("submit", (event) => {
      event.preventDefault();

      const input = newsletterForm.querySelector("input");

      if (!input || !input.value.trim()) {
        return;
      }

      const button = newsletterForm.querySelector("button");
      button.textContent = "You're on the list!";
      button.disabled = true;
      input.disabled = true;
    });
  }
});
