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

This tested an existing Windows account on build 26300. It did not test a clean
Windows machine, uninstall/reinstall, downloaded-file SmartScreen behavior,
live Google login, or updating from a published GitHub release. Current Google
verification approval remains unconfirmed. Hold public v1 until those release
acceptance requirements are addressed.
