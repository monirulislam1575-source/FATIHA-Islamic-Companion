# FATIHA v0.6 — Fadilat

This update adds a dedicated, source-grounded Bengali virtue/benefit section to each dua and amal entry.

## Safety and preservation
- Preserve v0.5 content, audio playback controls, and Qibla features.
- Only include virtues explicitly supported by Qur'an or authentic hadith.
- Distinguish a specific narrated reward from general spiritual meaning; do not invent counts or guarantees.
- If no specific virtue is established, state that no separate specific virtue is established in the cited text.

## Implementation sequence
1. Inspect the v0.5 database schema and dua/amal detail UI from the CI source-context artifact.
2. Add a backward-compatible `fadilat_bn` field or equivalent without overwriting existing user data.
3. Display the Fadilat section in the dua/amal detail view.
4. Validate source references and run Flutter analyze, tests, and Android debug build.
