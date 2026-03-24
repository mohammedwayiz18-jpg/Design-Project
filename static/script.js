document.addEventListener("DOMContentLoaded", function () {

  const cards = document.querySelectorAll(".card");

  cards.forEach(card => {
    card.style.transition = "transform 0.3s ease, box-shadow 0.3s ease";
    card.style.transformStyle = "preserve-3d";

    card.addEventListener("mousemove", e => {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;

      const rotateX = -(y / rect.height - 0.5) * 12;
      const rotateY = (x / rect.width - 0.5) * 12;

      card.style.transform =
        `perspective(900px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale(1.03)`;
      card.style.boxShadow = "0 25px 60px rgba(79,70,229,0.35)";
    });

    card.addEventListener("mouseleave", () => {
      card.style.transform =
        "perspective(900px) rotateX(0deg) rotateY(0deg) scale(1)";
      card.style.boxShadow = "none";
    });
  });

});
