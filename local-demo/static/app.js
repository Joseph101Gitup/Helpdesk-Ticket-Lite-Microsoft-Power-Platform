document.addEventListener("DOMContentLoaded", () => {
  const toggleBtn = document.getElementById("sidebarToggle");
  const sidebar = document.getElementById("appSidebar");
  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener("click", () => {
      sidebar.classList.toggle("open");
    });
  }

  const prioritySelect = document.getElementById("prioritySelect");
  const slaPreview = document.getElementById("slaPreview");
  if (prioritySelect && slaPreview) {
    const targets = {
      Critical: "2 hours",
      High: "4 hours",
      Medium: "24 hours",
      Low: "48 hours",
    };
    const updatePreview = () => {
      const target = targets[prioritySelect.value] || "24 hours";
      slaPreview.textContent = `Target resolution SLA: ${target}`;
    };
    prioritySelect.addEventListener("change", updatePreview);
    updatePreview();
  }
});
