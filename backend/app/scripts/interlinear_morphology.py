"""
Morphology code decoder for Hebrew (Westminster/OpenScriptures) and Greek (Robinson).
Converts grammar codes like 'HV/Vqp3ms' or 'V-AAI-3S' into human-readable descriptions.
"""

# ── Hebrew POS codes ──────────────────────────────────────────────────────────
_HEB_POS = {
    "A": "Adjective", "C": "Conjunction", "D": "Adverb",
    "N": "Noun", "P": "Pronoun", "R": "Preposition",
    "S": "Suffix", "T": "Particle", "V": "Verb",
}
_HEB_VERB_STEM = {
    "q": "Qal", "N": "Niphal", "p": "Piel", "P": "Pual",
    "h": "Hiphil", "H": "Hophal", "t": "Hithpael",
    "o": "Polel", "O": "Polal", "r": "Hithpolel",
    "m": "Poel", "M": "Poal", "k": "Palel", "K": "Pulal",
    "Q": "Qal passive", "l": "Pilpel", "L": "Polpal",
    "f": "Hithpalpel", "D": "Nithpael", "j": "Pealal",
    "i": "Pilel", "u": "Hothpaal", "c": "Tiphil",
    "v": "Shaphel", "w": "Qal+Hiphil",
}
_HEB_VERB_ASPECT = {
    "p": "perfect (past)", "i": "imperfect", "h": "cohortative",
    "j": "jussive", "w": "vav-consecutive",
    "c": "infinitive construct", "a": "infinitive absolute",
    "r": "participle", "s": "passive participle",
}
_HEB_PERSON = {"1": "1st person", "2": "2nd person", "3": "3rd person"}
_HEB_GENDER = {"m": "masculine", "f": "feminine", "c": "common", "b": "both"}
_HEB_NUMBER = {"s": "singular", "p": "plural", "d": "dual"}
_HEB_STATE  = {"a": "absolute", "c": "construct", "d": "determined/emphatic"}
_HEB_NOUN_TYPE = {"c": "common", "g": "gentilic/adjective", "p": "proper name"}


def decode_hebrew(code: str) -> str:
    """
    Decode a Westminster/OS-style Hebrew grammar code.
    Examples: 'HR/Ncfsa', 'HV/Vqp3ms', 'HP/To'
    """
    if not code:
        return ""
    parts = []
    # Strip leading H prefix and split on /
    c = code.lstrip("H").lstrip("/")
    seg = c.split("/")[-1] if "/" in c else c

    pos_char = seg[0] if seg else ""
    pos = _HEB_POS.get(pos_char, f"[{pos_char}]")
    parts.append(pos)

    if pos_char == "V" and len(seg) >= 2:
        stem = _HEB_VERB_STEM.get(seg[1], seg[1])
        parts.append(f"stem: {stem}")
        if len(seg) >= 3:
            asp = _HEB_VERB_ASPECT.get(seg[2], seg[2])
            parts.append(asp)
        if len(seg) >= 4:
            p = _HEB_PERSON.get(seg[3], seg[3])
            parts.append(p)
        if len(seg) >= 5:
            g = _HEB_GENDER.get(seg[4], seg[4])
            parts.append(g)
        if len(seg) >= 6:
            n = _HEB_NUMBER.get(seg[5], seg[5])
            parts.append(n)

    elif pos_char == "N" and len(seg) >= 2:
        nt = _HEB_NOUN_TYPE.get(seg[1], "")
        if nt: parts.append(nt)
        if len(seg) >= 3:
            g = _HEB_GENDER.get(seg[2], seg[2])
            parts.append(g)
        if len(seg) >= 4:
            n = _HEB_NUMBER.get(seg[3], seg[3])
            parts.append(n)
        if len(seg) >= 5:
            s = _HEB_STATE.get(seg[4], seg[4])
            parts.append(f"state: {s}")

    elif pos_char == "A" and len(seg) >= 2:
        g = _HEB_GENDER.get(seg[1], seg[1])
        parts.append(g)
        if len(seg) >= 3:
            n = _HEB_NUMBER.get(seg[2], seg[2])
            parts.append(n)

    # Handle prefix indicator (first char before /)
    raw = code.lstrip("H")
    prefix_seg = raw.split("/")[0] if "/" in raw else ""
    prefix_notes = []
    prefix_map = {
        "T": "with article (ה)",
        "C": "with conjunction (וְ)",
        "P": "with preposition",
        "R": "with preposition (בְּ/כְּ/לְ/מִ)",
        "S": "with conjunction+preposition",
        "D": "with directional he",
    }
    for ch in prefix_seg:
        if ch in prefix_map:
            prefix_notes.append(prefix_map[ch])
    if prefix_notes:
        parts.extend(prefix_notes)

    return ", ".join(parts)


# ── Greek POS codes ───────────────────────────────────────────────────────────
_GRK_POS = {
    "N": "Noun", "V": "Verb", "A": "Adjective", "D": "Adverb",
    "RA": "Article", "RD": "Demonstrative pronoun", "RI": "Interrogative pronoun",
    "RR": "Relative pronoun", "RP": "Personal pronoun", "RX": "Indefinite pronoun",
    "P": "Preposition", "CC": "Coordinating conjunction", "CS": "Subordinating conjunction",
    "I": "Interjection", "X": "Particle", "XN": "Negative particle",
}
_GRK_CASE = {
    "N": "nominative", "G": "genitive", "D": "dative", "A": "accusative", "V": "vocative",
}
_GRK_NUMBER = {"S": "singular", "P": "plural"}
_GRK_GENDER = {"M": "masculine", "F": "feminine", "N": "neuter"}
_GRK_TENSE  = {
    "P": "present", "I": "imperfect", "F": "future",
    "A": "aorist", "X": "perfect", "Y": "pluperfect",
}
_GRK_VOICE  = {"A": "active", "M": "middle", "P": "passive"}
_GRK_MOOD   = {
    "I": "indicative", "S": "subjunctive", "O": "optative",
    "M": "imperative", "N": "infinitive", "P": "participle",
}
_GRK_PERSON = {"1": "1st person", "2": "2nd person", "3": "3rd person"}


def decode_greek(code: str) -> str:
    """
    Decode a Robinson-style Greek grammar code.
    Examples: 'N-NSM', 'V-AAI-3S', 'RA-NPN', 'A-NSM'
    """
    if not code:
        return ""
    parts_raw = code.split("-")
    if not parts_raw:
        return code

    # POS
    pos_str = parts_raw[0]
    pos = _GRK_POS.get(pos_str, pos_str)
    result = [pos]

    if len(parts_raw) < 2:
        return result[0]

    morpho = parts_raw[1]

    # Verb: TENSE + VOICE + MOOD (3 chars) then optionally -PERSON+NUMBER
    if pos_str == "V":
        if len(morpho) >= 1:
            result.append(_GRK_TENSE.get(morpho[0], morpho[0]))
        if len(morpho) >= 2:
            result.append(_GRK_VOICE.get(morpho[1], morpho[1]) + " voice")
        if len(morpho) >= 3:
            result.append(_GRK_MOOD.get(morpho[2], morpho[2]) + " mood")
        if len(parts_raw) >= 3:
            person_num = parts_raw[2]
            if len(person_num) >= 1:
                result.append(_GRK_PERSON.get(person_num[0], person_num[0]))
            if len(person_num) >= 2:
                result.append(_GRK_NUMBER.get(person_num[1], person_num[1]))
        if len(parts_raw) >= 4:
            # Participle adds gender
            result.append(_GRK_GENDER.get(parts_raw[3], parts_raw[3]))
    else:
        # Noun / Adjective / Pronoun / Article: CASE + NUMBER + GENDER
        if len(morpho) >= 1:
            result.append(_GRK_CASE.get(morpho[0], morpho[0]) + " case")
        if len(morpho) >= 2:
            result.append(_GRK_NUMBER.get(morpho[1], morpho[1]))
        if len(morpho) >= 3:
            result.append(_GRK_GENDER.get(morpho[2], morpho[2]))

    return ", ".join(result)


def decode_morphology(code: str, testament: str) -> str:
    """
    Unified decoder. testament: 'OT' for Hebrew, 'NT' for Greek.
    """
    if not code:
        return ""
    if testament == "OT":
        return decode_hebrew(code)
    else:
        return decode_greek(code)
