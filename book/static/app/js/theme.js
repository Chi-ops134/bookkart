(function () {
  var root = document.documentElement;
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var buttons = document.querySelectorAll('[data-set]');

  function mark() {
    buttons.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.set === root.dataset.theme); });
  }
  mark();
  buttons.forEach(function (b) {
    b.addEventListener('click', function () {
      function apply() { root.dataset.theme = b.dataset.set; mark(); }
      try { localStorage.setItem('bookkart-theme', b.dataset.set); } catch (e) {}
      if (calm || !document.startViewTransition) return apply();
      root.classList.add('retheme');
      document.startViewTransition(apply).finished.finally(function () { root.classList.remove('retheme'); });
    });
  });

  // Matches under the search box while typing
  document.querySelectorAll('form[data-suggest]').forEach(function (form) {
    var input = form.querySelector('input'), box, timer, latest = 0;
    function close() { if (box) box.remove(); box = null; }
    function add(parent, tag, text) { var el = document.createElement(tag); el.textContent = text; parent.appendChild(el); return el; }
    input.addEventListener('input', function () {
      clearTimeout(timer);
      var q = input.value.trim(), mine = ++latest;
      if (q.length < 2) return close();
      timer = setTimeout(function () {
        fetch(form.dataset.suggest + '?q=' + encodeURIComponent(q)).then(function (r) { return r.json(); }).then(function (data) {
          if (mine !== latest) return;
          close();
          box = document.createElement('div');
          box.className = 'hints';
          data.books.forEach(function (b) {
            var a = document.createElement('a');
            a.href = b.url;
            add(a, 'span', b.title); add(a, 'strong', 'Rs. ' + b.price); add(a, 'small', b.by);
            box.appendChild(a);
          });
          if (!data.books.length) add(box, 'p', 'Nobody is selling that yet.');
          form.appendChild(box);
        }).catch(close);
      }, 180);
    });
    form.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { close(); input.focus(); }
      if (!box || (e.key !== 'ArrowDown' && e.key !== 'ArrowUp')) return;
      var all = [input].concat(Array.prototype.slice.call(box.querySelectorAll('a')));
      var next = all[all.indexOf(document.activeElement) + (e.key === 'ArrowDown' ? 1 : -1)];
      if (next) { e.preventDefault(); next.focus(); }
    });
    document.addEventListener('click', function (e) { if (!form.contains(e.target)) close(); });
  });

  // Close the account menu when clicking elsewhere
  var drop = document.querySelector('.drop');
  if (drop) {
    document.addEventListener('click', function (e) { if (!drop.contains(e.target)) drop.open = false; });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') drop.open = false; });
  }
  if (calm) return;

  // Product page: turn the book in your hand
  var big = document.querySelector('.big'), block = big && big.querySelector('.block');
  if (block) {
    big.addEventListener('pointermove', function (e) {
      var r = big.getBoundingClientRect();
      block.style.setProperty('--ry', ((e.clientX - r.left) / r.width - .5) * 60 + 'deg');
      block.style.setProperty('--rx', (.5 - (e.clientY - r.top) / r.height) * 24 + 'deg');
    });
    big.addEventListener('pointerleave', function () {
      block.style.removeProperty('--ry'); block.style.removeProperty('--rx');
    });
  }

  // Add to cart: the book flies into the cart, then the form is sent
  var form = document.querySelector('form.add'), cart = document.querySelector('.to-cart');
  var img = document.querySelector('.big .cover');
  if (form && cart && img && img.animate) form.addEventListener('submit', function (e) {
    if (form.dataset.sent) return e.preventDefault();
    e.preventDefault();
    form.dataset.sent = '1';
    var a = img.getBoundingClientRect(), b = cart.getBoundingClientRect(), fly = img.cloneNode(true);
    fly.classList.add('flying');
    fly.style.cssText = 'left:' + a.left + 'px;top:' + a.top + 'px;width:' + a.width + 'px;height:' + a.height + 'px';
    document.body.appendChild(fly);
    var x = b.left + b.width / 2 - a.left - a.width / 2, y = b.top + b.height / 2 - a.top - a.height / 2;
    fly.animate([
      { transform: 'none' },
      { transform: 'translate(' + x * .5 + 'px,' + (y * .5 - 90) + 'px) scale(.45) rotate(14deg)', offset: .55 },
      { transform: 'translate(' + x + 'px,' + y + 'px) scale(.06) rotate(30deg)' }
    ], { duration: 600, easing: 'ease-in', fill: 'forwards' });
    setTimeout(function () { cart.classList.add('bump'); }, 520);
    setTimeout(function () { form.submit(); }, 680);
  });
  // Coming back with the browser's Back button restores the page as it was left
  addEventListener('pageshow', function (e) {
    if (!e.persisted) return;
    if (form) delete form.dataset.sent;
    document.querySelectorAll('.flying').forEach(function (f) { f.remove(); });
  });
})();
