// The shot list while planning: the add/edit panel, and putting shots in filming order
// by dragging or with the Move buttons (so nothing depends on dragging).
(function () {
  var data = JSON.parse((document.getElementById('shot-data') || { textContent: '{}' }).textContent);
  var form = function () { return document.getElementById('shot-form'); };
  var field = function (name) { return form().elements['shot-' + name]; };

  function mode(editing) {
    form().querySelectorAll('[data-only-add]').forEach(function (el) { el.hidden = editing; });
    form().querySelectorAll('[data-only-edit]').forEach(function (el) { el.hidden = !editing; });
    form().elements.status.disabled = !editing;
  }
  function speaking() {
    var words = field('script').value.trim().split(/\s+/).filter(Boolean).length;
    form().querySelector('[data-speaking]').textContent = words ? words + ' words, about ' + Math.round(words * 0.4) + ' seconds' : '';
  }
  function show(focus) {
    speaking();
    setTimeout(function () { (focus ? field(focus) : field('description')).focus(); }, 60);
  }

  window.ShotList = {
    add: function (post) {
      var f = form();
      f.reset();
      f.action = f.getAttribute('data-add');
      mode(false);
      field('kind').value = 'b_roll';
      if (post) field('post').value = post;
      document.getElementById('shot-form-title').textContent = 'Add a shot';
      f.querySelector('[data-submit]').textContent = 'Add';
      show();
    },
    edit: function (id, focus) {
      var shot = data[id];
      var f = form();
      if (!shot) return;
      f.reset();
      f.action = shot.url;
      Object.keys(shot).forEach(function (name) {
        var el = field(name);
        if (!el) return;
        if (el.type === 'checkbox') el.checked = !!shot[name];
        else el.value = shot[name] === null ? '' : shot[name];
      });
      mode(true);
      f.elements.status.value = shot.status;
      document.getElementById('shot-remove').action = shot.url.replace(/edit\/$/, '');
      document.getElementById('shot-form-title').textContent = shot.code;
      f.querySelector('[data-submit]').textContent = 'Save';
      show(focus);
    },
  };

  document.addEventListener('input', function (event) {
    if (event.target.name === 'shot-script') speaking();
  });

  var root = document.querySelector('[data-order]');
  if (!root) return;
  var lists = Array.prototype.slice.call(root.querySelectorAll('[data-place]'));

  function save(message) {
    var order = [];
    lists.forEach(function (list) {
      list.querySelectorAll('[data-shot-id]').forEach(function (li) {
        order.push({ id: li.getAttribute('data-shot-id'), place: list.getAttribute('data-place') });
      });
    });
    fetch(root.getAttribute('data-order'), {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value },
      body: JSON.stringify({ order: order }),
    }).then(function (response) {
      if (!response.ok) throw new Error(response.status);
      document.querySelector('[data-order-status]').textContent = message || 'Order saved';
    }).catch(function () { window.location.reload(); });
  }

  root.addEventListener('click', function (event) {
    var button = event.target.closest('[data-move]');
    if (!button) return;
    var li = button.closest('[data-shot-id]');
    var list = li.parentElement;
    var up = button.getAttribute('data-move') === '-1';
    var next = up ? li.previousElementSibling : li.nextElementSibling;
    if (next) list.insertBefore(li, up ? next : next.nextElementSibling);
    else {
      var other = lists[lists.indexOf(list) + (up ? -1 : 1)];
      if (!other) return;
      if (up) other.appendChild(li); else other.insertBefore(li, other.firstElementChild);
    }
    button.focus();
    save('Moved ' + (up ? 'up' : 'down'));
  });

  if (typeof Sortable !== 'undefined' && window.matchMedia('(pointer: fine)').matches) {
    lists.forEach(function (list) {
      Sortable.create(list, { group: 'shots', animation: 150, filter: 'button', preventOnFilter: false, onEnd: function () { save(); } });
    });
  }
})();
