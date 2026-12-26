#!/usr/bin/env python3
"""Foliage v0.1

Write sentences. The machine reads them.
Unknown words stay in the margin. It asks, learns, sleeps, and forgets.

Core words inside the machine: see / ask / learn / sleep / forget
People write only sentences, like:

    John: I go to the shogi club after school.
    Folly: What is shogi?
    John: Shogi is a game.
"""
import json
import os
import re
import sys
import math
import hashlib
from collections import Counter

VERSION = "0.4"

# Words Folly knows from the start: words.txt, Simple English.
def load_basic():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "words.txt")
    words = set()
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.split("#")[0]
                words.update(re.findall(r"[a-z]+", line))
    except OSError:
        pass
    return words or {"i", "you", "is", "the", "a", "to", "not", "what"}

BASIC = load_basic()

FEELING = {"happy", "bad", "good", "love", "sad"}
# Things have a shape and a place. Air words have none:
# feeling, time, wish. They hang over the whole scene.
THINGS = {"school", "club", "home", "room", "rain", "flower",
          "flowers", "mail", "phone", "bike", "book", "food",
          "water", "cat", "dog", "tree", "sea", "town", "shop"}
NOUNS = THINGS | {"game", "win"}
FLOOR = 0.3          # under this, a word is out of the head
ASK_AT = 3           # ask after seeing an unknown word this many times


class Foliage:
    def __init__(self, state_path=None):
        self.state_path = state_path
        self.dictionary = {}   # word -> {meaning, weight, uses, source}
        self.margin = Counter()  # unknown word -> times seen
        self.margin_lines = {}   # unknown word -> old lines
        self.scene = []          # lines in the scene before
        self.scene_feeling = []
        self.links = {}          # "a|b" -> weight, words seen together
        self.day = 1
        if state_path and os.path.exists(state_path):
            self.load()

    # ----- state -----
    def save(self):
        if not self.state_path:
            return
        data = {
            "dictionary": self.dictionary,
            "margin": dict(self.margin),
            "margin_lines": self.margin_lines,
            "day": self.day,
            "links": self.links,
        }
        with open(self.state_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)

    def load(self):
        with open(self.state_path, encoding="utf-8") as f:
            data = json.load(f)
        self.dictionary = data.get("dictionary", {})
        self.margin = Counter(data.get("margin", {}))
        self.margin_lines = data.get("margin_lines", {})
        self.day = data.get("day", 1)
        self.links = data.get("links", {})

    # ----- core -----
    def see(self, word, line):
        """See a word in a line. Unknown words go to the margin."""
        entry = self.dictionary.get(word)
        if entry and entry["weight"] >= FLOOR:
            entry["uses"] += 1
            entry["weight"] = min(1.0, entry["weight"] + 0.1)
            return "know"
        self.margin[word] += 1
        self.margin_lines.setdefault(word, []).append(line)
        return "margin"

    def ask(self):
        """Words to ask about now."""
        return [w for w, n in self.margin.items() if n >= ASK_AT]

    def learn(self, word, meaning, source=""):
        """Learn a word. Old lines in the margin can be read now.
        Learning again keeps uses and source."""
        old = self.dictionary.get(word, {})
        self.dictionary[word] = {
            "meaning": meaning,
            "weight": 1.0,
            "uses": old.get("uses", 0),
            "source": source or old.get("source", ""),
        }
        n = len(self.margin_lines.pop(word, []))
        self.margin.pop(word, None)
        return n

    def sleep(self, days=1):
        """Sleep. Words not used fade. Fading is not deleting."""
        self.day += days
        faded = []
        for word, entry in self.dictionary.items():
            entry["weight"] = round(entry["weight"] * (0.7 ** days), 3)
            if entry["weight"] < FLOOR:
                faded.append(word)
        self.links = {k: round(w * (0.7 ** days), 3)
                      for k, w in self.links.items()
                      if w * (0.7 ** days) >= 0.1}
        return faded

    def forget(self, word):
        """Forget a word for good. This is not fading."""
        self.links = {k: w for k, w in self.links.items()
                      if word not in k.split("|")}
        return self.dictionary.pop(word, None) is not None

    def link(self, words):
        """Words seen together get a line. Together again, it grows."""
        ws = sorted(set(words))
        for i, a in enumerate(ws):
            for b in ws[i + 1:]:
                k = a + "|" + b
                self.links[k] = round(min(1.0, self.links.get(k, 0) + 0.3), 3)

    def near(self, word):
        """Touch one word, its neighbours light up."""
        out = []
        for k, w in self.links.items():
            a, b = k.split("|")
            if a == word:
                out.append((b, w))
            elif b == word:
                out.append((a, w))
        return sorted(out, key=lambda x: -x[1])

    def in_head(self):
        return {w: e for w, e in self.dictionary.items()
                if e["weight"] >= FLOOR}

    # ----- reading sentences -----
    def read_line(self, name, text, out):
        out.append(f"{name}: {text}")
        words = re.findall(r"[a-z]+", text.lower())
        unknown = [w for w in words if w not in BASIC]

        # By the way, about shogi. -> bring it back from the dictionary
        m = re.match(r"By the way, about ([a-z]+)", text)
        if m:
            word = m.group(1)
            entry = self.dictionary.get(word)
            if entry:
                entry["weight"] = 1.0
                out.append(f"  recall {word}: {entry['meaning']} (back in my head)")
                if entry.get("source"):
                    out.append(f"  from: {entry['source']}")
                near = self.near(word)
                if near:
                    out.append("  near: " + ", ".join(
                        f"{w} {v:.1f}" for w, v in near[:5]))
            else:
                out.append(f"  recall {word}: I do not know it yet")
            return

        # That is bad. -> that is the scene before
        if text.startswith("That is"):
            self.scene_feeling += [w for w in words if w in FEELING]
            out.append(f"  that = the scene before ({len(self.scene)} lines)")
            return

        # What is shogi? -> ask
        m = re.match(r"What is ([a-z]+)\?", text)
        if m:
            out.append(f"  ask {m.group(1)}")
            return

        # Shogi is a game. -> learn
        m = re.match(r"([A-Z][a-z]+) is an? ([a-z]+)", text)
        if m and m.group(1).lower() not in BASIC:
            word, meaning = m.group(1).lower(), m.group(2)
            old = self.dictionary.get(word)
            if old and old["meaning"] != meaning:
                # A mismatch. Do not overwrite. Ask again.
                out.append(f"  wait. {word} is a {old['meaning']}, "
                           f"or a {meaning}?")
                self.margin[word] += 1
                return
            n = self.learn(word, meaning, source=text)
            self.link([word, meaning])
            out.append(f"  learn {word} {meaning} (I can read {n} old lines now)")
            return

        # Forget shogi. / Please forget shogi.
        m = re.match(r"(?:Please )?forget ([a-z]+)", text, re.I)
        if m:
            ok = self.forget(m.group(1).lower())
            out.append(f"  forget {m.group(1).lower()}: "
                       f"{'gone' if ok else 'I do not know it'}")
            return

        # Good night. -> sleep
        if re.match(r"Good night", text):
            faded = self.sleep(1)
            out.append("  sleep")
            for w in faded:
                out.append(f"  {w} faded out of my head. Ask me and it comes back.")
            return

        # A normal line: see the unknown words
        for w in unknown:
            r = self.see(w, text)
            if r == "know":
                out.append(f"  see {w}: I know it")
            else:
                out.append(f"  see {w}: I do not know it yet ({self.margin[w]})")
        self.scene.append(text)
        self.link(unknown + [w for w in words
                             if w in FEELING or w in self.dictionary
                             or w in NOUNS])

        # Feeling and first time make the scene stay
        for w in words:
            if w in FEELING:
                self.scene_feeling.append(w)
        if any(w in FEELING for w in words):
            out.append("  feeling in this line: keep the scene")
        if "not" in words:
            out.append("  not: this did not happen")
        if "want" in words:
            out.append("  want: not yet, a wish")
        if "may" in words:
            out.append("  may: maybe, keep both ways")
        if "if" in words:
            out.append("  if: one way, not yet true")
        if "because" in words:
            out.append("  because: this is why")
        if "first time" in text:
            out.append("  first time: keep the scene")

    def mermaid(self):
        """The head as a picture. For people to look at, not to write."""
        lines = ["graph LR"]
        for k, w in sorted(self.links.items(), key=lambda x: -x[1]):
            a, b = k.split("|")
            lines.append(f"  {a} ---|{w:.1f}| {b}")
        for w in self.margin:
            lines.append(f"  {w} -. margin .-> Folly")
        return "\n".join(lines)

    def space(self):
        """Words as things in a room. Linked words sit near.
        Folly is at the middle. Margin words wait at the edge.
        No picture needed: a place is enough to think with."""
        words = set()
        for k in self.links:
            words.update(k.split("|"))
        words.update(self.dictionary)
        air = sorted(w for w in words if w not in THINGS
                     and w not in self.dictionary)
        words = {w for w in words if w in THINGS or w in self.dictionary}
        pos = {}
        for w in sorted(words):
            h = int(hashlib.md5(w.encode()).hexdigest()[:6], 16)
            pos[w] = [math.cos(h) * 3, math.sin(h) * 3, (h % 7) - 3.0]
        for _ in range(60):
            for k, wt in self.links.items():
                a, b = k.split("|")
                if a not in pos or b not in pos:
                    continue
                for i in range(3):
                    d = (pos[b][i] - pos[a][i]) * 0.02 * wt
                    pos[a][i] += d
                    pos[b][i] -= d
        lines = ["space", "  Folly 0.0 0.0 0.0"]
        for w in sorted(pos):
            x, y, z = pos[w]
            lines.append(f"  {w} {x:.1f} {y:.1f} {z:.1f}")
        for w in self.margin:
            lines.append(f"  {w} margin")
        if air:
            lines.append("air: " + ", ".join(air))
        return "\n".join(lines)

    def run(self, text):
        out = []
        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line in ("Hi Folly.", "Hi Folly"):
                out.append("Hi Folly.")
                out.append("  scene start")
                self.scene = []
                self.scene_feeling = []
                continue
            if line in ("Later.", "Later"):
                out.append("Later.")
                out.append("  scene end. I keep the scene, not only the end.")
                if self.scene_feeling:
                    out.append("  keep feeling: " + ", ".join(sorted(set(self.scene_feeling))))
                self.scene = []
                self.scene_feeling = []
                continue
            m = re.match(r"([A-Z][a-z]+): (.+)$", line)
            if not m:
                out.append(f"I cannot read this line: {line}")
                continue
            self.read_line(m.group(1), m.group(2), out)
        for w in self.ask():
            out.append(f"Folly: What is {w}?")
        out.append("In my head:")
        head = self.in_head()
        if head:
            for w, e in sorted(head.items()):
                out.append(f"  {w} {e['meaning']} weight {e['weight']:.2f}")
        else:
            out.append("  nothing yet")
        if self.links:
            out.append("Links:")
            for k, w in sorted(self.links.items(), key=lambda x: -x[1])[:8]:
                out.append(f"  {k.replace('|', ' - ')} {w:.1f}")
        if self.margin:
            out.append("In the margin:")
            for w, n in self.margin.most_common():
                out.append(f"  {w} ({n})")
        self.save()
        return "\n".join(out)


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(f"Foliage {VERSION}")
        print("use: python3 foliage.py file.fol [--state state.json]")
        return 0
    path = argv[1]
    state = None
    if "--state" in argv:
        state = argv[argv.index("--state") + 1]
    with open(path, encoding="utf-8") as f:
        text = f.read()
    f = Foliage(state)
    print(f.run(text))
    if "--space" in argv:
        print()
        print(f.space())
    if "--mermaid" in argv:
        print()
        print(f.mermaid())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
