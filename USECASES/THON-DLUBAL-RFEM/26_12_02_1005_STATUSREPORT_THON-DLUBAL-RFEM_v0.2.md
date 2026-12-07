---
name: STATUSREPORT_THON-DLUBAL-RFEM
description: "Statusreport v0.2: Entscheidungen E1–E4 umgesetzt, RUN3 teilweise (Abgleich DXF↔RF5), Schnee geprüft"
version: 0.2.0
status: IN_PROGRESS
timestamp: "2026-12-02T10:05:00+01:00"
agent_id: UNREGISTERED (Antigravity-Agent, Claude Opus 5.5)
ersetzt: 26_12_01_1750_STATUSREPORT_THON-DLUBAL-RFEM_v0.1.md (bleibt als Historie; §1–§4 dort weiterhin gültig)
bezug: 26_12_02_1005_ARBEITSPLAN_THON-DLUBAL-RFEM_v0.2.md, 26_12_02_1005_ENTSCHEIDUNGEN_E1-E4_THON-DLUBAL-RFEM_v0.1.md
language: de
---
# STATUSREPORT · THON-DLUBAL-RFEM · 2026-12-02 10:05

TL;DR
- E1–E4 erledigt. E1 = Pfettendach auf Stahlrahmen mit Firstzange und Zange als Zugband, aus DXF und RF5 übereinstimmend 🟢 (Bestätigung ID01).
- E2: s_k = 1,00 kN/m² (Norm 2022, HORA). Der GEOTOOL-Wert 1,87 ist ungültig. Die Lastdatei LF3 rechnet bereits mit s = 0,80 kN/m².
- E3: Umfang 280 tragende Bauteile, Anbau Ost (22) ausgeschlossen. Nächster Engpass: RUN5 (COM am RFEM-PC).

Ampel: RUN0 🟢 · RUN1 🟢 · RUN2 🟡 (ohne COM) · RUN3 🟡 · RUN4–RUN10 ⚪

## 1 Neu seit v0.1

| Punkt | Ergebnis | Beleg |
|---|---|---|
| Koordinatensystem DXF ↔ RF5 | identisch, keine Transformation; Median der Achsabstände 0,16 m (194 RF5-Stäbe) | out/e1_match.csv |
| Gut übereinstimmend | Mittelpfetten 0,05/0,08 m, T-M 0,04, T-SW 0,07, T-NO 0,12, Sparren 0,12, Kehlbalken 0,07 m | e1_match.csv |
| Abweichend (RUN3/RUN4) | 7 Wechsel im RF5 ohne Entsprechung im Soll (A3); Fußpfette 2,2 m, Walmschifter 0,74 m, ein T1-Stab 2,8 m; Kopplungen sind virtuell (erwartet) | e1_match.csv |
| Modellhinweis | Fußpfette im RF5 horizontal fest („verankert“) → Kehlbalken gedrückt (A7); zusätzlich Variante mit nachgiebiger oder freier Fußpfette rechnen | Stabmodell_Daten.txt LAG 6 |
| Schnee | Statikdoku Teil B: s_k 1,00, μ 0,8, s 0,80 kN/m²; LF3 rückgerechnet 0,796–0,804 kN/m² | e1_system.json |
| Offen beim Schnee | Schneeüberhang S_e 0,40 kN/m, halbseitiger Schnee als eigener LF, Verwehung am Knick Gaupe, HORA-PDF | Statikdoku B3/B4 |

## 2 Nächste Schritte

1. ID01 bestätigt E1.
2. RUN3 abschließen: Topologie und Klärung der Ausreißer je Stab.
3. RUN4: Korrekturliste (Wechsel entfernen, Laschen A1, Lagervarianten Fußpfette, LF Schnee halbseitig und S_e), dann Gate G1.
4. RUN5 am RFEM-PC: Material EN 338 / EN 10025-2, Korrekturen per COM, Readback.

## 3 Artefakte (SHA-256)

| Datei | SHA-256 |
|---|---|
| _INDEX/26_12_02_1005_ENTSCHEIDUNGEN_E1-E4_THON-DLUBAL-RFEM_v0.1.md | ACE97D480509A24CA82A940E776804FE3C25CE00D0A42D7608164B5E23A8094C |
| _INDEX/26_12_02_1005_ARBEITSPLAN_THON-DLUBAL-RFEM_v0.2.md | 896837CA373956887C0F16E11B8FE9B817B6AF843BA5FF117A3437EF7002E46C |
| _INDEX/pipeline/e1_system.py | 8D8A396FCFDF51357EE402C7E9687CE59CC04C843C353F7EB0CB83EDBF03FF07 |
| _INDEX/pipeline/out/e1_system.json | C088354D4DE2DDB911173EE578994ABDA5289E71A4D3D312CA6B1BB538C161BE |
| _INDEX/pipeline/out/e1_match.csv | 1AE08DF6CACE16FF7C751F19A95973CC5497144DAE89E48514E1D6954C0DC700 |
