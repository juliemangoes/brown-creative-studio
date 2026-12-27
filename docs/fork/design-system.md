# Design system

The studio's interface is built from a small set of tokens and components. The
live reference is the style guide at **`/design-system/`** (studio staff only),
which renders every component in the current theme.

**Direction (since December 2026): brown, soft and direct.** A tan page with white,
20 px cards; bold page titles and large light figures in Hanken Grotesk (no serif anywhere, the owner's choice); espresso pill buttons and a
section pill across the top instead of a side rail. The palette is brown throughout.
Orange is the one accent and is spent on purpose: the next thing to do, today, counts.
Status keeps its own green, amber and red, because those colours carry meaning.
The layout follows a dashboard the owner chose as a reference; the colours are the
owner's choice. It replaced two earlier directions (serif editorial, then a quiet
neutral one).

**Say less.** No paragraph explains a screen. What stays visible is what someone needs to act
safely: what deleting removes, who sees something, legal lines, errors. Definitions and sources
go in a closed `<details>` whose `<summary class="meta">` names them.

## Tokens

Defined once, for light and dark, in `theme/static_src/src/styles.css`. Templates
use them through Tailwind utilities; Tailwind's own palette, sizes, radii and
shadows are switched off, so anything else produces no CSS.

| Use | Utilities |
|---|---|
| Backgrounds | `bg-canvas` (the page), `bg-surface` (cards, menus, the section pill), `bg-sunken` (rows and wells inside a card, hover) |
| Lines | `border-hairline` (dividers), `border-hairline-strong` (outlines a label already identifies: secondary buttons, chips), `border-control` (inputs and other outlines that identify a control; 3:1) |
| Text | `text-ink`, `text-ink-muted` (the only two text colours that meet AA everywhere) |
| Action | `bg-accent`, `text-on-accent`, `bg-accent-soft`, `border-accent-line`, `hover:bg-accent-hover` |
| Highlight | `var(--highlight)` with `var(--on-highlight)`: orange, through `.btn-highlight`, `.chip-highlight`, `.notice-count` |
| Charts | `var(--chart)` walnut for bars and lines, `var(--chart-now)` orange for today, `--chart-good`, `--chart-poor` for meters |
| Glow | `--sky-high`, `--sky-mid`, `--sky-low`, `--sky-dusk`: the gradient of a `.sky` card |
| Status | `text-success`/`bg-success-soft`, `warning`, `danger`, `info` in the same pattern |
| Overlays | `bg-scrim/50`, `text-on-scrim` (over media) |
| Type | `text-12` … `text-44` (12, 13, 14, 16, 20, 24, 32, 44); Hanken Grotesk throughout. `font-display` is the same family, kept for headings |
| Shape | `rounded-control` (12 px: fields, pictures), `rounded-panel` (20 px: cards, dialogs), `rounded-full` for buttons, tabs, chips and avatars |
| Elevation | None on cards: white on tan is enough. Only floating things cast a shadow: `shadow-menu`, `shadow-dialog` |

In CSS, use the variables (`var(--surface)`, `var(--text-secondary)`…). Never use
hex values in templates; the guard tests reject them. `--raise` is set by each card, so
a secondary button, chip or tab strip is white on the page and tan on a card.
User-chosen data colours (calendar events, content pillars, client colours) are data,
not tokens, and are drawn from the colour-blind-checked palette in
`templates/calendar/partials/event_form.html`.

## Components

`theme/static_src/src/components.css`: `.btn` with `.btn-primary`, `.btn-secondary`,
`.btn-quiet`, `.btn-highlight`, `.btn-danger`, `.btn-danger-quiet`, `.btn-sm`, `.btn-icon`; `.field`,
`.label`, `.input`, `.select`, `.textarea`, `.help`, `.field-error`; `.panel`,
`.panel-header`, `.panel-body`, `.well`, `.sky` (up next), `.card-fill` (one card that
fills a full-height page); `.page-head`/`.page-actions`, `.cards`, `.stack` (12 px gaps);
`.status` with a tone, `.chip`; `.avatar`/`.client-mark` with `data-tone`; `.figures`;
`.bars`/`.bar`; `.slots`/`.slot`; `.meter`; `.tabs`/`.tab`;
`.table`; `.menu`/`.menu-item`; `.dialog`; `.side-panel`; `.toast`; `.stepper`/`.step`;
`.state`; `.segmented`/`.segment` (switching between views or filters: mark the current
one with `aria-current="page"`, or `aria-pressed` on buttons); `.stat-label`/`.stat-value`;
`.page-title`, `.client-name`, `.section-title`,
`.meta`, `.kbd`; `.lead-figures`, `.strip` (small figures in one card), `.stat-hero`, `.select-pill`;
`.ideas`, `.idea` (the research board: each recommendation drawn from its own figures),
`.table-fit` (a short table that fits a phone instead of scrolling), `.table-stack` (rows become short
entries on phones); `.summary` (a card that opens); `.pager` (earlier, later and the period);
`.day-card`, `.tile-words` (a post without a picture); `.summary-cards`; `.figure` (a figure tile that is a link: its name, the number, then what it
counts); `.shot`, `.shot-kind` (`shoots/_kind.html`), `.set-now` (the shot being filmed), `.prompter`; `.mini-cal`, `.agenda` (the phone calendar).

Template partials and tags (`apps/design_system`):

```django
{% include "ds/_page_header.html" with eyebrow=workspace.name title="Calendar" action_url=url action_label="New post" %}
{% include "ds/_state.html" with kind="empty" title="…" body="…" action_url=url action_label="…" %}
{% load ds %}{% status "post" platform_post.status %}   {# also "production", "invoice", "pipeline" #}
<span class="client-mark" data-tone="{% tone client.name %}">C</span>   {# the same colour everywhere #}
<span class="bar-fill" style="--v: {{ n|percent_of:highest }}"></span>
```

## Rules

- One primary action per screen, and at most one orange button; row and card actions are secondary.
- Status is always a word plus a colour.
- Every screen designs its loading, empty, error and no-permission states; empty
  states say what to do next.
- Motion 120–200 ms; `prefers-reduced-motion` turns it off.
- Icon-only controls carry an `aria-label`; focus is always visible (2 px accent outline,
  also on inputs).
- Views of the same thing (Plan / Campaigns / Key dates, Week / Month) use `.segmented`;
  sections of an object (a client's Overview, Contacts…) use `.tabs`.
- Every page starts with `<header class="page-head">` around the `.page-title`, then tabs, so titles
  never move between pages.
- A titled part of a page is a `<section>` that starts with its `.section-title`: the space above it
  is set in `components.css`, not in the template.
- Links keep an underline; it is drawn softly and darkens on hover.

## Shell

`apps/studio/navigation.py` lists the sections: `TOP` are in the bar, the rest under
More, and phones and tablets get them all in a drawer (`DRAWER_GROUPS`). The portal has
the same bar (`apps/studio/portal.py`, `TOP`). A section appears as soon as
its URL resolves, so a new module only needs its URL names to match (for example
`studio:today`, `clients:list`, `shoots:list`). The command menu (Ctrl/Cmd K) is
built from the same registry.

## Phones

- The top bar holds the client and **+**, nothing else. The sections used every day are in a frosted
  bar floating at the bottom (`.bottom-bar`; `BOTTOM` in `apps/studio/navigation.py`, and in
  `apps/studio/portal.py` for the portal), and its **Menu** opens the rest, with search,
  notifications and the account. An orange dot means something is unread.
- The Source code link (AGPL) is in that menu on phones, with Terms and Privacy in the portal; the
  footer shows from 640 px. Never remove one without the other being visible.
- Pages scroll under the bar and end above it. A page that is one full-height card puts `.under-bar`
  on what scrolls inside it. Anything fixed to the bottom needs `.above-bar`. The composer has no
  bar: it is full screen, with its own actions along the bottom (`block bottom_bar`).
- The glass turns solid when the browser cannot blur or the person asks for less transparency.
- Lists in tables use `.table-stack`: the first cell is the entry's title, `data-cell="end"` sits
  opposite it, `data-cell="action"` goes last, `data-cell="skip"` is left out, and `data-label`
  names a bare number or date. Check at 320 px.
- Today stays short: `.figures-row` (three small figures on one line), `.slot-words` (a post in two
  lines), `.items-short` with `.items-more` (three rows, then Show all). What needs attention comes
  before the week, in the markup too, so the reading order matches.
- Tabs that don't fit scroll: `static/js/tabs.js` brings the current one into view and fades the edge.
- Filters fold behind one round button (`ds/_filter_toggle.html`), with a dot when one is set.
- The calendar is a small month or week of dots over a day-by-day list
  (`apps/planning/agenda.py`, `planning/_phone_calendar.html`), one row per post.

## Checking a change

```bash
python manage.py apply_design_tokens --check   # templates on the tokens
pytest apps/design_system apps/studio          # guards, contrast, shell
```

Then look at `/design-system/` and the changed screens in both themes (account menu,
Theme) and at phone width.
