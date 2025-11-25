document.addEventListener("DOMContentLoaded", function() {
    const hash = decodeURIComponent(location.hash.substring(1) || "");
    document.getElementById("preview").innerHTML =
        "<b>HASH REÇU :</b><br><pre style='background:#eee;padding:10px;border-radius:8px'>" +
        hash.replace(/</g, "&lt;") +
        "</pre>";

    // Test automatique pour voir si innerHTML marche
    setTimeout(() => {
        document.getElementById("preview").style.border = "3px solid red";
    }, 300);
});
