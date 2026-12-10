# skill-releases

Versionierte Skill-Stände als eigene Ordner. Bestehende `skills/<name>/SKILL.md` bleiben unverändert (R1: nichts überschreiben).
ZIP = `SKILL.md` + zugehöriger Code + `MANIFEST.sha256`, deterministisch gebaut mit `tools/build_skill_zip.py`.
Status: BETA, keine Produktionsfreigabe ohne ID01.
