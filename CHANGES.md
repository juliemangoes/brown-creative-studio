# Changes to upstream files

Brown Creative Studio is a fork of [BrightBean Studio](https://github.com/brightbeanxyz/brightbean-studio)
(AGPL-3.0), forked at upstream commit `14b92fc` on 2026-11-18.

Every change to a file that came from upstream is recorded here with its date and
reason, so each upstream merge can be reviewed against a known list. New features
live in new Django apps and new files; those are listed per entry but need no
merge care. See [docs/fork/README.md](docs/fork/README.md) for the working rules
and the upstream merge procedure.

## 2026-12-27 · Interface rework: browns, cards and a top bar

The owner asked for a much more modern interface, chose a card dashboard as the
reference, and asked for browns with an orange accent. Rules and tokens are in
[docs/fork/design-system.md](docs/fork/design-system.md). Views and permissions are
unchanged except where listed.

### Upstream files changed by hand

| File | Change | Reason |
|---|---|---|
| `theme/static_src/src/styles.css` | New palette for both themes, `--highlight`, `--chart*`, `--sky-*`; Hanken Grotesk as the only family (Geist removed); 12 px and 20 px radii, pills; no card shadows; the shell (`.topbar`, `.nav-pill`, `.drawer`, `.subnav`, `.page`). The unused `--brand-*` colour scale is gone. | New look. |
| `templates/base.html` | The side rail is replaced by a top bar and, below 1280 px, a drawer; `block sidebar_nav` now holds the settings pages list beside the content; the analytics chart reads `--chart`. | New shell. |
| `templates/layouts/settings.html`, `workspace_settings.html` | The pages list is a labelled `<nav>` with `aria-current`. | New shell, accessibility. |
| `templates/client_portal/portal_base.html`, `_nav.html`, `dashboard.html`, `approval_queue.html`, `_client_card.html`, `_notice.html` | Top bar with the main sections and More, a phone menu (`_menu_button.html`), a card layout; Home greets the client by first name. | New look. |
| `apps/client_portal/views.py` | `first_name` in the dashboard context. | The greeting. |
| `templates/calendar/*`, `templates/composer/*`, `templates/inbox/*`, `templates/media_library/*`, `templates/analytics/*`, `templates/account/*`, `templates/accounts/*`, `templates/organizations/*`, `templates/workspaces/*`, `templates/members/*`, `templates/api_keys/*`, `templates/notifications/*`, `templates/social_accounts/*`, `templates/intelligence/*`, `templates/approvals/*`, `templates/onboarding/partials/_checklist.html`, `templates/settings_manager/index.html`, `templates/allauth/elements/h1.html` | Classes only: ruled sections became cards, buttons and tabs became pills, plainer labels in sentence case. `media_library/library_index.html` extends `base.html` (it is not a settings page) and gains a heading. Missing accessible names added in the composer. | New look. |
| `apps/approvals/templatetags/approval_extras.py` | The status badge returns a tone for the shared `.status` class instead of four colours. | One status style. |
| `apps/composer/views.py` | Sentence-case default idea columns ("To do", "In progress") and a plainer first idea. Existing boards keep their names. | Copy. |
| `apps/calendar/views.py`, `templates/calendar/calendar.html`, `templates/calendar/partials/{month_grid,week_grid,day_grid,publish_calendar_shell,publish_list_shell}.html` | On phones the grids give way to a small month of dots and a day-by-day list (`agenda` in the context); filters fold. The queries are the same. | The grid could not be read on a phone. |
| `templates/inbox/partials/_filter_bar.html`, `templates/media_library/library_index.html` | Filters fold behind one button on phones. | Calmer phone screens. |
| `templates/analytics/*`, `templates/accounts/*`, `templates/api_keys/*`, `templates/notifications/*`, `templates/workspaces/*`, `templates/organizations/*`, `templates/social_accounts/*`, `templates/inbox/*`, `templates/members/*`, `templates/composer/*`, `templates/client_portal/*` | Explanatory paragraphs removed or cut to one line. Consequences, privacy and legal lines and platform disclosures stay. | The owner asked for far less text. |
| `templates/approvals/partials/comment_list.html` | A `{# #}` comment over several lines was printed on the page; it is now `{% comment %}`. | Bug. |
| `templates/base.html`, `templates/client_portal/portal_base.html`, `templates/client_portal/_menu_button.html` | On phones a bar along the bottom (`studio/shell/_bottom_bar.html`, `client_portal/_bottom_bar.html`) replaces the footer; the Source code link moves into its menu. `viewport-fit=cover` for the safe area. | The owner asked for a bottom navigation bar. |
| `templates/composer/compose.html`, `templates/calendar/calendar.html`, `templates/calendar/partials/{publish_approvals,publish_calendar_shell,publish_list_shell}.html`, `templates/media_library/library_index.html`, `templates/approvals/partials/_toasts.html` | Floating buttons and messages sit above the bar, full-height pages scroll under it, and the composer has no bar. | The same. |
| `static/favicon/site.webmanifest` | Colours follow the palette. | Matches the app. |
| `apps/client_portal/decorators.py` | `portal_auth_required` runs the view in the client's time zone. | Bug: the portal calendar and other times read in UTC, so a 17:00 post showed as 23:00. |
| `templates/base.html`, `templates/client_portal/portal_base.html` | Load `static/js/tabs.js` (the current tab scrolls into view, hidden ones fade); the accounts chart labels days as "18 Dec". | Final interface pass. |
| `apps/analytics/templatetags/analytics_extras.py`, `templates/analytics/_post_table.html` | `short_date` filter for the post dates. | Dates read "2026-12-18". |
| `templates/calendar/calendar.html`, `templates/calendar/partials/{month_grid,publish_calendar_shell}.html` | The month fills its card; the status mark on a post is straight. | Final interface pass. |
| `templates/inbox/feed.html`, `templates/media_library/_asset_card.html`, `templates/workspaces/settings.html`, `templates/approvals/partials/_approval_row.html` | Rows that wrapped badly on phones, and rows that did not line up. | The same. |

Fork files changed: `components.css` (rewritten), the shell partials (`_rail_*` deleted;
`_topbar.html`, `_nav_item.html`, `_drawer.html`, `_account_menu.html` added), every fork
template (cards, one 12 px gap, full width), `apps/studio/navigation.py` (`TOP`,
`DRAWER_GROUPS`), `apps/studio/portal.py` (`TOP`), Today (greeting, next post, figures,
one row per post with a publishing problem, which is also how it is now counted), and
`apps/reports/presentation.py` (`areas`, the fill under a chart line). Scrolling tables
can be focused from the keyboard. New Spanish portal strings are translated.
`static/fonts/geist/` is deleted and `static/fonts/hanken-grotesk/` (OFL) added. The phone calendar is
`apps/planning/agenda.py` and `planning/_phone_calendar.html`. Results: one leading figure with its chart,
what is missing named once, definitions under "About these figures"; the report's platform tables fit a
phone (their numbers were cut off). Research: a board that draws each
recommendation from its own figures (`apps/research/board.py`; the new `ResearchItem.display`, migration
`research.0002`), with the evidence on the other side of the card, and shorter sentences in new briefs.
Page titles are bold. Final pass: titles sit at one height on every page (`.page-head`), tables become
short entries on phones (`.table-stack`), empty choices in forms say "Not set" or "Choose"
(`apps/clients/forms.py`), a chart covers only the days that have figures, percentages in goals carry
their sign, Today is a third shorter on phones with what needs attention first (long lists show three rows), and a credit note no longer offers "Record a payment". The Plan's warnings are one row per post (`Warning.subject`).

### Today's figures (`apps/studio`, fork only)

- Each figure is a link with its name above the number and what it counts below it.

### Shot lists (`apps/shoots`, fork only)

- A shot has a type (A-roll, B-roll, voice-over, sound, photo), framing, movement, orientation, who is in
  it, what is said, props, clip length and time to film (migration `shoots.0002`). The planning logic is
  in `apps/shoots/shotlist.py`: starter sets for a post, what a post still misses, the day's time against
  the booking, filming order by place, and the packing list.
- On-set mode opens the next shot, works through the list by place, has a teleprompter, and takes clip
  numbers, which match the camera's own files on upload. Voice-overs can be recorded later.
- Script lines reach the call sheet only when `Shoot.share_script` is on. Notes, props and clip numbers never do.
- `.side-panel` now sits above its backdrop: every side panel in the app was drawn under the dimming.

### New page

- `/approvals/` (`studio:approvals`): everything waiting for approval across the clients a
  person works on as studio staff. Client users are sent to the portal. Before this, the
  Approvals section needed a client to be chosen first.

### Behaviour changes to watch on upstream merges

- `apply_design_tokens` no longer turns pill-shaped buttons into square ones; upstream's
  `rounded-full` buttons are kept.
- Upstream markup for the side navigation has no place to go: move new links into
  `apps/studio/navigation.py`.

### Changed test expectations

- `apps/design_system/tests/test_tokens.py`: the new anchor colours, and more pairs checked
  (text on the highlight and on each colour of the glow). All contrast limits are unchanged.
- `apps/design_system/tests/test_codemod.py`: pills stay pills.
- `apps/studio/tests/test_shell.py`: sections are found by `data-section` in the top bar;
  Approvals now opens without a client.
- `apps/studio/tests/test_today.py`, `test_languages.py`, `apps/reports/tests/test_reports.py`,
  `apps/planning/tests/test_planning.py`, `apps/shoots/tests/test_shoots.py`: reworded copy.
- `apps/composer/tests/test_proposed_publish_at.py` ("1 Sep, 09:00"),
  `apps/social_accounts/tests/test_views.py` ("Connect a platform"),
  `apps/intelligence/tests/test_discard_checkout.py` ("Discard checkout session"): reworded copy.

## 2026-11-25 · Phase 8: intelligence

### Upstream files changed by hand

| File | Change | Reason |
|---|---|---|
| `config/settings/base.py` | `apps.research` in `LOCAL_APPS`. | New app. |
| `config/urls.py` | `/research/`. | New pages. |
| `.env.example` | `RESEARCH_PROVIDER`, `RESEARCH_BRIEF_WEEKDAY`. | Documented settings. |

Fork files changed: `apps.studio.permissions` adds `view_research` (owner, manager, editor, viewer)
and `manage_research` (owner, manager, editor); the rail's Research section (registered since Phase 1)
now opens and needs `view_research`; the demo adds research profiles, swipe-file examples, this
week's briefs and an earlier recommendation judged against the client's usual.

### Behaviour changes to watch on upstream merges

- The fork reads BrightBean's `_latest_post_stats` (`apps.analytics.services`) to judge outcomes, and
  creates BrightBean `Idea` rows (tagged `research`) from recommendations.
- BrightBean's hosted Intelligence add-on (`apps.intelligence`) stays off; this is separate.

### New files

- `apps/research/`: `ResearchProfile`, `SwipeItem`, `ResearchBrief`, `ResearchItem` (a recommendation
  without evidence is saved as a hypothesis); the weekly brief in three groups, acting on
  recommendations, outcome checks and the track record (`services.py`); trend sources behind an
  adapter, `none`/`mock` (`sources.py`); AI help for why-fits, hooks and captions with avoided-topic
  and number checks (`ai.py`); an hourly job (general lane) that prepares briefs on the chosen
  weekday and checks outcomes (`tasks.py`); views, templates and tests.
- `docs/fork/research.md`.

### Changed test expectations

None.

## 2026-11-25 · Phase 7: results

### Upstream files changed by hand

| File | Change | Reason |
|---|---|---|
| `apps/client_portal/views.py` | `portal_reports` (the "Reports coming soon" placeholder) redirects to the fork's portal Results. | The brief: replace the placeholder with real reports. |
| `apps/notifications/models.py` (+ migration `0008`) | Event type `report_review`. | Approvers are told when a report waits for them. |
| `apps/design_system/templatetags/ds.py` | Status vocabulary for reports (Draft, Waiting for approval, Approved, Shared with the client). | Shared status labels. |
| `config/settings/base.py` | `apps.reports` in `LOCAL_APPS`. | New app. |
| `config/urls.py` | `/results/` (studio), `/portal/results/` (before the portal's catch-all), `/report/` (share links). | New pages. |
| `requirements.txt` | `anthropic>=2.0,<3.0`. | The Claude adapter for report drafts (only used when `AI_PROVIDER=claude`). |
| `.env.example` | `AI_PROVIDER`, `AI_MODEL`. | Documented settings. |

Fork files changed: the rail's **Reports** opens a client's Results (BrightBean's per-account
analytics stay one tab away); `apps.studio.permissions` adds `manage_reports` (owner, manager,
editor) and `approve_reports` (owner, manager); client health gains a Goals signal; Today lists
reports waiting for approval; `ClientScopeMiddleware` allows `reports_portal` and `reports_public`,
and `/report/` links are rate-limited like the others; the demo adds 100 days of Instagram and
Facebook figures, October posts with pillars, formats and hooks, goals, a shared report and one
waiting for approval; Spanish translations for every new portal and email string.

### Behaviour changes to watch on upstream merges

- The fork reads BrightBean's `AccountInsightsSnapshot`/`PostInsightsSnapshot` and its
  `_post_summed_series_for_metric` and `_latest_post_stats` helpers in `apps.analytics.services`
  (private names). A rename upstream breaks `apps/reports/figures.py`; its tests will say so.
- `/portal/reports/` now redirects to `/portal/results/`.

### New files

- `apps/reports/`: the metric catalog with each metric's definition and source per platform
  (`catalog.py`); figures for a client and period with comparisons, combined/calculated/imported
  labels, the Facebook reach break and "not available" reasons (`figures.py`); `ClientGoal`,
  `Report` (draft → waiting for approval → approved → shared; figures frozen at approval; internal
  notes never shown to the client) and `ImportedMetric` (`models.py`); the report workflow
  (`services.py`); AI drafting behind an adapter with `mock`/`claude`/`none` and a check for numbers
  not in the figures (`ai.py`); one presentation for preview, portal, link and PDF
  (`presentation.py`); the PDF (`pdf.py`, fpdf2); studio views (dashboard, goals, reports, CSV
  import), portal Results and the public share link; templates; tests.
- `docs/fork/results.md`.

### Changed test expectations

- `apps/studio/tests/test_shell.py::test_switching_client_keeps_the_section` (a fork test): switching
  client from the analytics page now lands on the other client's Results, because the Reports
  section opens Results.

## 2026-11-24 · Phase 6: publishing

### Upstream files changed by hand

| File | Change | Reason |
|---|---|---|
| `apps/composer/models.py` (+ migration `0024`) | `PlatformPost.Status.MANUAL_ACTION` ("Manual action needed"); transitions `scheduled`/`publishing` → `manual_action` → `published`, `draft`, `changes_requested`; its colour. | TikTok assisted posting: a due post someone posts by hand, never "Failed". |
| `apps/composer/status.py` | `manual_action` ranks between `approved` and `scheduled` in the post-level status. | Mixed posts show the action needed. |
| `apps/composer/views.py` | The per-account chip refuses to reschedule a failed post whose outcome is unknown (points to Publishing); `manual_action` counts as past review. | Safe retry: no second copy. |
| `apps/publisher/engine.py` | `poll_and_publish` first routes nearly-due hand-posted posts (`apps.publishing`); the due query excludes hand-posted platforms; success stores the live link (`platform_extra["live_url"]`); an ambiguous Facebook/Instagram failure (timeout, dropped connection, 5xx) fails with "may or may not be live" and a flag instead of an automatic retry; an interrupted Facebook/Instagram publish is flagged the same way; a TikTok inbox result becomes `manual_action`; owners are alerted on every failure; Instagram's live publishing limit is checked before `publish_post` (`provider.check_publishing_limit`). All isolated, each marked in the code. | Brief: publish once, no duplicate on retry, inbox is not failure, alert the owner, live limit. |
| `providers/instagram.py` | `check_publishing_limit()` reads `content_publishing_limit` and raises `QuotaExceededError` when used up; a failed check never blocks. | Brief: check the live limit rather than hard-coding it. |
| `apps/notifications/models.py` (+ migration `0007`) | Event types `manual_publish`, `publish_check`. | Notifications for posting by hand and pre-publish problems. |
| `apps/approvals/templatetags/approval_extras.py`, `apps/design_system/templatetags/ds.py` | Label and tone for `manual_action` (the Phase 1 placeholder key renamed). | Shared status vocabulary. |
| `config/settings/base.py` | `apps.publishing` in `LOCAL_APPS`. | New app. |
| `config/urls.py` | `/publishing/`. | New pages. |
| `config/settings/test.py` | `TIKTOK_DIRECT_POST_ENABLED = True`. | BrightBean's publisher tests exercise TikTok Direct Post; production defaults to off. |
| `.env.example` | `TIKTOK_DIRECT_POST_ENABLED`, `PUBLISHING_*`. | Documented settings. |

Fork files changed: `apps/studio/migrations/0003_studio_platforms.py` hides every platform except
Facebook, Instagram and TikTok (Platform visibility; an admin can show them again); the rail gains
**Publishing** (`view_plan`); Today gains **Post by hand** and **Won't go out as it stands**;
`apps/reviews` ignores the publisher's own keys in `platform_extra` (`live_url`,
`outcome_unknown`) when fingerprinting and when deciding to reopen, adds `manual_action` to the
statuses a change reopens; `apps/planning` labels `manual_action` and the portal calendar shows such a post as Scheduled; the demo adds a TikTok post to
post by hand, an uncertain Instagram failure and a published TikTok with its link.

### Behaviour changes to watch on upstream merges

- **TikTok is never sent to TikTok's API** while `TIKTOK_DIRECT_POST_ENABLED` is false (the
  default). It becomes Manual action needed an hour before its time.
- **No automatic retry after an uncertain Facebook/Instagram failure.** BrightBean retried every
  retryable error; the fork stops on timeouts, dropped connections and 5xx answers from those two
  platforms, because they take no idempotency key. Clean refusals are retried as before.
- **A failed post flagged `outcome_unknown` cannot go back to `scheduled`** from any route unless
  `apps.publishing.services.retry(confirmed_not_live=True)` clears the flag (a `pre_save` guard).
- Studio owners get a `post_failed` notification for every failure, as well as the author.

### New files

- `apps/publishing/`: `ManualPublishTask` (who posts it, when, the live link and ID, done once),
  `PublishAlert` (one alert per post, problem and time); routing, completion, reassignment, safe
  retry and "it is live" (`services.py`); pre-publish checks (`checks.py`); the publishing queue
  (all clients and per client), the manual posting page with download and copy, retry and mark
  live (`views.py`, templates); a 15-minute job for checks and reminders in the general lane
  (`tasks.py`); the retry backstop (`signals.py`); tests.
- `docs/fork/publishing.md`.

### Changed test expectations

- `apps/publisher/tests.py::PublishErrorIsNeverRawTest::test_an_exhausted_retry_budget_stops_promising_a_retry`
  patches `outcome_unknown` to False: a 503 from Instagram is now an unknown outcome that is never
  retried; the test is about the retry budget.
- `apps/social_accounts/tests/test_views.py::TestConnectPlatformView` makes every platform visible
  first, because the fork hides Bluesky, Threads and the others.

## 2026-11-24 · Phase 5: portal and billing

### Upstream files changed by hand

| File | Change | Reason |
|---|---|---|
| `config/settings/base.py` | `apps.billing`, `apps.conversations` in `LOCAL_APPS`; the `i18n` context processor; `PublicLinkRateLimitMiddleware` and `LanguageMiddleware` after `ClientScopeMiddleware`. | New apps; per-person language; rate limits on links that work without signing in. |
| `config/urls.py` | `/portal/billing/`, `/portal/shoots/`, `/portal/calendar/`, `/portal/messages/` (before the portal's catch-all token pattern), `/billing/`, `/messages/`, `/invoice/` (public share links). | New pages. |
| `apps/notifications/models.py` (+ migration `0006`) | Event types `proposal_accepted`, `contract_signed`, `payment_submitted`, `client_message`. | The brief: extend notifications for the new modules. |
| `apps/client_portal/services.py` | The magic-link email's subject and body render in the client's language (`apps.studio.languages.for_user`). | Spanish portal and emails. |
| `templates/client_portal/portal_base.html` | `{% load i18n %}`, `lang` from the active language, every label translatable, the English/Español switch in the header (and at the foot on phones). | Spanish portal. |
| `templates/client_portal/dashboard.html` | Translatable strings; one include, `studio/portal/_coming_up.html` (next shoots, scheduled posts, invoices due). | Spanish portal; Home shows what is coming next. |
| `templates/client_portal/_client_card.html`, `approval_queue.html`, `published.html`, `activity.html`, `reports.html`, `magic_link_confirm.html`, `magic_link_expired.html`, `email/magic_link.txt`, `email/magic_link.html` | Strings wrapped for translation; dates day-first (`j M Y`, 24-hour time). | Spanish portal; Belize and Guatemala write dates day-first. |
| `Dockerfile` | Installs `gettext` and runs `compilemessages` before `collectstatic`. | Compiled translations in the image (`.mo` files are not committed). |
| `.github/workflows/ci.yml` | Compiles translations before pytest. | Language tests need the compiled catalog. |
| `.env.example` | `BILLING_PAYMENT_PROVIDER`, `BILLING_SIGNATURE_PROVIDER`, `BILLING_TAX_PROVIDER`. | Documented settings. |
| `templates/base.html` | The `onboarding/partials/_checklist.html` include ("Get started" pop-up) is removed. | Owner's decision, 2026-11-24. |

Fork files changed in earlier apps: email subjects in `apps/brand/services.py` and
`apps/client_onboarding/services.py` render in the recipient's language; `apps/brand/portal.py`
strings are translatable; `apps/shoots/templates/shoots/call_sheet.html` uses a shared,
translated `_sheet.html`; the client header gains Billing (with `view_billing`) and Messages tabs;
client health gains an Invoices signal (only for people with `view_billing`); Today gains overdue
invoices and payments to confirm; the rail's Billing section needs `view_billing`. The content
runway has no default of 12 posts: without a package (retainer posts per month) it shows the
planned count only, and Today lists no gap for that client.

### Behaviour changes to watch on upstream merges

- **Language per request.** `LanguageMiddleware` activates the person's language (their choice,
  else the studio's portal language for that client, else the browser's, else English). Studio
  screens from BrightBean are still English; dates and numbers follow the language
  (`config/formats/es`: decimal point and comma thousands, as in Belize and Guatemala).
- **Public links are rate-limited**: 60 requests a minute per IP, for signed-out visitors on
  `/call-sheet/`, `/invoice/` and `/portal/` (magic links).
- `ClientScopeMiddleware` client namespaces add `billing_portal`, `billing_public`, `shoots_portal`,
  `planning_portal`, `conversations_portal`; `studio:set_language` is a client view.

### New files

- `apps/billing/`: service catalog; proposal and contract templates; proposals (accept or
  decline in the portal); contracts (typed signature with name, email, time, IP and a SHA-256 of
  the text; e-signature adapter with a mock); invoices and credit notes (deposits, milestones,
  one-time, retainers, extras, line and invoice discounts, taxes, several currencies with the
  exchange rate stored); payments (recorded by the studio, receipts uploaded by the client and
  confirmed, online card payments behind an adapter with a mock); certified tax documents behind
  an adapter (never made up); statuses Draft, Sent, Viewed, Partly paid, Paid, Overdue, Void;
  reminders on an editable schedule; monthly retainer drafts; the finance view; invoice PDFs that
  say they are not certified tax documents. Accepting a proposal creates the contract, the
  deposit invoice, the service lines and retainer, and onboarding (or projects for an existing
  client); signing and paying the deposit tick the onboarding steps.
- `apps/conversations/`: messages between client and studio, each tied to an item (invoice,
  proposal, contract, shoot, post…); billing topics only for people who see billing.
- Portal sections: Calendar (`apps/planning/portal.py`), Shoots with a preparation checklist the
  client can tick (`apps/shoots/portal.py`), Billing, Messages, and "Coming up" on Home.
- `apps/studio/languages.py`, `Preference` model (language per person, not a new User column),
  `studio/_language_choice.html`, `locale/es/LC_MESSAGES/django.po` (portal and emails in Spanish).
- Docs: [docs/fork/portal-and-billing.md](docs/fork/portal-and-billing.md).

### Changed test expectations

None. BrightBean's tests pass unchanged.

## 2026-11-23 · Phase 4: content operations

### Upstream files changed by hand

| File | Change | Reason |
|---|---|---|
| `config/settings/base.py` | Added `apps.reviews`, `apps.planning`, `apps.shoots`, `apps.assets` to `LOCAL_APPS`. | New apps. |
| `config/urls.py` | `/portal/review/` (before the portal's catch-all token pattern), `/reviews/`, `/planning/`, `/shoots/`, `/call-sheet/`, `/assets/`. | New pages. |
| `requirements.txt` | `fpdf2>=2.8,<3.0` (LGPL-3.0, compatible with AGPL-3.0). | Call sheet PDFs. |
| `apps/approvals/services.py` | `approve_post` asks `reviews.check_client_stage` for each platform version: only a client approves the client stage, clients approve only what is waiting for them, and an approval rule's named approvers are respected. Versions it may not move are skipped; if none moved it raises with the reason. | Approval gap: studio staff could approve on the client's behalf, and a client could approve versions still in studio review. |
| `apps/approvals/views.py` | `add_comment` keeps the created comment and calls `reviews.attach_pin` (image point or video time). | Pinned feedback. |
| `apps/composer/views.py` | The status transition endpoint refuses `approved` without `check_client_stage`, and `scheduled`/`publishing` (except retrying a failed post) without `schedule_block_reason`, answering 400 with the reason. | Every route into scheduling checks that the required approvals cover the exact content. |
| `apps/calendar/views.py` | Drag-to-reschedule and bulk publish call `schedule_block_reason` before promoting a post. | Bulk publish uses `bulk_update`, which skips the model signal that otherwise guards scheduling. |
| `apps/workspaces/views.py` | New workspaces start with `approval_workflow_mode = required_internal_and_client`. | The studio's default: internal review, then one client approval before scheduling. |
| `templates/approvals/partials/comment_list.html` | Shows a comment's pin ("photo.jpg, at 0:12"). | Pinned feedback. |
| `templates/calendar/partials/month_grid.html`, `week_grid.html`, `day_grid.html`, `templates/organizations/partials/day_grid.html`, `week_grid.html` | `{% load planning %}`; the chip's title and a screen-reader label carry `{% production_label pp %}` ("Shot needed · Draft"). | Production stage and approval status together on the calendar. |
| `templates/calendar/partials/list_view.html` | The status cell adds the production stage (`{% production_stage post %}`). | Same, in the list view. |
| `templates/calendar/calendar.html` | A "Plan" button beside the view switch, for people with `view_plan` (`shell_can_plan`). | The 13-week plan is one click from the calendar. |
| `templates/media_library/_asset_detail_panel.html` | "Rights and use" button (client libraries only). | Asset rights and where an asset is used. |
| `templates/layouts/workspace_settings.html` | Two items after Client Portal: "Approvers and turnaround" (`reviews:rule`) and "Portal links" (`reviews:portal_links`). | Reach the approval rule and link revocation from the client's settings. |

### Behaviour changes to watch on upstream merges

- **Model signals guard approvals** (`apps/reviews/signals.py`). A `PlatformPost` saved into
  `scheduled` or `publishing` from another status (except a failed retry) is refused with
  `ApprovalRequiredError` unless the required approvals cover its exact content. Any change
  to approved content (title, caption, first comment, tags, media, media file or version,
  per-platform overrides) sends approved, pending-client, scheduled, failed and on-hold
  versions back to studio review, with an audit event. Code that writes in bulk
  (`bulk_update`, `QuerySet.update`) skips signals and must call `schedule_block_reason`
  itself, as the calendar now does. `apps.reviews.services.bypass()` is for fixtures only
  (the demo uses it for posts created already published).
- `ApprovalRecord` is written for every `ApprovalAction` (signal), with the exact
  `PostVersion` and content fingerprints. A submission moves the post's production stage to
  "Ready for review" (`apps/planning/signals.py`).
- New workspace permission `view_plan` (owner, manager, editor, viewer; not contributors or
  clients) opens the plan, campaigns, key dates, asset rights and a post's review history.
  Freelancers keep to their tasks and the shoots they are crew on, as the brief says. Custom
  roles need the key added to see these pages.
- `ClientScopeMiddleware` adds `reviews_portal` and `shoots_public` to the client
  namespaces. The public call sheet needs no login but only works while its share link is on.

### New files

- `apps/reviews/`: approval records with exact versions, comment pins, approval rules
  (named approvers, turnaround), the schedule guard and reopen-on-change, client-stage
  checks, override with reason, the post's full history, the client's batch review
  (week, month, everything waiting) and portal link revocation.
- `apps/planning/`: content plans (stage, format, objective, hook, script, call to action,
  dates, owner, campaign), campaigns, key dates (Belize public holidays built in), the
  13-week plan per client and across clients, warnings (gaps, one-sided pillar or format,
  no media or no approval close to the date, rights ending before the post).
- `apps/shoots/`: shoots and shot lists, booking conflicts, readiness, shot lists from
  planned posts, on-set mode that works offline (`static/shoots/onset.js`, a service worker),
  matching uploads to shots by code (scanned first), follow-up tasks, content runway, call
  sheets as a page, a share link and a PDF.
- `apps/assets/`: usage rights per media asset (source, usage, licence, releases, expiry)
  and where the asset is used.
- Today gains upcoming shoot days with what is still missing, and planned posts no shoot
  covers. The rail's Calendar section includes the Plan; Approvals includes reviews.
- Docs: [docs/fork/content-operations.md](docs/fork/content-operations.md).

### Changed test expectations

- `apps/approvals/test_workflow.py::TwoStageFlowTests`: the client-stage approval is now made
  by a client user (added in `setUp`). Studio staff approving the client stage is refused by
  design.
- `tests/test_member_role_authorization.py`: a `_studio_approved()` helper on
  `RoleAuthorizationBase` records a real studio approval (an `ApprovalAction`), used by
  `TransitionFollowUpTests::test_an_approved_post_can_still_be_scheduled_under_required_approval`
  and `ApprovalWorkflowGateTests::test_an_approved_post_is_scheduled_by_its_author`. Both wrote
  `status="approved"` straight to the database with no approval behind it, which the schedule
  guard now refuses. What they check (an approved post can be scheduled) is unchanged.

## 2026-11-23 · Modern redesign

The owner asked for a more modern interface, replacing Phase 1's editorial direction.
Tokens and components changed; markup changed only where noted. Details and the new
rules are in [docs/fork/design-system.md](docs/fork/design-system.md).

### Upstream files changed by hand

| File | Change | Reason |
|---|---|---|
| `theme/static_src/src/styles.css` | New palette (warm-neutral canvas, white surface, `--hairline-strong`), `--shadow-card`/`--shadow-raised`/`--shadow-control` per theme, radii 8 px and 12 px, Geist as the only family (Instrument Serif `@font-face` removed), headings semibold by default, rail items as raised chips, soft focus halo on inputs, shadows on the upstream button/auth helpers. | Modern look. Contrast still verified by `apps/design_system/tests/test_tokens.py`. |
| `templates/base.html` | Instrument Serif preload removed; rail loses its right border on desktop; the page column gets `.app-frame` (raised white frame on the canvas). | Modern shell. |
| `static/favicon/site.webmanifest` | `background_color` follows the new canvas. | Matches the app. |
| `templates/media_library/library_index.html` | `aria-label`/`aria-pressed` on the grid/list buttons, `aria-label` on the sort select. | axe `button-name`, `select-name` (found while checking the redesign). |
| `templates/inbox/partials/_filter_bar.html` | `aria-label` on the four filter selects. | axe `select-name`. |
| `templates/composer/partials/kanban_column.html` | `type`, `aria-label`, `aria-expanded` on the column menu button. | axe `button-name`. |

Fork files changed: `components.css` (type, buttons, inputs, panels, pill status labels,
tabs, tables, empty states, wordmark; new `.app-frame`, `.segmented`/`.segment`,
`.stat-label`/`.stat-value`), the rail brand and top bar partials, the style guide,
and the sub-navigation of Today, Clients, Plan, Brand, task status, post stage and the
portal review period (now `.segmented`). `static/fonts/instrument-serif/` is deleted
(fork-added in Phase 1, no longer used).

### Changed test expectations

- `apps/design_system/tests/test_tokens.py::test_spec_values_are_exact` checks the new
  anchor values (canvas, surface, text, control border); the accent is unchanged. All
  contrast checks are unchanged and pass.

## 2026-11-19 · Phase 3: client setup

### Upstream files changed by hand

| File | Change | Reason |
|---|---|---|
| `config/settings/base.py` | Added `apps.projects`, `apps.brand`, `apps.client_onboarding` to `LOCAL_APPS`, and the `apps.studio.context_processors.portal` context processor. | New apps; portal sections from the fork's apps. |
| `config/settings/test.py` | `PRIVATE_MEDIA_ROOT` under `test_media/`, `MALWARE_SCAN_BACKEND = "mock"`. | Tests never write private files into the checkout, and never depend on a scanner. |
| `config/urls.py` | Includes `/projects/`, `/brand/`, `/client-onboarding/`, and `/portal/brand/`, `/portal/onboarding/`, `/portal/projects/` **before** `apps.client_portal.urls`. | The portal's last pattern is a catch-all magic-link token (`/portal/<token>/`), which would otherwise swallow `/portal/onboarding/`. |
| `templates/client_portal/portal_base.html` | One loop over `portal_sections` after the Activity tab; Django messages and `portal_notices` at the top of `<main>`; the Activity tab is only current in the `client_portal` namespace. | The fork's portal sections (Getting started, Projects, Brand Hub) appear only when they have content, without editing the portal's views. The portal never showed messages, so confirmations from new actions were invisible. |
| `.env.example`, `.gitignore`, `.dockerignore` | Private files, malware scanning and onboarding settings; `private_media/` ignored. | Documented settings; client files never committed or copied into images. |

`docker-compose.studio.yml` (fork-owned) gains a `private_media` volume and an optional
`clamav` service (`--profile scan`).

### Behaviour changes to watch on upstream merges

- `ClientScopeMiddleware` now lets client users reach `studio:file` (signed downloads, which
  check access themselves) and BrightBean's `onboarding:connection_*` pages (onboarding step 8
  sends clients there to connect their social accounts).
- Onboarding creates client portal users itself (no password; they sign in by emailed magic
  link, using BrightBean's `MagicLinkToken`) with the client role presets from Phase 2. Studio
  staff of the same studio are refused.
- `WorkspaceMembership` permission dicts gain `manage_brand` (owner, manager, editor).

### New files

- `apps/projects/`: projects, tasks (checklists, comments, links, dependencies), templates,
  saved filters; list, board, timeline and calendar views; workload; retainer delivery; portal
  Projects page (milestones and progress only).
- `apps/brand/`: brand profile, seven brand stages with client sign-off, brand files; studio
  pages and the portal Brand Hub.
- `apps/client_onboarding/`: onboarding templates per service line, runs, steps, participants;
  studio progress page; guided portal flow; hourly reminder task; completion.
- `apps/studio/files.py`, `scanning.py`, `portal.py`, `forms.py`: private files with signed
  short-lived links, malware scanning adapter (ClamAV or mock), portal sections and emails.
- `static/js/projects-board.js`; new components in `theme/static_src/src/components.css`
  (meter, board, timeline, month grid, swatch).

### Changed test expectations

| Test | Change | Reason |
|---|---|---|
| `apps/about/tests/test_production_settings.py` | The "configured deployment" fixture sets `MALWARE_SCAN_BACKEND = "clamd"`; a case checks the new `about.W008`. | New deploy check: uploads must be scanned in production. |
| `apps/brand/tests/test_brand.py` etc. | New. | Phase 3. |

## 2026-11-19 · Phase 2: clients and roles

### Upstream files changed by hand

| File | Change | Reason |
|---|---|---|
| `config/settings/base.py` | Added `apps.audit` and `apps.clients` to `LOCAL_APPS`; added `apps.studio.middleware.ClientScopeMiddleware` and `apps.audit.context.AuditContextMiddleware` right after `RBACMiddleware`. | Client users stay in the portal (server-side); audit entries know who acted. |
| `config/urls.py` | Includes `apps.clients.urls` (`/clients/`) and `apps.studio.urls` (`/today/`). | New pages. |
| `apps/accounts/views.py` | `dashboard` sends studio staff to Today (3 lines at the top). | The brief's start page. Client-only users never reach it (the middleware sends them to the portal). |
| `.env.example` | `STUDIO_TIME_ZONE`, `STUDIO_COUNTRY`, `BILLING_CURRENCIES`, `STUDIO_ONBOARDING_STALL_DAYS`. | Documented studio defaults. |

No upstream model, migration or permission table was edited. The new permission keys
are added at start-up by `apps.studio.permissions.register()` (into
`BUILTIN_ROLE_PERMISSIONS`, `BUILTIN_ORG_PERMISSIONS` and `ORG_PERMISSION_KEYS`), and are
deliberately **not** added to `PERMISSION_KEYS`, which doubles as the Agent API scope
list: the REST API and MCP stay limited to what BrightBean already exposes to staff.
After an upstream merge, `apps/studio/tests/test_roles.py` fails if a new upstream role
lacks the studio keys.

### Behaviour changes to watch on upstream merges

- A client user (only `client` workspace roles in an organization) who signs in with a
  password is given the portal session a magic link would give, for their last (else
  first) client workspace. BrightBean's portal otherwise only accepts magic-link
  sessions. Code: `apps/studio/middleware.py`.
- Client users get 403 on every studio URL of their own workspace except the approval
  endpoints the portal posts to (`CLIENT_WORKSPACE_VIEWS`), and are redirected to the
  portal from studio-wide pages. A new upstream view needs no change: it is blocked
  unless added to the allow lists.

### New files

- `apps/studio/`: `permissions.py` (keys, role defaults, client role presets),
  `StaffPermissionGrant` model, `middleware.py`, `decorators.py`
  (`studio_staff_required`, `require_studio_permission`), `today.py` and the Today page,
  `demo.py` and `seed_demo`, `services.py`.
- `apps/audit/`: append-only `AuditEvent`, actor middleware, signal handlers for
  approvals, publishing, memberships, roles and grants.
- `apps/clients/`: `ClientProfile`, `Contact`, `ServiceLine`, `Retainer`, health
  signals, client list and client pages.

### Changed test expectations

None. New tests: `apps/studio/tests/test_roles.py`, `test_today.py`,
`test_demo_and_sweep.py` (157 workspace URLs × GET/POST refused for another client's
user and for staff not on that client), `apps/clients/tests/test_clients.py`,
`apps/audit/tests/test_audit.py`.

## 2026-11-19 · Phase 1: design system

### Mechanical changes (reproducible)

`python manage.py apply_design_tokens` (`apps/design_system/codemod.py`) rewrote every
template under `templates/` and `apps/*/templates/` except emails, plus the markup
strings in `apps/client_portal/views_admin.py`, `apps/composer/forms.py`,
`apps/composer/views.py` and `apps/members/views.py`:

- Tailwind palette classes (`orange-*`, `amber-*`, `stone-*`, `gray-*`, status and
  decorative colours, `white`, `black`) to semantic utilities (`bg-surface`,
  `text-ink-muted`, `bg-accent`, `text-danger`, `bg-scrim/50`…).
- `text-xs`…`text-7xl` and arbitrary sizes to the 12/13/14/16/20/24/32/44 scale;
  `rounded-*` to `rounded-control` (6 px) or `rounded-panel` (10 px); pill buttons to 6 px;
  small shadows removed, large ones to `shadow-menu`/`shadow-dialog`; hover lifts and
  `backdrop-blur` removed; durations clamped to 120–200 ms.
- Palette hex, `rgb()` and `white`/`black` keywords in `style` attributes and `<style>`
  blocks to token variables; CSS font sizes and radii to the scales.

After an upstream merge, run the command and review its report; the guard tests in
`apps/design_system/tests/test_guards.py` fail while anything is left.

### Upstream files changed by hand

| File | Change | Reason |
|---|---|---|
| `theme/static_src/src/styles.css` | Rewritten token layer: brown scale, semantic tokens for light and dark, upstream token names kept as aliases, Tailwind palette/sizes/radii/shadows reset to the studio scales, self-hosted fonts; component classes restyled on tokens; imports `components.css`. | The brief's design tokens and dark theme. |
| `templates/base.html` | Wordmark, registry rail (`studio/shell/_rail_nav.html`), top bar with client switcher and command menu, quiet "New" menu, theme choice in the account menu, review banner and "Connect channels" block removed, vendored flatpickr/Chart.js/SortableJS, chart colours read from tokens, main area without the floating card. | App shell from the brief; no CDN. |
| `config/settings/base.py` | Added `apps.design_system`, `apps.studio` and the `shell` context processor; CSP no longer allows `cdn.jsdelivr.net`; OAuth scope text uses `SITE_NAME`. | New apps; strict CSP; branding. |
| `config/urls.py` | Includes `apps.design_system.urls` (`/design-system/`). | Style guide. |
| `apps/api/api.py` | Title from `SITE_NAME`; `docs_decorator` lets only the Swagger page load from the CDN. | Branding; CSP. |
| `apps/approvals/templatetags/approval_extras.py` | Status badge colours are tokens; labels in sentence case. | Status = word + colour, both themes. |
| `apps/organizations/views.py` | Clients without a brand colour get a colour-blind-checked categorical colour instead of orange. | No orange; distinguishable clients. |
| `apps/analytics/services.py`, `apps/api/schemas.py`, `apps/mcp/handlers.py`, `apps/members/services.py`, `apps/oauth_server/metadata.py`, `apps/composer/curated_feeds.py` | "BrightBean" in user-facing strings replaced with `SITE_NAME` or neutral wording. | Branding. |
| `templates/calendar/calendar.html`, `calendar/partials/publish_calendar_shell.html`, `_post_actions_menu.html`, `_no_channels_empty_state.html`, `month_grid.html`, `event_form.html`, `publish_approvals.html` | Display title, one primary action ("New post"), `aria-pressed` view toggle, next-action empty state, labelled icon controls, adjacent-month days readable, event presets from a validated palette, accent/secondary buttons. | Design and WCAG 2.2 AA. |
| `templates/approvals/partials/_approval_row.html`, `_toasts.html` | Secondary row actions, labelled checkboxes; toasts on tokens with `role="status"`/`alert`. | One primary action; both themes. |
| `templates/composer/compose.html`, `create_landing.html`, `categories.html`, `partials/feeds_tab.html` | Sentence-case actions, accent buttons, labelled back button and focusable preview region; BrightBean illustration removed. | Design, accessibility, branding. |
| `templates/client_portal/portal_base.html`, `dashboard.html`, `_client_card.html`, `approval_queue.html`, `magic_link_confirm.html` | Client identity header with a discreet studio mark and the client colour as a detail; tabs; 16 px body; Approve as the one primary action; no lifts or pulses. | Portal brief. |
| `templates/organizations/cross_calendar.html`, `templates/media_library/shared_library.html` | Extend `base.html` instead of the settings layout; display titles. | "All clients" pages are primary destinations. |
| `templates/analytics/_hero_chart.html`, `_post_detail.html`, `_page_header.html` | Token colours; display title. | Both themes. |
| `templates/account/login.html`, `signup.html`, `accept_terms.html`, `templates/oauth2_provider/base.html`, `authorize.html`, `templates/members/accept_invite.html`, `invite_expired.html` | Wordmark instead of the BrightBean logo; green glows removed. | Branding. |
| Account, invitation and notification emails | `{% site_name %}` / `current_site.name` instead of "Brightbean"; brown instead of orange. | Branding. |
| `templates/onboarding/partials/_checklist.html` | Starts collapsed on phones; ring colour from tokens. | It covered the whole phone screen. |
| Page titles across templates | " - Brightbean" / "· BrightBean Studio" to "· {{ SITE_NAME }}". | Branding. |
| `static/favicon/*` | New monogram (Instrument Serif "B" on the accent) and manifest. | Branding. |

Deleted: `templates/partials/_review_banner.html` (Trustpilot card for BrightBean),
`static/img/brightbean-logo.webp`, `static/img/brightbean-studio-logo.webp`.
Not changed on purpose: the Intelligence templates (the add-on is off and unreachable),
internal identifiers (`bb_studio_` keys, `X-Brightbean-Email-Class`, User-Agent strings)
and model choice labels (changing them adds migrations to upstream apps; they move to
sentence case with the translation work).

### New files

- `apps/design_system/`: codemod and `apply_design_tokens` command, guard and contrast
  tests, `{% status %}` tag, page-header/state/status partials, style guide at
  `/design-system/`, designed 403/404/500 pages.
- `apps/studio/`: navigation registry, shell context processor, rail/top bar/client
  switcher/command menu/theme templates.
- `theme/static_src/src/components.css`, `static/js/studio-shell.js`.
- `static/fonts/` (Instrument Serif, Geist; OFL), `static/js/vendor/` (flatpickr 4.6.13,
  Chart.js 4.4.6, SortableJS 1.15.6; MIT, licences included).

### Changed test expectations

| Test | Change | Reason |
|---|---|---|
| `apps/common/tests/test_sidebar_connect_channels.py` | Deleted. | The rail no longer suggests platforms to connect; accounts are connected from the client's settings. `apps/studio/tests/test_shell.py` asserts the block is gone. |
| `apps/common/tests/test_review_banner.py` | Four "banner is shown" tests replaced by one asserting it never renders; dismissal-endpoint tests kept. | The review card is removed. |
| `apps/social_accounts/tests/test_views.py` | Expects "Brown Creative Studio" where it expected "BrightBean" in the account-removal copy. | Branding. |
| `apps/analytics/tests/test_services.py` | Same, in the "calculated by" note. | Branding. |
| `apps/social_accounts/tests/test_youtube_compliance.py` | `test_history_keeps_180_days…` builds its dates on the America/Los_Angeles calendar, as the purge does. | Upstream flake: with UTC dates it failed every day between 00:00 and 08:00 UTC (also on unmodified upstream code). |

## 2026-11-18 · Phase 0: fork and baseline

### Upstream files changed

| File | Change | Reason |
|---|---|---|
| `config/settings/base.py` | Added `apps.about` to `LOCAL_APPS` and `apps.about.context_processors.site_identity` to the context processors; `SIGNUP_MODE` now defaults to `invite`; star-imports `config/settings/studio.py` on its last line. | Fork settings live in their own module. Sign-up must fail closed: upstream's default lets anyone on the internet create an account. |
| `config/settings/production.py` | Raises `ImproperlyConfigured` when `SIGNUP_MODE=open`. | Production must never accept public sign-ups. |
| `config/urls.py` | Includes `apps.about.urls` (`/about/source/`, `/legal/terms/`, `/legal/privacy/`). | AGPL source page and the studio's own legal pages. |
| `apps/accounts/middleware.py` | Added `/legal/` and `/about/` to `TosAcceptanceMiddleware`'s exempt prefixes. | A user asked to accept the terms must be able to read them, and the source page must reach everyone. |
| `templates/base.html` | Includes the sidebar "Source code" link above the organization footer; the signed-out `<main>` became a flex column and includes the public footer. | AGPL-3.0 §13: every user sees a link to the running source. |
| `templates/client_portal/portal_base.html` | Includes the public footer after `<main>`. | Same, for portal users. |
| `templates/client_portal/magic_link_confirm.html`, `templates/client_portal/magic_link_expired.html` | Include the public footer; `<body>` became `flex-col` so it sits under the card. | Same, for clients arriving from a link. |
| `templates/account/accept_terms.html` | Includes the public footer; Terms and Privacy links use `TERMS_URL` / `PRIVACY_URL` instead of brightbean.xyz. | AGPL link; the studio's policies, not BrightBean's. |
| `templates/account/signup.html` | Terms and Privacy links use `TERMS_URL` / `PRIVACY_URL`. | The studio's policies, not BrightBean's. |
| `templates/members/accept_invite.html`, `templates/members/invite_expired.html`, `templates/notifications/unsubscribe.html`, `templates/notifications/unsubscribed.html`, `templates/oauth2_provider/base.html`, `templates/ninja/swagger_cdn.html` | Include the public footer before `</body>`. | These pages render their own `<html>` shell; each must carry the source link. A test (`apps/about/tests/test_pages.py`) fails if a new standalone shell lacks it. |
| `Dockerfile` | `ARG SOURCE_COMMIT` / `ENV SOURCE_COMMIT`, declared after the dependency layers. | The image records the commit it was built from, for the source link. |
| `.env.example` | `SIGNUP_MODE=invite`; added `SENTRY_DSN=` (read by settings but missing from the example); appended a Brown Creative Studio section. | Safe defaults and the new settings. |
| `README.md` | Short fork notice at the top. | Says what this repository is and points to the fork docs. |
| `.pre-commit-config.yaml` | `check-yaml` excludes `docker-compose.studio.yml`. | That file uses Compose's `!reset` tag, which a plain YAML loader rejects; `docker compose config` validates it instead. |

### New files

- `apps/about/`: source page, legal fallback pages, the `site_identity` context
  processor, running-commit resolution, production deploy checks
  (`manage.py check --deploy`), and a post-migrate sync of the
  `django.contrib.sites` record (upstream migration `accounts.0004` names it
  "Brightbean", which allauth puts into email subjects).
- `config/settings/studio.py`: the fork's settings.
- `.dockerignore`: upstream had none, so `COPY . .` baked `.env` (secrets) and
  local uploads into the image.
- `docker-compose.studio.yml`: production overlay. Stops publishing Postgres
  (5432, password `postgres`) and Gunicorn (8000, plain HTTP) on the host, takes
  the database password from `.env`, passes `APP_DOMAIN` to Caddy, adds backups.
- `deploy/deploy.sh`, `deploy/backup/`: deploy script and nightly backup service.
- `docs/fork/`: fork rules, baseline report, deployment guide.

### Changed test expectations

None. All 2,793 upstream tests pass unchanged (`config/settings/test.py` already
pins `SIGNUP_MODE=open` for its own signup tests).
