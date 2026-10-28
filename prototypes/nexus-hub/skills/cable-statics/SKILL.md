---
name: cable-statics
description: Berechnet Horizontalzug und maximale Seilkraft eines Parabelseils unter Gleichlast mit Gegenprobe. Nutzen für den Golden-Fall; Ergebnis nur nach menschlicher Freigabe als verifiziert werten.
license: Apache-2.0
---

# Seilstatik (Parabelseil)

- H = q·L² / (8·f), V = q·L / 2, Tmax = √(H² + V²).
- Gegenprobe: Tmax = H·√(1 + (4f/L)²).
- Ausgabe immer mit Chunk-Zitat der Formel (Nachweis L1), Gegenprobe (L2) und Freigabe (L3).
- Implementierung: `core/semantic.py` (`cable`, `golden`).
