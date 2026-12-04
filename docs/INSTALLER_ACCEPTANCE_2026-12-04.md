# December 4 Community installer candidate

Built from clean source commit `c8e8bba915b3a384da7ab202b74e0370f3b1a5aa`.
Version remains 0.2.4, an unsigned beta candidate toward v1.

- 446 tests passed in 20.65 seconds during the build checks.
- Publication safety, pyflakes, normal/recovery UI smoke, staged-bundle safety,
  and packaged startup/shutdown passed. Source and PR Windows CI also passed.
- Bundled only the separate Community Desktop client from the Community
  user-data root; no user tokens or local databases are included.
- Built the portable ZIP and installer, with SHA-256 sidecars.
- Upgraded this PC's existing 0.2.4 installation with the new candidate.
  Registration, separate installation directory, installed startup/shutdown,
  and a user-data preservation marker passed.
- All 29 preexisting Community data files checked retained their hashes.
  Installer evidence/log files were excluded from that comparison.
- Installed-bundle safety passed; installed and staged executable hashes match.

Installer: `installer/Output/xCAL-Community-Setup-0.2.4.exe`

SHA-256: `37ee462b2a8c95d4a2f6b363649fa08405e13716da9da1737bddfbf889da8676`

Portable: `dist/releases/xCAL-Community-0.2.4-beta-20261204-164143-windows-x64.zip`

Private evidence is under Community user data at
`installer-tests/20261204-114320`. Do not upload private workspace files.

The automated acceptance recorded here tested an existing Windows account on
build 26300. The maintainer subsequently reported a clean-machine pass and
successful access from other email accounts; their test steps and logs are not
in this repository. Uninstall/reinstall, downloaded-file SmartScreen behavior,
and updating from a published GitHub release were not part of this automated
acceptance. Google verification remains pending under the 100-user cap.
