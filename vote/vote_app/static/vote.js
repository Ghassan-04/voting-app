(function () {
  var status = document.getElementById("status");
  var buttons = document.querySelectorAll("button.option");

  function show(message, isError) {
    status.textContent = message;
    status.className = isError ? "error" : "";
  }

  buttons.forEach(function (button) {
    button.addEventListener("click", function () {
      buttons.forEach(function (b) { b.disabled = true; });
      fetch("/vote", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ option: button.dataset.option }),
      })
        .then(function (res) {
          return res.json().then(function (body) { return { ok: res.ok, body: body }; });
        })
        .then(function (r) {
          show(r.ok ? "Thanks, your vote was received!" : (r.body.error || "Something went wrong."), !r.ok);
        })
        .catch(function () { show("Network error. Please try again.", true); })
        .then(function () {
          setTimeout(function () { buttons.forEach(function (b) { b.disabled = false; }); }, 500);
        });
    });
  });
})();
