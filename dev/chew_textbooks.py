"""Read textbook folders with --chew's own path and list what she kept wrongly.
Usage: python3 dev/chew_textbooks.py DIR [DIR ...]   (texts stay outside the repo; nothing is kept)
Prints: place names, people, and place relations (thing, preposition, anchor) over all texts.
A person reads the list: a verb, an adjective, a story name or a language in it is a bug."""
import glob, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lang"))
import foliage as F

def body(t):
    head, _, rest = t.partition("\n\n")
    return rest if head.startswith("Title:") else t

places, people, rels = set(), set(), set()
for d in sys.argv[1:]:
    for p in sorted(glob.glob(os.path.join(d, "**", "*.txt"), recursive=True)):
        f = F.Foliage(None)
        f.chew(body(open(p, encoding="utf-8").read()))
        places |= set(f.placenames); people |= set(f.persons)
        rels |= {tuple(r) for r in f.relations}
print("places:", " ".join(sorted(places)))
print("people:", " ".join(sorted(people)))
print(f"relations ({len(rels)}):")
print(" | ".join(f"{a} {p} {b}" for a, p, b in sorted(rels)))
