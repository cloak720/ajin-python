// Modals
document.querySelectorAll("[data-open]").forEach(function (btn) {
    btn.addEventListener("click", function () {
        var modal = document.getElementById(btn.dataset.open);
        if (modal) modal.showModal();
    });
});

document.querySelectorAll("dialog").forEach(function (modal) {
    modal.querySelectorAll("[data-close]").forEach(function (btn) {
        btn.addEventListener("click", function () { modal.close(); });
    });
    // close when clicking the dark backdrop
    modal.addEventListener("click", function (event) {
        if (event.target === modal) modal.close();
    });
});

// Confirm before destructive actions
var confirmModal = document.getElementById("confirmModal");
var pendingForm = null;

document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
        if (form.dataset.confirmed) return;
        event.preventDefault();
        pendingForm = form;
        document.getElementById("confirmText").textContent = form.dataset.confirm;
        confirmModal.showModal();
    });
});

document.getElementById("confirmOk").addEventListener("click", function () {
    if (!pendingForm) return;
    pendingForm.dataset.confirmed = "1";
    confirmModal.close();
    pendingForm.submit();
});

// Toasts fade out on their own
document.querySelectorAll(".toast").forEach(function (toast, i) {
    var hide = function () {
        toast.classList.add("hide");
        setTimeout(function () { toast.remove(); }, 300);
    };
    toast.querySelector(".toast-close").addEventListener("click", hide);
    setTimeout(hide, 4500 + i * 500);
});

// Filters submit when a dropdown changes
document.querySelectorAll("[data-autosubmit]").forEach(function (select) {
    select.addEventListener("change", function () { select.form.submit(); });
});

// Mobile sidebar
var sidebar = document.getElementById("sidebar");
var overlay = document.getElementById("overlay");
document.getElementById("menuBtn").addEventListener("click", function () {
    sidebar.classList.add("open");
    overlay.classList.add("show");
});
overlay.addEventListener("click", function () {
    sidebar.classList.remove("open");
    overlay.classList.remove("show");
});
