"""Bind the parts of a claim to its cited source: value, unit, quantity, comparator, negation, modality.

Deterministic word rules (German, some English). They detect contradictions and flag what they cannot
decide; they do NOT prove that a source supports a claim. Three outcomes:
  hard codes  G7 unit, G8 value bound to another quantity, G9 comparator/negation, G10 modality,
              G11 symbol not in source                                   -> BLOCK
  review codes R1 term not in source, R2 value binding unclear, R3 condition not in source,
              R4 qualifier (ohne, nur, ...) omitted
                                                                         -> REVIEW_REQUIRED
  warnings    W1 the source states a condition that the claim omits      -> notice only, run continues (ID01 2026-12-27)
Out of scope: role swaps without numbers ("A bears on B"), unit conversion except MPa = N/mm2 and
kPa = kN/m2, spelled-out numbers (reported as R1).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .common import normalize
from .semantic import RE_SYMBOL

_UNITS = ("N/mm²", "N/mm2", "kN/mm²", "kN/mm2", "MN/m²", "MN/m2", "kN/m³", "kN/m3", "kN/m²", "kN/m2", "kN/m", "kNm", "kN",
          "MNm", "MN", "Nmm", "Nm", "N", "GPa", "MPa", "kPa", "Pa", "kg/m³", "kg/m3", "kg/m²", "kg/m2", "kg", "g",
          "t", "W/(m²K)", "W/(m²·K)", "W/(mK)", "mm²", "mm2", "mm³", "mm3", "mm⁴", "mm4", "cm²", "cm2",
          "cm³", "cm3", "cm⁴", "cm4", "m²", "m2", "m³", "m3", "mm", "cm", "dm", "km", "m", "°C", "°", "K",
          "‰", "%", "dB", "Hz", "min", "h", "s", "d", "a", "Tage", "Tagen", "Jahre", "Jahren", "Stunden", "Minuten")
_ALT = "|".join(re.escape(u) for u in sorted(_UNITS, key=len, reverse=True))
RE_QTY = re.compile(rf"(?<![\w.,])(?P<v>(?<![\w)])[-−]?\d+(?:[.,]\d+)?)\s*(?P<u>{_ALT})?(?![\w²³⁴/])(?!\.\d)")
RE_REF = re.compile(
    r"\b(?P<cls>Nutzungsklassen?|NKL|service class|Klassen?|class)\s+(?P<c>\d+)\b"
    r"|\b(?:Tab(?:elle|\.|le)|Abschnitt|Section|Kapitel|Gleichung|Gl\.?|Eq\.?|Bild|Figure|Abb\.?|Anhang|Annex|Punkt|"
    r"ANMERKUNG|NOTE)\s*(?P<r>\(?(?:[A-Z]\.)?\d+(?:\.\d+)*[a-z]?\)?)|§+\s*(?P<p>\d+(?:\.\d+)*)"
    r"|(?:siehe|nach|gemäß|see|to)\s+(?P<s>\d+(?:\.\d+)+)(?:\s*\(\d+\))?(?!\s*(?:mm|cm|m|kN|%)\b)"
    r"|(?P<m>(?<![\w.])\d+(?:\.\d+){2,})|(?P<e>\(\d+(?:\.\d+)?[a-z]?\))(?=\s|$|P\b|[.,;:])", re.I)
RE_ABBR = re.compile(r"\b(z\. ?B|d\. ?h|i\. ?d\. ?R|u\. ?a|bzw|ca|Nr|Abs|Gl|Abb|Tab|max|min|vgl|ggf|inkl|zul|Eq)\.", re.I)
RE_SENT = re.compile(r"(?<=[.!?])\s+(?=[^\Wa-z]|\()|;\s*")
RE_COMMA = re.compile(r",(?!\d)\s*|:\s+")
RE_COND = re.compile(r"^(?:und |oder )?(sofern|wenn|falls|soweit|solange|außer|ausgenommen|es sei denn|if|unless|provided|except)\b", re.I)
RE_JOIN = re.compile(r",(?!\d)\s*|:\s+|\s+(?:und|sowie|oder|and|or)\s+")
RE_NEG = re.compile(r"\b(nicht|kein\w*|nie|niemals|keinesfalls|not|no|never|cannot|unzulässig\w*|unzulaessig\w*|verboten\w*|untersagt\w*)\b", re.I)
_N = r"(?=\s+[-−]?\d)"
CMP = [  # (relation, lexical bound?, pattern); earlier entries win on overlap
    ("GE", True, r"oder\s+mehr|und\s+mehr|or more|≥|>=|größer\s+(?:oder\s+)?gleich|mindest\w*|wenigstens|minimal\w*|at least|ab" + _N),
    ("LE", True, r"oder\s+weniger|or less|≤|<=|kleiner\s+(?:oder\s+)?gleich|höchst\w*|maximal\w*|at most|bis\s+zu|bis" + _N),
    ("GT", False, r">|größer\w*|mehr\s+als|über" + _N + r"|oberhalb|überschr[ei]+t\w*|übersteig\w*|höher\w*|(?:länger|dicker|breiter|tiefer|schwerer|stärker|später)\s+als|exceed\w*|greater|larger|more than"),
    ("LT", False, r"<|kleiner\w*|weniger\s+als|geringer\w*|niedriger\w*|(?:kürzer|dünner|schmaler|schmäler|leichter|früher)\s+als|unter" + _N + r"|unterhalb|unterschr[ei]+t\w*|less than|smaller|below"),
]
RE_CMP = [(rel, bound, re.compile(rf"(?<!\w)(?:{rx})", re.I)) for rel, bound, rx in CMP]
RE_RANGE = re.compile(r"\b(?:zwischen|between)\s+[-−]?\d|\b(?:von|from)\s+[-−]?\d[^,;]*?\b(?:bis|to)\s+[-−]?\d", re.I)
FLIP = {"GT": "LE", "LE": "GT", "LT": "GE", "GE": "LT", "EQ": "NE"}
RE_EXEMPT = re.compile(r"\b(muss|müssen|braucht|brauchen|need|needs)\b[^,;]*?\b(nicht|kein\w*|not)\b", re.I)
RE_MODAL = [
    ("REQ", re.compile(r"\b(muss|müssen|shall|must|hat\s.*\bzu|(?:ist|sind)\s.*\bzu\s+\w+en|unzulässig\w*|verboten\w*|untersagt\w*)\b", re.I)),
    ("REC", re.compile(r"\b(soll|sollen|sollte|sollten|should|empfohlen)\b", re.I)),
    ("PERM", re.compile(r"\b(darf|dürfen|may|kann|können|can|zulässig\w*|erlaubt\w*)\b", re.I)),
]
SYNONYM = {"bsh": "brettschichtholz", "bsp": "brettsperrholz", "clt": "brettsperrholz", "vh": "vollholz", "glulam": "brettschichtholz"}
NEUTRAL = set("""der die das des dem den ein eine eines einem einen einer und oder sowie als auch mit von vom zu zum zur für bei
beim im in ins an am auf aus durch um je pro sein sich es er sie dies diese dieser dieses
dabei hier wird werden wurde ist sind sei war hat haben beträgt betragen gilt gelten liegt liegen anzusetzen angesetzt ansetzen
anzunehmen angenommen verwendet verwenden verwendung bestimmt bestimmen ermittelt ermitteln erforderlich wert werte wertes werten
muss müssen darf dürfen soll sollen sollte sollten kann können zulässig unzulässig erlaubt verboten untersagt empfohlen braucht
brauchen nicht nie niemals keinesfalls mehr weniger gleich größer kleiner höher geringer niedriger größe
siehe gemäß laut mm cm kn mpa the of a an is are for with to in at by be and or shall must should may can than value values
equal equals see according taken used""".split())
QUALIFIER = {"ohn", "ohne", "nur", "ausschliesslich", "lediglich", "erst", "only", "without"}   # dropping one changes the meaning
RE_WORD = re.compile(r"[^\W\d_](?:[\w-]*\w)?")


@dataclass
class Quantity:
    value: float
    unit: str | None
    rel: str                                    # EQ NE LT LE GT GE RANGE NOT_RANGE
    labels: set[str]
    sentence: int


@dataclass
class Unit:                                     # one sentence without its conditions, or one condition
    text: str
    cond: bool
    stems: set[str]
    rel: str
    neg: bool
    modal: str | None


@dataclass
class Parsed:
    quantities: list[Quantity] = field(default_factory=list)
    units: list[Unit] = field(default_factory=list)
    stems: set[str] = field(default_factory=set)
    symbols: set[str] = field(default_factory=set)
    refs: set[tuple[str, str]] = field(default_factory=set)


def _fold(word: str) -> str:
    return word.lower().translate(str.maketrans({"ä": "a", "ö": "o", "ü": "u", "ß": "ss"}))


def stem(word: str) -> str:
    w = SYNONYM.get(word.lower(), word)
    w = _fold(w)
    for suffix in ("ern", "em", "en", "er", "es", "e", "n", "s"):
        if w.endswith(suffix) and len(w) - len(suffix) >= 4:
            return w[: -len(suffix)]
    return w


def _symbol(raw: str) -> str:
    return "sym:" + re.sub(r"[_,]", "", raw).lower()


def _drop_comparators(text: str) -> str:
    """Remove comparator and negation words; compounds such as "Mindestdicke" stay as terms."""
    for _, _, rx in RE_CMP:
        text = rx.sub(lambda m: m[0] if re.match(r"(mindest|höchst|maximal|minimal)(?!ens\b|e?[nrsm]?\b)", m[0], re.I) else " ", text)
    return RE_NEG.sub(" ", text)


def _labels(text: str) -> set[str]:
    """Content words (stemmed) and symbols; function words, comparators and negations are dropped."""
    out = {_symbol(s) for s in RE_SYMBOL.findall(text)}
    for w in RE_WORD.findall(_drop_comparators(RE_SYMBOL.sub(" ", text))):
        if w.lower() not in NEUTRAL and (len(w) > 1 or w.isupper()):
            out.add(stem(w))
    return out


def _unit(raw: str | None) -> str | None:
    if raw is None:
        return None
    u = raw.replace("mm2", "mm²").replace("mm3", "mm³").replace("mm4", "mm⁴")
    u = re.sub(r"m2\b", "m²", re.sub(r"m3\b", "m³", re.sub(r"m4\b", "m⁴", u)))
    return {"MPa": "N/mm²", "MN/m²": "N/mm²", "kPa": "kN/m²", "Tagen": "Tage", "Jahren": "Jahre"}.get(u, u)


def _value(raw: str) -> float:
    return float(raw.replace("−", "-").replace(",", "."))


def relation(text: str, start: int, end: int, left: int = 0, right: int | None = None) -> str:
    """Comparator that governs text[start:end]: nearest before (after `left`), else nearest behind."""
    right = len(text) if right is None else right
    if RE_RANGE.search(text):
        return "RANGE" if len(RE_NEG.findall(text)) % 2 == 0 else "NOT_RANGE"
    before, behind = [], []
    for rank, (rel, _, rx) in enumerate(RE_CMP):
        for m in rx.finditer(text):
            if left <= m.start() and m.end() <= start:
                before.append((-m.end(), rank, rel))
            elif end <= m.start() < right:
                behind.append((m.start(), rank, rel))
    rel = min(before)[2] if before else min(behind)[2] if behind else "EQ"
    if len(RE_NEG.findall(text)) % 2 and not RE_EXEMPT.search(text):
        rel = FLIP.get(rel, rel)
    return rel


def modal_class(text: str) -> str | None:
    if RE_EXEMPT.search(text):
        return "EXEMPT"
    for name, rx in RE_MODAL:
        if rx.search(text):
            bound = any(b and rx2.search(text) for _, b, rx2 in RE_CMP)
            return "REQ" if name == "PERM" and (bound or RE_NEG.search(text)) else name
    return None


def _make_unit(text: str, cond: bool) -> Unit:
    m = min((m.start() for _, _, rx in RE_CMP if (m := rx.search(text))), default=None)
    rel = "EQ" if m is None else relation(text, len(text), len(text))
    neg = len(RE_NEG.findall(text)) % 2 == 1
    return Unit(text, cond, _labels(text), rel if rel != "NE" else "EQ", neg if m is None else False, modal_class(text))


def _split_conditions(sentence: str) -> tuple[str, list[str]]:
    main, conds, open_cond = [], [], False
    for part in RE_COMMA.split(sentence):
        if RE_COND.match(part):
            conds.append(part)
            open_cond = not main                 # leading "Wenn X, ..." ends at the next comma
        elif part:
            main.append(part)
    joined = ", ".join(main)
    if (m := re.search(r"\s(sofern|wenn|falls|soweit|außer|es sei denn|if|unless|provided)\s", joined, re.I)):
        joined, tail = joined[: m.start()], joined[m.start():].strip()
        conds.append(tail)
    return joined, conds


def _segment_quantities(segment: str, whole: str, sentence: int, inherited: set[str]) -> list[Quantity]:
    """Quantities of one comma/und segment. Comparators are searched in the enclosing comma part."""
    found, out = list(RE_QTY.finditer(segment)), []
    for i, m in enumerate(found):
        left = found[i - 1].end() if i else 0
        last = i == len(found) - 1
        labels = _labels(segment[left: m.start()] + " " + (segment[m.end():] if last else ""))
        if not any(x.startswith("sym:") for x in labels):
            labels |= {x for x in inherited if x.startswith("sym:")}
        labels = labels or set(inherited)        # "zwischen 10 % und 14 %": the second value has no own label
        off = whole.find(segment)
        base = max(off, 0)
        prev = [q.end() for q in RE_QTY.finditer(whole) if q.end() <= base + m.start()]
        nxt = [q.start() for q in RE_QTY.finditer(whole) if q.start() >= base + m.end()]
        rel = relation(whole, base + m.start(), base + m.end(), max(prev, default=0), min(nxt, default=len(whole)))
        out.append(Quantity(_value(m["v"]), _unit(m["u"]), rel, labels, sentence))
        inherited |= labels
    return out


def _refs(text: str) -> tuple[str, set[tuple[str, str]]]:
    refs = set()
    for m in RE_REF.finditer(text):
        if m["c"]:
            refs.add(("class", m["c"]))
        else:
            raw = m["r"] or m["p"] or m["s"] or m["m"] or m["e"]
            refs.add(("ref", raw.strip("()").lower()))
    return RE_REF.sub(" ", text), refs


def parse(text: str, strip_marker: bool = False) -> Parsed:
    text = normalize(text)
    if strip_marker:
        text = re.sub(r"^(?:#+\s*)?(?:\(\d+\)P?\s+|\d+(?:\.\d+)+\s+)", "", text)
    text = RE_ABBR.sub(lambda m: m[0].replace(".", ""), text)
    out = Parsed(symbols={_symbol(s) for s in RE_SYMBOL.findall(text)}, stems=_labels(text))
    text, out.refs = _refs(text)
    for i, sentence in enumerate(s for s in RE_SENT.split(text) if s and s.strip()):
        main, conds = _split_conditions(sentence)
        out.units += [_make_unit(main, False)] + [_make_unit(c, True) for c in conds]
        inherited: set[str] = set()
        for part in RE_COMMA.split(sentence):
            for seg in RE_JOIN.split(part):
                out.quantities += _segment_quantities(seg, part, i, inherited)
    return out


def _match_quantity(q: Quantity, source: list[Quantity]) -> list[str]:
    """Reasons against the best source occurrence of the same value ([] = supported)."""
    same = [s for s in source if s.value == q.value]
    results = []
    for s in same:
        reasons = []
        if s.unit != q.unit:
            reasons.append(f"G7_UNIT_MISMATCH:{q.unit or '-'}!={s.unit or '-'}")
        if s.rel != q.rel:
            reasons.append(f"G9_RELATION_MISMATCH:{q.rel}!={s.rel}")
        others = [o for o in source if o is not s and (o.value, o.unit) != (s.value, s.unit)]
        if others:
            rest = set().union(*(o.labels for o in others))
            hit_own, hit_foreign = q.labels & (s.labels - rest), q.labels & (rest - s.labels)
            if hit_foreign and not hit_own:
                reasons.append(f"G8_VALUE_BOUND_TO_OTHER_QUANTITY:{q.value}")
            elif (hit_foreign or not hit_own) and not (s.labels and q.labels == s.labels):
                reasons.append(f"R2_VALUE_BINDING_UNCLEAR:{q.value}")
        results.append(reasons)
    return min(results, key=lambda r: (sum(x[0] == "G" for x in r), len(r)), default=[])


def _match_unit(u: Unit, source: list[Unit], numeric: bool) -> list[str]:
    """Compare negation, comparator and modality with the best matching source sentence."""
    pool = [s for s in source if s.cond == u.cond]
    if not pool:
        return ["R3_CONDITION_NOT_IN_SOURCE"] if u.cond else []
    best = max(len(u.stems & s.stems) for s in pool)
    if best == 0:
        return ["R3_CONDITION_NOT_IN_SOURCE"] if u.cond else []
    results = []
    for s in (s for s in pool if len(u.stems & s.stems) == best):
        reasons = []
        if not numeric and (u.rel, u.neg) != (s.rel, s.neg):
            reasons.append(f"G9_RELATION_MISMATCH:{u.rel}{'/NOT' if u.neg else ''}!={s.rel}{'/NOT' if s.neg else ''}")
        if u.modal and s.modal and u.modal != s.modal:
            reasons.append(f"G10_MODALITY_MISMATCH:{u.modal}!={s.modal}")
        reasons += [f"R4_QUALIFIER_OMITTED:{x}" for x in sorted((s.stems & QUALIFIER) - u.stems)]
        results.append(reasons)
    return min(results, key=len)


def compare(claim: str, sources: list[str], context: str = "") -> tuple[list[str], list[str]]:
    """Return (reasons, warnings). `context` = heading words that may support a term but no value."""
    c = parse(claim)
    parsed = [parse(s, strip_marker=True) for s in sources]
    qty = [q for p in parsed for q in p.quantities]
    units = [u for p in parsed for u in p.units]
    reasons = [f"G4_REFERENCE_NOT_IN_SOURCE:{k}:{v}" for k, v in sorted(c.refs - set().union(*(p.refs for p in parsed)))]
    reasons += [f"G4_NUMBER_NOT_IN_SOURCE:{q.value}" for q in c.quantities if q.value not in {s.value for s in qty}]
    symbols = set().union(*(p.symbols for p in parsed))
    reasons += [f"G11_SYMBOL_NOT_IN_SOURCE:{s[4:]}" for s in sorted(c.symbols - symbols)]
    known = set().union(*(p.stems for p in parsed)) | _labels(context)
    reasons += [f"R1_TERM_NOT_IN_SOURCE:{t}" for t in sorted(c.stems - known) if not t.startswith("sym:")]
    for q in c.quantities:
        reasons += _match_quantity(q, qty)
    for u in c.units:
        reasons += _match_unit(u, units, bool(RE_QTY.search(u.text)))
    omitted = [] if any(u.cond for u in c.units) else [f"W1_CONDITION_OMITTED:{u.text[:80]}" for u in units if u.cond]
    return list(dict.fromkeys(reasons)), list(dict.fromkeys(omitted))
