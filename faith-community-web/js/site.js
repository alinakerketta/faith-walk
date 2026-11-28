/*
 * Shared behavior for all FaithWalk pages.
 * Load after api.js on every page:
 *   <script src="js/api.js"></script>
 *   <script src="js/site.js"></script>
 */

document.addEventListener("DOMContentLoaded", () => {
  setupLoginLogout();
  setupStartJourney();
  setupSlideshow();
});

// When someone is signed in, the Login link in the navigation becomes Logout.
function setupLoginLogout() {
  if (!isLoggedIn()) return;

  document.querySelectorAll("a").forEach((link) => {
    if (link.textContent.trim() !== "Login") return;

    link.textContent = "Logout";
    link.setAttribute("href", "#");
    link.addEventListener("click", async (event) => {
      event.preventDefault();
      await logout();
      window.location.href = "FaithWalk.html";
    });
  });
}

// Start Journey goes to Teachings for signed-in users and to Login for everyone else.
function setupStartJourney() {
  document.querySelectorAll("a, button").forEach((el) => {
    if (el.textContent.trim() !== "Start Journey") return;

    el.addEventListener("click", (event) => {
      event.preventDefault();
      window.location.href = isLoggedIn() ? "Teachings.html" : "Login.html";
    });
  });
}

// Auto-advancing slideshow with arrows and dots. Missing photos show a dark panel.
function setupSlideshow() {
  const show = document.getElementById("slideshow");
  if (!show) return;

  const slides = [...show.querySelectorAll(".slide")];
  const dotBar = show.querySelector(".slide-dots");
  let current = 0;
  let timer = null;

  slides.forEach((_, i) => {
    const dot = document.createElement("button");
    dot.type = "button";
    dot.className = "dot";
    dot.setAttribute("aria-label", `Show slide ${i + 1}`);
    dot.addEventListener("click", () => showSlide(i));
    dotBar.appendChild(dot);
  });

  function showSlide(index) {
    slides[current].classList.remove("active");
    dotBar.children[current].classList.remove("active");

    current = (index + slides.length) % slides.length;

    slides[current].classList.add("active");
    dotBar.children[current].classList.add("active");
    restartTimer();
  }

  function restartTimer() {
    clearInterval(timer);
    timer = setInterval(() => showSlide(current + 1), 6000);
  }

  show.querySelector(".prev").addEventListener("click", () => showSlide(current - 1));
  show.querySelector(".next").addEventListener("click", () => showSlide(current + 1));

  showSlide(0);
}