"""Hard block: Drivlume never posts politics. No governors, states, governments, laws, politicians, taxes, tariffs, elections."""
import re
BAD = re.compile(r"governor|government|\bgov\.|minister|president|politic|\blaws?\b|legislat|lawmaker|senat|congress|parliament|"
                 r"tariff|trump|biden|harris|modi|putin|xi jinping|election|\bvot(e|ing)\b|white house|kremlin|sanction|"
                 r"tax credit|\bfederal\b|\bstate (law|government|of)\b|every state|\bstates?\b(?= (copy|ban|pass))|regulator|"
                 r"\bbans?\b|\bbanned\b|\bbanning\b|policy|policies|subsid|\bwar\b|military|protest|\bparty\b", re.I)
def check(*texts):
    hits = sorted({m.group(0).lower() for t in texts for m in BAD.finditer(t or "")})
    return hits
