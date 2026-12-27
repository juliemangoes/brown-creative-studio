/* On-set mode: the next shot large, the rest in filming order, with or without signal.
   Every change is applied on screen at once, kept in localStorage, and queued; the queue is sent
   to the server when online (and again after a reload). The server applies each change idempotently. */
(function () {
  var root = document.getElementById('onset');
  if (!root) return;
  var initial = JSON.parse(document.getElementById('onset-data').textContent);
  var key = 'onset:' + initial.shoot;
  var csrf = root.getAttribute('data-csrf');
  var $ = function (name) { return root.querySelector('[data-' + name + ']'); };

  function load() {
    try { return JSON.parse(localStorage.getItem(key)) || null; } catch (e) { return null; }
  }
  function save() {
    try { localStorage.setItem(key, JSON.stringify(state)); } catch (e) { /* storage full or blocked: changes stay in memory */ }
  }
  function uuid() {
    if (window.crypto && crypto.randomUUID) return crypto.randomUUID();
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function (c) { var r = Math.random() * 16 | 0; return (c === 'x' ? r : (r & 0x3 | 0x8)).toString(16); });
  }

  var saved = load() || {};
  var state = { shots: initial.shots, ops: [], packed: saved.packed || {} };
  if (saved.ops && saved.ops.length) {
    // Unsent changes from an earlier visit win over the page's copy; the plan itself comes from the page.
    state.ops = saved.ops;
    var byId = {};
    (saved.shots || []).forEach(function (s) { byId[s.id] = s; });
    state.shots = initial.shots.map(function (s) {
      var old = byId[s.id];
      return old ? Object.assign({}, s, { status: old.status, notes: old.notes, clip: old.clip || s.clip }) : s;
    });
    (saved.shots || []).forEach(function (s) { if (!initial.shots.some(function (i) { return i.id === s.id; })) state.shots.push(s); });
  }

  var KINDS = [['a_roll', 'A-roll'], ['b_roll', 'B-roll'], ['photo', 'Photo'], ['voice', 'Voice-over'], ['sound', 'Sound']];
  var filter = 'todo';
  var opened = null; // a shot opened by hand; otherwise the next one is

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function kindMark(kind) {
    var template = document.querySelector('template[data-kind="' + (kind || '') + '"]');
    return template.content.firstElementChild.cloneNode(true);
  }
  function open(shot) { return shot.status === 'planned' || shot.status === 'retake'; }
  function wanted(shot) {
    if (filter === 'done') return !open(shot);
    return open(shot) && (filter === 'todo' || shot.kind === filter);
  }
  function minutes(total) {
    var h = Math.floor(total / 60), m = total % 60;
    return [h ? h + ' h' : '', m || !h ? m + ' min' : ''].filter(Boolean).join(' ');
  }

  /* The shots to show, place by place in filming order; what is recorded later comes last. */
  function groups() {
    var out = [], index = {};
    state.shots.forEach(function (shot) {
      if (!wanted(shot)) return;
      var name = shot.later ? '\u0000later' : (shot.place || '').toLowerCase();
      if (!index[name]) out.push(index[name] = { title: shot.later ? 'Record later' : shot.place || (shot.unplanned ? 'Not planned' : 'Anywhere'), later: shot.later, shots: [] });
      index[name].shots.push(shot);
    });
    return out.sort(function (a, b) { return !!a.later - !!b.later; });
  }

  function details(shot) {
    return [shot.kind_name, shot.how, shot.who].filter(Boolean).join(', ');
  }

  function row(shot) {
    var li = el('li');
    var button = el('button', 'set-row');
    button.type = 'button';
    button.appendChild(kindMark(shot.kind));
    var words = el('span', 'min-w-0 flex-1');
    words.appendChild(el('span', 'shot-title', shot.description));
    words.appendChild(el('span', 'meta', [shot.code, details(shot)].filter(Boolean).join(', ')));
    button.appendChild(words);
    var tone = { captured: ['status-success', 'Captured'], retake: ['status-warning', 'Retake'], skipped: ['status-neutral', 'Skipped'] }[shot.status];
    if (tone) button.appendChild(el('span', 'status ' + tone[0], tone[1]));
    else if (shot.priority !== 'must') button.appendChild(el('span', 'status status-neutral', 'Nice to have'));
    button.addEventListener('click', function () { opened = shot.id; render(); focusOpen(); });
    li.appendChild(button);
    return li;
  }

  function input(shot, name, label, placeholder) {
    var wrap = el('div', 'field');
    var id = name + '-' + shot.id;
    var caption = el('label', 'label', label);
    caption.htmlFor = id;
    var box = el('input', 'input');
    box.id = id;
    box.autocomplete = 'off';
    if (name === 'clip') { box.maxLength = 120; box.autocapitalize = 'characters'; }
    box.placeholder = placeholder;
    box.value = shot[name === 'note' ? 'notes' : name] || '';
    // Saved without drawing the list again, so a tap on "Got it" right after typing still lands.
    box.addEventListener('change', function () { change(shot, { op: name, text: box.value }, true); });
    wrap.appendChild(caption);
    wrap.appendChild(box);
    return wrap;
  }

  function card(shot) {
    var li = el('li', 'set-now space-y-3');
    li.setAttribute('data-open', '');
    li.tabIndex = -1;
    var head = el('div', 'flex items-center gap-3');
    head.appendChild(kindMark(shot.kind));
    head.appendChild(el('p', 'meta flex-1', [shot.code || 'New', details(shot) || 'No type yet'].join(', ')));
    if (shot.priority !== 'must') head.appendChild(el('span', 'status status-neutral', 'Nice to have'));
    li.appendChild(head);
    li.appendChild(el('p', 'shot-title', shot.description));
    if (shot.script) {
      var script = el('p', 'shot-script', shot.script);
      li.appendChild(script);
      var read = el('button', 'btn btn-secondary', 'Open the teleprompter');
      read.type = 'button';
      read.addEventListener('click', function () { prompter.show(shot); });
      li.appendChild(read);
    }
    var about = el('div');
    if (shot.needs && shot.needs.length) about.appendChild(el('p', 'text-14', 'Needs: ' + shot.needs.join(', ')));
    if (shot.post) about.appendChild(el('p', 'meta', 'For ' + shot.post));
    if (about.childNodes.length) li.appendChild(about);
    var write = el('div', 'grid grid-cols-2 gap-2');
    write.appendChild(input(shot, 'clip', 'Clip number', 'C0012'));
    write.appendChild(input(shot, 'note', 'Note', 'Take 3 is best'));
    li.appendChild(write);
    var actions = el('div', 'set-actions');
    var choices = open(shot)
      ? [['captured', 'Got it', 'btn-highlight'], ['retake', 'Retake', 'btn-secondary'], ['skipped', 'Skip', 'btn-secondary']]
      : [['planned', 'Undo', 'btn-secondary'], ['retake', 'Retake', 'btn-secondary']];
    choices.forEach(function (c) {
      var b = el('button', 'btn ' + c[2], c[1]);
      b.type = 'button';
      if (c[0] === shot.status) b.disabled = true;
      b.setAttribute('aria-label', c[1] + ': ' + shot.description);
      b.addEventListener('click', function () { mark(shot, c[0]); });
      actions.appendChild(b);
    });
    li.appendChild(actions);
    return li;
  }

  function mark(shot, status) {
    opened = null;
    // A retake stays on the list but lets the day go on: the next shot opens.
    if (status === 'retake') shot.later_today = true; else delete shot.later_today;
    var place = shot.place;
    change(shot, { op: 'status', status: status });
    var left = state.shots.filter(function (s) { return open(s) && !s.later && s.place === place; }).length;
    var said = { captured: 'Captured', retake: 'Marked for a retake', skipped: 'Skipped', planned: 'Back on the list' }[status] + '.';
    if (!left && place && status !== 'planned') said += ' ' + place + ' is finished.';
    $('said').textContent = said;
    focusOpen();
  }

  function focusOpen() {
    var now = root.querySelector('[data-open]');
    if (!now) return;
    now.focus({ preventScroll: true });
    var top = now.getBoundingClientRect().top - root.querySelector('.set-bar').offsetHeight - 56;
    window.scrollBy({ top: top, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }

  function filters() {
    var box = $('filters');
    var count = function (test) { return state.shots.filter(test).length; };
    var options = [['todo', 'To do', count(open)]];
    KINDS.forEach(function (k) {
      if (state.shots.some(function (s) { return s.kind === k[0]; })) options.push([k[0], k[1], count(function (s) { return open(s) && s.kind === k[0]; })]);
    });
    options.push(['done', 'Done', count(function (s) { return !open(s); })]);
    box.innerHTML = '';
    options.forEach(function (o) {
      var b = el('button', 'segment', o[1] + ' ' + o[2]);
      b.type = 'button';
      b.setAttribute('aria-pressed', String(filter === o[0]));
      b.addEventListener('click', function () {
        filter = o[0];
        opened = null;
        render();
        var current = box.querySelector('[aria-pressed="true"]');
        if (current) current.focus();
      });
      box.appendChild(b);
    });
  }

  function progress() {
    var today = state.shots.filter(function (s) { return !s.later && s.status !== 'skipped'; });
    var done = today.filter(function (s) { return s.status === 'captured'; }).length;
    $('counter').textContent = done + ' of ' + today.length + ' captured';
    $('meter').style.width = (today.length ? done / today.length * 100 : 0) + '%';
    var left = today.filter(open).reduce(function (sum, s) { return sum + (s.minutes || 8); }, 0);
    var pace = $('pace');
    var over = 0;
    var text = left ? 'About ' + minutes(left) + ' left' : 'Everything for today is done';
    if (left && initial.wrap) {
      var until = Math.round((new Date(initial.wrap) - Date.now()) / 60000);
      text += ', wrap at ' + initial.wrap_time;
      // Only on the day itself, once the list no longer fits in the time that is left.
      if (until > -240 && until < 16 * 60) over = left - Math.max(0, until);
      if (over > 0) text += '. That is ' + minutes(over) + ' too much: film the must-haves first.';
    }
    pace.textContent = text;
    pace.className = 'text-13 ' + (over > 0 ? 'text-danger' : 'text-ink-muted');
  }

  function syncStatus() {
    var pending = state.ops.length;
    var status = $('status');
    status.textContent = navigator.onLine ? (pending ? 'Saving…' : 'Saved') : 'No signal' + (pending ? ', ' + pending + ' kept on this phone' : '');
    status.className = 'text-13 ' + (navigator.onLine ? 'text-ink-muted' : 'text-warning');
  }

  function render() {
    var list = $('list');
    var shown = groups();
    list.innerHTML = '';
    var next = null;
    shown.forEach(function (g) { g.shots.forEach(function (s) {
      if (opened === s.id) next = s;
    }); });
    if (!next && filter !== 'done') {
      shown.forEach(function (g) { g.shots.forEach(function (s) { if (!next && !s.later_today) next = s; }); });
      if (!next && shown.length) next = shown[0].shots[0];
    }
    shown.forEach(function (g) {
      var section = el('section', 'panel');
      var head = el('div', 'panel-header');
      head.appendChild(el('h2', 'section-title', g.title));
      head.appendChild(el('span', 'chip', filter === 'done' ? String(g.shots.length) : g.shots.length + ' left'));
      section.appendChild(head);
      var ol = el('ol', 'set-list');
      g.shots.forEach(function (s) { ol.appendChild(s === next ? card(s) : row(s)); });
      section.appendChild(ol);
      list.appendChild(section);
    });
    if (!shown.length) {
      var empty = el('div', 'panel panel-body');
      empty.appendChild(el('p', 'section-title', filter === 'done' ? 'Nothing captured yet' : !state.shots.length ? 'No shots on the list' : 'All done here'));
      list.appendChild(empty);
    }
    filters();
    progress();
    syncStatus();
  }

  function change(shot, op, quiet) {
    op.shot = shot.id;
    op.at = new Date().toISOString();
    if (op.op === 'status') shot.status = op.status;
    if (op.op === 'note') shot.notes = op.text;
    if (op.op === 'clip') shot.clip = op.text;
    state.ops.push(op);
    save();
    if (quiet) syncStatus(); else render();
    flush();
  }

  $('idea-form').addEventListener('submit', function (event) {
    event.preventDefault();
    var box = this.querySelector('input');
    var kind = this.querySelector('select').value;
    var text = box.value.trim();
    if (!text) return;
    var id = uuid();
    state.shots.push({ id: id, code: '', kind: kind, kind_name: this.querySelector('select').selectedOptions[0].textContent, how: '', who: '', script: '', needs: [], description: text, status: 'captured', notes: '', clip: '', priority: 'nice', place: '', unplanned: true, post: '' });
    state.ops.push({ op: 'idea', id: id, text: text, kind: kind, status: 'captured', at: new Date().toISOString() });
    box.value = '';
    $('said').textContent = 'Added and marked captured.';
    save();
    render();
    flush();
  });

  /* What to bring: ticks stay on this phone. */
  if (initial.packing.length) {
    $('packing').hidden = false;
    initial.packing.forEach(function (item) {
      var li = el('li');
      var label = el('label', 'flex items-center gap-3 py-1.5 text-14');
      var box = el('input', 'checkbox');
      box.type = 'checkbox';
      box.checked = !!state.packed[item.name];
      box.addEventListener('change', function () { state.packed[item.name] = box.checked; save(); });
      label.appendChild(box);
      label.appendChild(el('span', 'flex-1', item.name));
      if (item.codes.length) label.appendChild(el('span', 'meta', item.codes.join(', ')));
      li.appendChild(label);
      $('packing-list').appendChild(li);
    });
  }

  /* The teleprompter: the lines, large, moving at speaking pace. */
  var prompter = (function () {
    var dialog = document.querySelector('[data-prompter]');
    var box = dialog.querySelector('[data-prompter-text]');
    var play = dialog.querySelector('[data-play]');
    var speedButton = dialog.querySelector('[data-speed]');
    var size = 2.5, speed = 1, seconds = 1, frame = null, last = 0, at = 0;
    function stop() { if (frame) cancelAnimationFrame(frame); frame = null; play.textContent = 'Start'; }
    function step(now) {
      var pixels = box.firstElementChild.offsetHeight / Math.max(4, seconds) * speed;
      at += pixels * Math.min(0.1, (now - last) / 1000);
      last = now;
      box.scrollTop = at;
      if (at >= box.firstElementChild.offsetHeight + 40) return stop();
      frame = requestAnimationFrame(step);
    }
    play.addEventListener('click', function () {
      if (frame) return stop();
      if (box.scrollTop >= box.firstElementChild.offsetHeight) box.scrollTop = 0;
      at = box.scrollTop;
      last = performance.now();
      play.textContent = 'Pause';
      frame = requestAnimationFrame(step);
    });
    speedButton.addEventListener('click', function () {
      speed = { 1: 1.25, 1.25: 0.75, 0.75: 1 }[speed];
      speedButton.textContent = speed + '×';
    });
    speedButton.setAttribute('aria-label', 'Speed');
    dialog.querySelectorAll('[data-size]').forEach(function (b) {
      b.addEventListener('click', function () {
        size = Math.min(5, Math.max(1.5, size + 0.5 * Number(b.getAttribute('data-size'))));
        dialog.style.setProperty('--prompter', size + 'rem');
      });
    });
    dialog.querySelector('[data-close]').addEventListener('click', function () { dialog.close(); });
    dialog.addEventListener('close', stop);
    return {
      show: function (shot) {
        box.firstElementChild.textContent = shot.script;
        seconds = shot.speaking || 1;
        dialog.showModal();
        box.scrollTop = 0;
        play.focus();
      },
    };
  })();

  var sending = false;
  var signedOut = false;
  function flush() {
    if (sending || !navigator.onLine || !state.ops.length) return;
    sending = true;
    var batch = state.ops.slice();
    fetch(initial.sync, {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf },
      body: JSON.stringify({ ops: batch }),
    }).then(function (response) {
      if (response.status === 403 || response.redirected) throw new Error('signed-out');
      if (!response.ok) throw new Error('server');
      return response.json();
    }).then(function () {
      signedOut = false;
      state.ops = state.ops.slice(batch.length);
      save();
    }).catch(function (err) {
      signedOut = !!err && err.message === 'signed-out';
    }).finally(function () {
      sending = false;
      syncStatus();
      if (signedOut) $('status').textContent = 'Sign in again to save (kept on this phone)';
      if (state.ops.length && navigator.onLine) setTimeout(flush, 5000);
    });
  }

  window.addEventListener('online', function () { syncStatus(); flush(); });
  window.addEventListener('offline', syncStatus);
  setInterval(progress, 60000);
  render();
  flush();

  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register(root.getAttribute('data-sw'), { scope: '/shoots/' }).catch(function () {});
  }
  // Keep this page and its files for the next visit without signal.
  if (window.caches) {
    var urls = [location.href];
    document.querySelectorAll('link[rel=stylesheet], script[src]').forEach(function (node) { urls.push(node.href || node.src); });
    caches.open('onset-v2').then(function (cache) { return cache.addAll(urls); }).catch(function () {});
  }
})();
