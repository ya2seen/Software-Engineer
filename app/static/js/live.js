// Live queue updates (NFR-02).
// Any element with data-poll-url is checked every data-poll-seconds seconds.
// The server returns a short "version" string describing the queue state; when it
// changes, the page reloads so the student or staff member sees the new state.
document.querySelectorAll("[data-poll-url]").forEach(function (el) {
  var url = el.dataset.pollUrl;
  var version = el.dataset.version;
  var seconds = parseInt(el.dataset.pollSeconds || "5", 10);

  setInterval(function () {
    fetch(url, { headers: { "Accept": "application/json" }, credentials: "same-origin" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (data) {
        if (data && data.version !== version) { window.location.reload(); }
      })
      .catch(function () { /* network hiccup: try again next time */ });
  }, seconds * 1000);
});
