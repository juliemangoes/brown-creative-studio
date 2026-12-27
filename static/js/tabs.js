/* Rows of tabs that are wider than the screen: bring the current one into view,
   and fade the edge where there is more to see (styled by data-more in components.css). */
(function () {
    'use strict';
    var ROWS = '.tabs, .segmented, .subnav';
    var CURRENT = '[aria-current], [aria-selected="true"], [aria-pressed="true"], .active, .is-active';

    function mark(row) {
        var room = row.scrollWidth - row.clientWidth;
        var left = row.scrollLeft > 2, right = row.scrollLeft < room - 2;
        if (room > 2 && (left || right)) row.dataset.more = left && right ? 'both' : left ? 'start' : 'end';
        else delete row.dataset.more;
    }

    function prepare(row) {
        if (row.scrollWidth > row.clientWidth + 2) {
            var current = row.querySelector(CURRENT);
            if (current) {
                var gap = current.getBoundingClientRect().left - row.getBoundingClientRect().left;
                row.scrollLeft += gap - (row.clientWidth - current.offsetWidth) / 2;
            }
        }
        if (!row.dataset.tabs) {
            row.dataset.tabs = 'ready';
            row.addEventListener('scroll', function () { mark(row); }, { passive: true });
        }
        mark(row);
    }

    function all(root) {
        (root && root.querySelectorAll ? root : document).querySelectorAll(ROWS).forEach(prepare);
    }

    all();
    document.addEventListener('htmx:afterSettle', function (event) { all(event.target); });
    window.addEventListener('resize', function () { document.querySelectorAll(ROWS).forEach(mark); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { all(); });
})();
