# FATIHA v0.5 — Work branch

Branch: `v0.5-daily-adhkar`
Base: `main` (v0.4 preserved)

## Repository inspection
The repository currently contains the v0.4 ZIP packages and a GitHub Actions workflow, but the Flutter source tree (`fatiha_android/`) is not present as tracked files on the default branch. The uploaded v0.4 source ZIP contains that Flutter project.

## Next implementation steps
1. Add the Flutter source tree from the v0.4 source package to this branch.
2. Upgrade SQLite schema from version 2 to version 3 with an idempotent starter-content migration.
3. Add source-referenced daily adhkar without deleting existing user data.
4. Run Flutter analyze, tests, and Android debug build through GitHub Actions.

## Status
A separate work branch has been created. No app source files have been changed yet, and no APK has been built.
