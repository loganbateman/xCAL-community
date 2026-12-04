# Wider beta release review — October 29, 2026

Follow-up: [0.2.4 local installer acceptance](INSTALLER_ACCEPTANCE_0.2.4.md)
records the subsequent fixes, 440-test result, and successful upgrade,
uninstall/reinstall, installed smoke, and fresh-profile UI checks on this PC.
A Community-project Desktop client was found locally; Google approval and a
successful external-account login remain unverified. The review below records
the earlier source snapshot and its wider release gates.

Decision: hold the wider beta announcement until the release gates below have
recorded evidence. The local source checks pass; public Google onboarding and
real-device collaboration are not established by those checks.

Scope: Community only. Reviewed onboarding/authentication, local persistence,
Drive journal/sync, sharing, conflict review, recovery, updates, packaging, CI,
and tester documentation. No production folders, Google accounts, credentials,
permissions, or the original xCAL app were accessed or changed. This is a source
review with automated offscreen UI checks, not a completed interactive UX audit,
penetration test, or clean-machine acceptance test.

## Verified locally

Using this repository's `.venv`:

| Check | Result |
| --- | --- |
| `python -m pytest -q` | 425 passed in 26.56 seconds |
| `python -m pyflakes src scripts tests` | Passed |
| `python scripts/check_publication.py` | Passed |
| `python scripts/smoke_test_ui.py` | Passed |
| `python scripts/smoke_test_ui.py --recovery` | Passed |

Tests use mocked APIs and temporary workspaces. Smoke checks cover isolated
startup, Settings onboarding, recovery restrictions, and clean shutdown; they do
not click through every feature or perform Google sign-in.

The existing 0.2.3 portable archive records source commit
`65bfc7b9203d473187b44a034c86509958e5cf34`, no local changes at build time, and an
unsigned build. Source and installer definitions currently report 0.2.3.
The installer exists locally, but was not installed or executed in this review.

## Findings to address before wider distribution

1. **Finish and prove Community public sign-in.** The working instructions
   explicitly say the separate Community Desktop OAuth registration remains
   outstanding. A packaging pipeline and existing artifacts do not establish
   project ownership, registration, approval, audience settings, or live access.
   Record the dedicated project/client, Drive API enablement, consent branding,
   public homepage/privacy/support links, review status, and a successful login
   from an account outside a maintainer test-user list. Never borrow the original
   xCAL client or tokens. Do not ask teams to create OAuth projects.
   `src/utils/google_drive_client.py:22` requests full Drive access. Google
   classifies this as restricted; folder selection does not narrow the grant.
   Either complete the applicable review for this design or redesign and validate
   narrower access, including existing-team discovery and media browsing.
   [Google scope guidance](https://developers.google.com/workspace/drive/api/guides/api-specific-auth).

2. **Bound and cancel abandoned sign-in.**
   `src/utils/google_drive_client.py:160` calls `run_local_server` without
   `timeout_seconds`; the installed library defaults to an unlimited wait.
   `MainWindow.closeEvent` waits for all child workers, and a thread interruption
   does not interrupt that callback listener. Closing the browser before the
   callback can therefore leave sign-in, the authentication lock, and shutdown
   waiting indefinitely. The onboarding Close button also remains available
   during authentication. Provide bounded/cancellable sign-in, safe dialog
   lifetime handling, and a retry path. Verify browser-close, denied consent,
   dialog-close, and application-close cases with mocks before a live test.
   This is a code-path finding; a real browser hang was not exercised.

3. **Update the vulnerable Requests pin and audit the complete dependency set.**
   Both `requirements.txt:4` and the current virtual environment use Requests
   2.32.3. The upstream advisory lists versions below 2.32.4 as affected by
   CVE-2024-47081, a credential leak involving malicious URLs and `.netrc`.
   Select a currently supported patched version, rerun checks, and rebuild.
   This confirms an affected dependency, not an exploit against this app; the
   updater's URL restrictions reduce its exposure. Also scan transitive and
   bundled dependencies and retain the results with the release.
   [Requests upstream advisory](https://github.com/psf/requests/security/advisories/GHSA-9hjg-9r4m-mvj7).

4. **Handle a conflict that disappears during review.**
   `DriveStore.resolve` raises `ValueError` when a conflict has already been
   resolved. The callback in `src/qt/views/settings_qt.py:981` only catches
   `RuntimeError`. If another sync resolves it while the dialog is open, the
   callback can emit an unhandled error instead of refreshing the comparison.
   Handle the expected stale/deleted-conflict state explicitly and verify it.

5. **Reconcile release claims and acceptance evidence.** The README and quick
   start describe normal Google sign-in, but its actual public availability is
   still an open gate. `docs/PRODUCTION_READINESS.md` contains historical items
   now implemented, including installer work and sharing controls. The changelog
   has several Unreleased sections alongside 0.2.3 release notes. Consolidate the
   actual release contents, current limitations, supported Windows versions,
   privacy link, and support route before announcing. Verify public links rather
   than assuming that local documentation means the pages are published.

## Required acceptance checks on the release candidate

Record date, tester, Windows version, release/commit, artifact SHA-256, steps,
expected/actual result, and an issue link for failures. Use a separate,
user-chosen Community test folder and separate accounts/devices throughout.
No gate below was completed by the automated tests in this review.

| Gate | Required evidence |
| --- | --- |
| Clean Windows installation | Download the actual installer on a standard account without Python/developer files; launch from Start; verify assets, permissions, first login, and no manual client selection. |
| Upgrade and uninstall | Upgrade an older supported Community beta with pending edits and downloaded files; verify preservation. Uninstall/reinstall and confirm the documented data policy. Check Community and original xCAL install/data isolation without using original production data. |
| Public onboarding | Fresh external account signs in, sees Create/Join, creates a team, and restarts into it. Cancel and retry sign-in. Record actual consent/restriction messages. |
| Named-account invitations | Owner invites a second Google account; wrong-account access fails; invited account discovers and opens the correct team. No access-bypassing codes. |
| Roles and revocation | Owner/editor/viewer behavior, editor-sharing policy, revoked access during sync, offline startup, expired/revoked login, retry. Any ownership-transfer feature advertised must be tested separately, including child-file ownership. |
| Account/team isolation | Switch accounts and teams with pending work; leave/rejoin; restart offline. No records, identity, queue, or media from another team appear or upload to the wrong folder. Leaving only disconnects this device; Drive access remains. |
| Independent runs | Save Run 1 baseline, add/edit later runs and notes, navigate, restart, compare, and reopen on device two. Original fields, custom values, and stable part-revision references remain independent and correct. |
| Concurrent changes | Two devices edit different fields and the same field; edit parts and stock; create the same baseline offline; edit versus delete. Verify convergence, visible conflicts, preserved history, and explicit resolution on both devices. |
| Offline durability | Disconnect, save, terminate/restart, reconnect. Repeat around upload acknowledgement and permission loss. Pending work survives and no edits silently overwrite a conflict. Use disposable test data. |
| Recovery | Export with pending work; restore on a clean account/device into a separate offline copy; verify records, queued edits, downloaded media, and credential exclusion. Corrupt/incomplete ZIP is rejected. Document how a tester requests help returning recovered work to a live team. |
| Updates | Test the exact published candidate via the in-app updater from an older build; GitHub asset name/digest must be accepted, interruption/hash failure must be safe, and installation must preserve data. Verify actual publisher-signature status. |
| Real UI and media | Keyboard-only use; 100/150/200% scaling; narrow and maximized windows; long names; empty/offline states; unsaved navigation. Exercise supported telemetry imports and optional Race Studio tools; videos download only on request. |
| Scale/network failures | A journal exceeding one 1,000-file page, substantial inventory/session history, slow network, timeouts, rate limits, malformed journal input, and close during transfers. Measure responsiveness and verify retained local work plus actionable errors. |

For an explicitly unsigned invited beta, lack of publisher signing can be a
disclosed limitation after the exact installer has been tested. It must not be
described as signed or trusted by Windows. Publisher signing and verification
remain required for the broader production trust plan. A GitHub checksum verifies
bytes against release metadata, not the Windows publisher.

## Improvements I would prioritize

| Priority | Improvement | Reason / current evidence |
| --- | --- | --- |
| Before wider beta | Replace raw JSON conflict review with readable record/run names, field differences, authors, times, and clear preservation/deletion choices. | Current dialog prints `current` and `other_edit` JSON and chooses a whole version. Testers must be able to make a safe decision. |
| Before wider beta | Add opt-in, redacted diagnostic export and a concise bug-report template. | File logging currently requires `XCAL_DEBUG`; workers surface exception strings. An unsigned desktop beta needs a useful support path without collecting tokens or private team records. |
| Before wider beta | Make saved-locally, waiting-to-sync, conflict, and synced states unambiguous during the acceptance walkthrough. | Queue/status infrastructure exists; validate that testers understand local durability versus successful sharing, especially when permissions fail. |
| Next | Give recovery a documented, reviewed path back to a live team. | Current restore intentionally opens an offline copy; there is no automatic live-team merge workflow. Avoid leaving testers with recovered work they cannot safely reconcile. |
| Next | Add explicit retry/backoff and bounded cancellation to Drive operations; profile journal indexing/replay before optimizing. | Transport lists the journal on each refreshed index and replays history locally; its `.execute()` calls do not request explicit retries. Outer periodic retries exist but do not establish good rate-limit or scale behavior. |
| Next | Strengthen release reproducibility and CI parity. | Runtime top-level pins exist, but transitive/build-tool versions are not locked. CI lints `src scripts` while local release checks also lint `tests`. Record dependency/build manifests and candidate checks. |
| Next | Add a release artifact data scan shared by installer and ZIP packaging. | Publication checks inspect repository files; ZIP packaging adds filename/suffix exclusions, while the installer copies the build tree. Neither substitutes for inspecting the exact distributed artifact for user state. |
| Next | Evaluate Windows-protected token storage. | Atomic file replacement protects write integrity, but tokens remain local files protected by OS permissions rather than a credential vault. |

Keep the review focused on reliability and onboarding before adding more
features. Current safeguards worth preserving include durable local saves before
network work, explicit setup/stock conflicts, stable revision identities,
isolated team workspaces, validated offline restore, and release-digest checking.

## Release sign-off

- [ ] Findings above are resolved or have an explicit, appropriate beta limitation.
- [ ] Separate Community OAuth registration/public onboarding is evidenced.
- [ ] Two-account/two-device collaboration and recovery checks pass.
- [ ] Exact candidate installer, upgrade, and updater checks pass on clean Windows.
- [ ] Tests, lint, both smoke checks, publication and dependency checks pass on the candidate commit.
- [ ] Release notes, privacy/support links, known issues, checksums, and signing status agree.
- [ ] Release evidence identifies the exact commit and artifacts; no original-team data or credentials are included.
