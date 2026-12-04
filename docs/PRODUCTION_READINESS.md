# Community release readiness

## December 4 v1 preparation

December 4 follow-up: rebuilt and installed the clean `c8e8bba` candidate.
All 446 build tests and packaged checks passed; 29 existing Community data files
retained their hashes after the local upgrade. See
[installer acceptance](INSTALLER_ACCEPTANCE_2026-12-04.md). This supersedes the
older artifact status below. The maintainer subsequently reported clean-machine
acceptance and successful access by other email accounts. Google verification
remains pending under the 100-user cap; the user-reported checks have no logs in
this repository.

Work continues on `release/v1-readiness`. The user reports successful Google
sign-in and team Drive use. December 1 inspection confirmed a connected demo
team with owner/editor permissions, and the dedicated recording subfolder
received two real catalog events. Google verification approval and clean-machine
release acceptance still need evidence before the final v1 release.

Validation after dependency updates: 444 tests passed in 9.97 seconds with
`QT_QPA_PLATFORM=offscreen`, followed by two passing targeted regression tests
for stale network callbacks. Pyflakes, normal/recovery smoke, publication safety,
and dependency consistency passed. `pip-audit -r requirements.txt` reported no
known vulnerabilities. One native Qt suite run stalled at the sign-in cancellation
test; headless execution completed. Native UI test timing still needs investigation.

Follow-up: the Windows runner reproduced the cancellation test timeout even in
isolation (445 other tests passed). The regression now runs a normal Qt event
loop instead of polling with QTest.qWait, in a fresh subprocess with a 45-second
limit. The complete local suite passed with 446 tests in 10.97 seconds. The
assertion still exercises real worker cancellation and dialog shutdown. CI has
per-test and job timeouts and was rerun after this test-harness change.

Fixed a stale network callback failure caused by a local QTimer import shadowing
the module import. A restored network now schedules rechecking safely when the
previous connection result arrives; an offline result does not turn status green.

Local save profiling found that each append decoded every event to find record
parents. A SQLite expression index now restricts that query to the selected
collection and key. Existing databases acquire the index automatically. A
regression test covers legacy schema migration, concurrent branch heads,
collection/key isolation, and reopening the database.

| Synthetic history | Before median append | After median append |
| --- | --- | --- |
| 100 events | 0.791 ms | 0.457 ms |
| 1,000 events | 6.963 ms | 0.505 ms |
| 10,000 events | 81.697 ms | 0.916 ms |

Reproduce with `python scripts/benchmark_catalog.py`. Each case has 100 record
identities and 2 KB notes, using 20 rollback samples. These timings measure local
append work with warm caches and exclude durable commit, UI rendering and network
latency. They do not measure whole-app speed. Initial index creation has a one-time
cost. Long histories for a single record still grow with that record's history.

Further efficiency findings from source review: Drive sync lists the full journal
and replays history on each pull, including an unchanged pull. Rebuild computes
ancestor sets and remains a scaling concern for long histories. Any incremental
replay change needs dedicated convergence and recovery validation. No network
latency or large-team end-to-end benchmark was performed in this pass.

The runtime dependency audit flagged Pillow 10.4.0 and python-dotenv 1.0.1.
Requirements now pin Pillow 13.0.0 and python-dotenv 1.2.2. CI audits runtime
requirements and runs on release branches. The old packaged installer still
contains its previous dependencies and must be rebuilt before distribution.

The source version stays at the local 0.2.4 candidate during v1 preparation.
The next release steps are final review of accumulated beta changes, a clean
candidate build, installer/upgrade acceptance, and current Google review evidence.

## December 1 historical assessment

Updated December 1, 2026. **Hold wider release.** Community is an implemented
Windows beta with a local 0.2.4 candidate. Public Google onboarding and real
multi-account collaboration still require evidence. This status supersedes the
historical plan retained below.

## Repository and history

- `origin/main` was fetched on December 1 and remains at `65bfc7b` (tag `v0.2.3`,
  October 26). No remote changes needed merging. Existing local work was preserved.
- Source and installer definitions report 0.2.4. Its authentication, packaging,
  and UI changes are uncommitted; there is no 0.2.4 tag in the fetched repository.
- The October 29 installer and portable ZIP exist locally. Their build metadata
  identifies uncommitted source; they are not a build of today's additional fixes.
- This report uses Git history and repository handoffs/reviews. It does not
  establish the contents of past conversations outside those records.

Historical evidence:
[October 13 handoff](COMMUNITY_BETA_HANDOFF.md),
[October 29 release review](BETA_RELEASE_REVIEW.md),
[0.2.4 local installer acceptance](INSTALLER_ACCEPTANCE_0.2.4.md).
These dated records are not current release sign-off.

## Implemented

- Separate Community installation, credentials, account/team workspaces, local
  SQLite catalog, and team-owned immutable Google Drive journal. The original
  team app retains Supabase; no production data migration is planned.
- Create/Join onboarding, named-account Drive invitations, role/capability-based
  sharing controls, team switching guards, and member visibility.
- Durable local saves, queued sync, explicit conflicts, stable part revision
  identities, deterministic baselines, inventory, and maintenance/session types.
- Original kart setup fields, additional fields by section, Run 1 baseline,
  independent later runs and notes, comparison colors, and responsive layouts.
- Atomic settings/token writes, validated offline backup/restore, on-demand media,
  and GitHub release-digest validation before launching an update.
- Installer and portable packaging, staged-bundle safety checks, and bounded,
  cancellable browser sign-in. A separate Community client was identified in the
  October 29 acceptance record; Google audience/approval is still unverified.

## Changes in this readiness pass

- Conflict review catches an already-resolved conflict and refreshes a stale
  record comparison. It retains a resolution received through sync and requires
  a new confirmation before applying a refreshed comparison.
- Regression checks exercise two/three mocked-journal devices, stale resolution,
  independent record changes during review, and declined confirmation.
- CI now lints `tests` as well as `src scripts`, and runs `pip check`.
- Tests flush deferred Qt object deletion between cases to improve UI isolation.
- README, quick start, and 0.2.4 release notes distinguish the local candidate
  from published versions and state the remaining validation gates.

## Release gates, in order

December 1 local validation: **443 tests passed in 11.37 seconds**, with
`QT_QPA_PLATFORM=offscreen`. Pyflakes (`src scripts tests`), publication safety,
`pip check`, and staged-bundle checks with required OAuth configuration passed.
Normal/recovery source smoke checks also passed during this review. Tests and
smoke use isolated data and mocks; they do not establish live Google access.
The existing installer hash matches the October acceptance record and its
Authenticode status remains `NotSigned`. No new installer was built in this pass.

| Gate | Current evidence | Completion needed |
| --- | --- | --- |
| Dedicated public Google sign-in | Community client identified locally; cancellation/timeout covered by mocks | Record Community project ownership, Drive API, audience/review status, public homepage/privacy/support links, and fresh external-account login without a maintainer test-user list. Teams must never create OAuth clients. |
| Real team lifecycle | Mocked API and journal coverage | Use a user-chosen separate Community test folder and second account/device. Prove create/join, named-account invitation, wrong-account rejection, editor/viewer behavior, revocation, and account/team isolation with pending work. |
| Collaboration and durability | Local durable catalog and merge/recovery tests | Exercise independent runs, concurrent same/different-field edits, edit/delete, stock and baseline conflicts, offline restart, interrupted sync, and clean-device restore. Preserve both conflicting edits. |
| Exact release artifacts | October 29 local upgrade/uninstall/reinstall and installed smoke passed on this Windows 11 PC | Rebuild after source fixes. Test on a clean standard Windows account/machine without Python, display scaling, downloaded-file warnings, data preservation, and update from a published older release. Record commit and artifact SHA-256. |
| Dependencies and build evidence | Requests pin updated; installed dependency consistency passes | Audit direct/transitive and bundled dependencies; retain results and dependency/build manifests. `pip check` does not check vulnerabilities. |
| Release information and trust | Versioned notes, installer checksums, digest-checked updater | Verify public privacy/support/homepage links, supported Windows versions, known issues, and exact published update assets. Current installer is unsigned. Broader production publisher signing remains open. |
| Candidate checks and CI | Source checks are run locally; prior installer acceptance is separate | Run the full checks below on the final candidate, then verify CI on its clean committed checkout. No December source changes have been pushed or published. |

For an invited unsigned beta, signing may be a disclosed limitation after the exact
artifact is tested. This does not complete public onboarding, collaboration, or
broader production trust gates. Raw JSON conflict previews and redacted support
diagnostics remain product improvements identified in the October release review.

Use the Community `.venv` for `python -m pytest -q`,
`python -m pyflakes src scripts tests`, `python -m pip check`,
`python scripts/check_publication.py`, and both normal/recovery invocations of
`python scripts/smoke_test_ui.py`. Headless runners set `QT_QPA_PLATFORM=offscreen`.
Before any public commit or build, publication checks must pass. Use only the
dedicated Community Desktop client stored outside the checkout.

For each live gate record date, tester, Windows version, candidate commit, artifact
hash, steps, expected/actual result, and failures. Never attach login files, reset
archives, or private team records to public reports.

---

## Historical October production-readiness plan

The following unchecked items describe the older review. Use the current status
and gates above; several installer, sharing, and authentication tasks below have
since been implemented and still await the stated live acceptance evidence.

October 23: see [0.2.1 release notes](RELEASE_0.2.1.md) for the current installer,
beta updater and UI changes. The historical review below retains the wider
production acceptance gates. Shipping an unsigned invited beta does not mark
real-machine or approval gates complete.

Reviewed October 19, 2026. This is a source review and release plan, not a claim
that OAuth verification, packaging, or live multi-user validation is complete.
Keep production work isolated from the original xCAL app and its credentials.

## Changes completed in this review

- [x] Replace the corrupted window-title dash with an ASCII separator.
- [x] Remove unused Settings configuration-reading/status helpers left by the redesign.
- [x] Normalize the injected Desktop OAuth client's packaged filename to
  `resources/oauth-client.json`, matching `config._default_oauth_client_file`.
  A real packaged sign-in still needs validation.
- [x] Correct README first-launch instructions and document `--preview-local`.

## P0: block public release until resolved

October 22 collaboration update: stable part revision IDs, preserved concurrent
source/merged revisions, deterministic baseline identities, explicit legacy
baseline consolidation and live-capability-based sharing controls are implemented
and regression-tested locally. Shared inventory persistence now lives outside the
Parts view. See [team collaboration](TEAM_COLLABORATION.md) for semantics and live
checks. The release gates below remain open until real-machine evidence exists.

Progress on update/recovery work (October 19): team-document update metadata and
executable chunks have been removed. The updater requires an official GitHub
release digest and rechecks bytes before launch. Atomic token, identity and
settings replacement plus versioned, validated offline recovery are implemented.
See [update security](UPDATE_SECURITY.md) and [backup/recovery](BACKUP_AND_RECOVERY.md).
The broader release gates below still require real-machine and multi-user evidence.

1. [ ] **Establish a trusted update channel.** `src/utils/updater.py` reads
   Previously accepted `app_update` and executable chunks from team-editable app
   documents; that route is now removed and mandatory GitHub digest verification
   has tests for forged metadata, wrong hashes and partial downloads. Finish
   Windows publisher signing/verification once the signing identity is approved.
   Passing a checksum alone is not Windows publisher trust.
2. [ ] **Complete public sign-in readiness.** Confirm the production Community
   client, authorized website ownership, accurate public policies, and Google
   review status. `utils/google_drive_client.py` currently requests full Drive
   scope. Evaluate narrower access against existing-folder/media browsing before
   changing scopes; do not assume selecting a folder limits the OAuth grant.
   Capture actual consent plus live save/sync behavior for the verification demo.
3. [ ] **Validate team lifecycle with real separate accounts.** Exercise owner,
   editor, viewer, revoked access, existing-team folders, failed creation, retries,
   invitations, offline startup, leave and rejoin. Leave currently disconnects
   this device and preserves Drive permissions; document this distinction and
   decide whether actual membership removal is required. Verify no cross-team
   workspace exposure, no lost pending edits, and correct attribution.
4. [ ] **Validate distributed identity safeguards live.** Stable part revision
   IDs and setup references, deterministic new baseline IDs and explicit legacy
   duplicate consolidation now have regression coverage. Validate on two real
   devices, including old numeric-only references and offline fallback queues,
   before relying on them as durable historical references in a public release.
5. [ ] **Validate recovery and durability.** Test crash/restart during catalog
   initialization, upload, conflict resolution and config/token persistence;
   permission loss mid-sync; and export/restore on a clean machine. A documented,
   tested restore UI now creates a separate offline recovery copy. Atomic
   token/identity/settings replacement has interruption tests. Review Windows
   credential storage and log redaction; validate real filesystem/power-loss
   behavior and define an explicit live-team merge workflow for recovered edits.
6. [ ] **Build and test the actual distributable.** Use the Community OAuth client
   outside the checkout, run publication checks, then test the artifact on a
   clean Windows account without Python or developer files. Confirm arbitrary
   downloaded client filenames work, assets load, first login works and a real
   editor can sync. Add a signed installer, uninstall/upgrade tests, and a trusted
   update release. Current `build.ps1` produces a portable directory.

## P1: product and reliability work

- [ ] Hide developer OAuth file selection in normal release mode; provide a
  clear maintainer-only recovery path when a packaged client is missing.
- [ ] Show invitation controls according to verified owner/share capabilities,
  rather than merely the presence of a team profile. Provide member visibility,
  actionable permission errors and clear ownership semantics.
- [ ] Disable conflicting actions during sign-in, invitation and connection
  jobs; deduplicate repeated requests. Audit modal closure while a worker writes.
- [ ] Replace raw exception text with useful user messages and retain redacted
  diagnostics. Make conflict review show fields, authors and choices clearly.
- [ ] Test full journal pagination, large inventories, multi-year sessions,
  rate limits and network timeouts. Add retry/backoff where needed. Profile
  `DriveJournal._index` before adopting incremental cursors or compaction.
- [ ] Test keyboard navigation, 100/150/200% display scaling, long names,
  empty states and offline behavior. Audit source text for other encoding damage.
- [ ] Verify Race Studio versions, optional AiM SDK licensing and behavior when
  optional tools are unavailable; publish supported Windows/Python versions.
- [ ] Add dependency vulnerability review and a reproducible build toolchain.
  The recorded walkthrough's video tooling is local tooling, not an app runtime
  requirement. Keep recordings and credentials out of the public repository.

## Structure review and incremental cleanup order

Current responsibilities:

| Location | Responsibility | Next cleanup |
| --- | --- | --- |
| `qt/views/settings_qt.py` | UI plus team/config/export workflows | Extract connection and workspace lifecycle services; keep dialogs in Qt |
| `qt/views/setup_builder_qt.py` | Setup editor, pickers, runs, history | Extract reusable picker/history dialogs, then run-editing logic |
| `qt/views/parts_qt.py` | Inventory UI, forms, persistence helpers | Move shared inventory persistence into a service; picker currently imports a private helper from this view |
| `database/client.py` | Model API over the compatibility store | Keep public API stable while separating model-specific operations |
| `database/drive_store.py` | Local durable events, merge/conflicts | Keep merge rules independently testable and schema-versioned |
| `database/drive_transport.py` | Drive event I/O | Separate cancellation interface from its current Qt worker import |
| `offline_store.py` | Offline media/inventory queues and caches | Split queue persistence, cache access and transfer orchestration |
| `utils/team_membership.py` | Team profiles and Drive permissions | Centralize lifecycle invariants here rather than only in UI guards |
| `utils/google_drive_client.py` | Auth, identity and Drive operations | Separate credential management from Drive browsing/transfers |

The largest views are roughly 2,400 lines (setup builder) and 1,900 lines
(parts); offline storage is roughly 1,500 lines. Split these in focused changes
with existing behavior tests, not one broad rename/move. Preserve durable local
saves before network work and independent per-run values throughout.

Suggested sequence: trusted updater; credential/config persistence; lifecycle
services; shared inventory service; reusable dialogs; distributed revision
identity; packaging; multi-user beta; release candidate.

## Release gate

- [ ] `python -m pytest -q` passes in the Community environment.
- [ ] `python -m pyflakes src scripts tests` passes.
- [ ] `python scripts/smoke_test_ui.py` passes with isolated data/mocked network.
- [ ] `python scripts/check_publication.py` passes before commit/build.
- [ ] CI runs checks on a clean checkout including all new beta files.
- [ ] Packaged smoke and real two-account sync/recovery tests are recorded.
- [ ] Version, changelog, support contact, privacy policy and release notes agree.
- [ ] All P0 items have explicit evidence; no unresolved data-loss or update-trust issue.

Cloud verification status and external policy compliance were not independently
verified in this code review. Passing unit tests is not a substitute for these
release gates.
