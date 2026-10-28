---
name: markdown-chunking
description: Zerlegt Markdown semantisch an Überschriften und Absätzen, vergibt Hash-IDs und Tags. Nutzen beim Indexieren neuer Notizen.
license: Apache-2.0
---

# Markdown-Chunking

- Trenne an Überschriften (H1-H4), dann an Absätzen (max. ~900 Zeichen).
- Chunk-ID = Quell-ID + SHA1(Text)[:8]; gleicher Text ergibt gleiche ID.
- Referenz-Implementierung: `core/db.py` (`split_md`, `index_folder`).
