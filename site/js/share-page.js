// Share page (reusable component): a "Share this page" button. It opens the device's share sheet with the page's
// title and address (navigator.share), and where there is none (most desktop browsers) it copies the address instead
// and says so. Built for Settings › App (#167): an installed app has no address bar, so this is the way to pass a page
// on. The address is the page as it is now, query and hash included, so whatever it remembers there (the Playground's
// open games, a heading) goes with it.
// Ported from Deovandski/Deovandski (src/components/reusable/SharePage.astro, #452/#453): same behaviour and words.
//
// Usage: share_page_html(when='installed') in tools/build.py writes
//   <div class="share-page" data-share-page data-when="installed" hidden>
//     <span class="share-page__strings" hidden><span data-k="share">Share this page</span>…</span>
//     <button type="button" class="share-page__btn">…Share this page</button>
//     <p class="share-page__note" aria-live="polite"></p>
//   </div>
// and every page loads this script and site/css/share-page.css. Several on one page work.
// Options: data-when="always" (shown everywhere) or "installed" (only inside the installed app: display-mode
// standalone, or iOS's home-screen app; hidden until this script says so).
// Words (data-k): share, copied, failed (failed has a {url} slot). They live in the page, so the translations reach
// them. Closing the share sheet says nothing. Nothing is saved or sent: the share sheet and the clipboard are the
// browser's own, used only when the button is pressed.
// Accessible: a real button; the line under it is read out when it changes (aria-live); no animation.
// Theme: --share-accent (the outline and text), --share-muted (the line under it); see share-page.css.
(function () {
  var mq = window.matchMedia('(display-mode: standalone)');
  var standalone = function () { return mq.matches || navigator.standalone === true; };

  document.querySelectorAll('[data-share-page]').forEach(function (root) {
    if (root.dataset.ready) return;
    root.dataset.ready = '1';
    var btn = root.querySelector('.share-page__btn');
    var note = root.querySelector('.share-page__note');
    var msg = function (k) {
      var s = root.querySelector('.share-page__strings [data-k="' + k + '"]');
      return s ? s.textContent : '';
    };
    if (root.dataset.when === 'installed') {
      var show = function () { root.hidden = !standalone(); };
      show();
      if (mq.addEventListener) mq.addEventListener('change', show);
    }

    function copy(url) {
      var done = function () { note.textContent = msg('copied'); };
      var fail = function () { note.textContent = msg('failed').replace('{url}', url); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, fail);
      else fail();
    }
    btn.addEventListener('click', function () {
      note.textContent = '';
      var url = location.href;
      var data = { title: document.title, url: url };
      if (navigator.share && (!navigator.canShare || navigator.canShare(data))) {
        navigator.share(data).catch(function (e) {
          if (!e || e.name !== 'AbortError') copy(url); // closed the share sheet: nothing to say
        });
      } else copy(url);
    });
  });
})();
