# Community 0.2.4 local installer acceptance

Tested October 29, 2026, on this Windows 11 PC (build 26200), at 17:33 EDT.
This was a local build and installation test on an existing Windows account,
not a clean Windows VM, downloaded-file SmartScreen test, or public OAuth approval.

## Results

- 440 automated tests passed with Community user data isolated in a temporary directory.
- Pyflakes, publication checks, dependency consistency, normal/recovery UI smoke,
  staged-bundle checks, and packaged startup/shutdown passed.
- Built portable ZIP and installer for 0.2.4 with the Community Desktop client.
- Installed over Community 0.2.3; verified registered version and separate
  Community install directory, bundled client, and installed smoke test.
- Uninstalled Community; verified executable and registration removal and
  preservation of a user-data marker.
- Reinstalled 0.2.4; repeated installed smoke and user-data preservation checks.
- Scanned the installed directory and verified its executable matches the tested
  staged executable by SHA-256.
- Opened the normal installed app visibly; Windows accessibility inspection
  confirmed `xCAL · v0.2.4`, the account chooser, and Google sign-in controls.
- Preserved the previous workspace/settings/account cache and login files in a
  private local reset archive. All 11 original archived files retained their
  SHA-256 hashes after upgrade/uninstall/reinstall. Active login and team
  selection were reset; browser Google sessions were not reset.

Installer: `installer/Output/xCAL-Community-Setup-0.2.4.exe`

SHA-256: `d234f46c5b98cb45cc2548d52e43990cda483fc3a1bd032a8270c6f86e626f26`

Signature status: **NotSigned**. No release was published or source pushed.
Build metadata identifies local uncommitted changes; this is a local beta candidate.

Private installer logs and machine-specific result JSON are under the Community
user-data directory in `installer-tests/20261029-173313`. The reset archive is
under `reset-backups/20261029-fresh-account`; it includes private login files and
must not be uploaded with bug reports or release artifacts.

## Still requires live evidence

- Successful Google login with the other account, project audience/review status,
  and the absence of maintainer test-user restrictions for the intended audience.
  The local and installed Desktop client configurations identify the
  `xcal-community` project; that does not independently verify Google approval.
- Create/join using a user-chosen separate test folder, named-account invitation,
  and two-device sync/conflict/revocation/recovery behavior.
- Downloaded-installer warnings, another Windows user or clean machine, and
  in-app updating from an actually published release.

To repeat the install/upgrade/uninstall/reinstall test after closing Community:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/test_installer_local.ps1 -Installer installer/Output/xCAL-Community-Setup-0.2.4.exe -Version 0.2.4 -Reinstall
```

This command changes the local Community installation. It preserves Community
user data and does not operate on the original xCAL installation.
