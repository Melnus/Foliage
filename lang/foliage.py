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

VERSION = "0.6"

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
GONE = 0.1           # under this, a margin word or a scene line is gone
# Placeholders. Decide by running conversations (see dev/OPEN.md).
NIGHT = 0.7          # a word not used today: weight * NIGHT ** nights
KEEP_SLOWS = 0.8     # keep 1.0 makes a word fade at 0.2 of the pace
REPEAT_KEEP = 0.1    # a word comes again
FIRST_KEEP = 0.5     # the first time
SCENE_KEEP = 0.4     # a scene that ends with feeling
THAT_KEEP = 0.3      # "That is bad." points at the scene before
FEELING_NIGHT = 0.9  # scene feeling fades slowly
LINES_NIGHT = 0.5    # line details fade fast


class Foliage:
    def __init__(self, state_path=None):
        self.state_path = state_path
        self.dictionary = {}   # word -> {meaning, weight, keep, uses, source}
        self.margin = Counter()  # unknown word -> times seen
        self.margin_lines = {}   # unknown word -> old lines
        self.margin_weight = {}  # unknown word -> how fresh it is (fades)
        self.margin_keep = {}    # unknown word -> keep it earned before it was learned
        self.scene = []          # lines in the scene before
        self.scene_feeling = []
        self.scene_words = []    # words (not basic) seen in this scene
        self.scene_claims = []   # not / want / may / if / because, as meaning
        self.mismatch = {}       # word -> {"cands": [meaning or "not meaning"], "asked": bool}
        self.denied = {}         # word -> meanings it was said NOT to be
        self.scenes = []         # scenes kept after Later.
        self.seen_today = set()  # words used since the last night
        self.links = {}          # "a|b" -> weight, words seen together
        self.day = 1
        if state_path and os.path.exists(state_path):
            self.load()

    # ----- state -----
    FIELDS = ("dictionary", "margin", "margin_lines", "margin_weight",
              "margin_keep", "scene", "scene_feeling", "scene_words",
              "scene_claims", "mismatch", "denied", "scenes", "links", "day")

    def save(self):
        if not self.state_path:
            return
        data = {k: getattr(self, k) for k in self.FIELDS}
        data["margin"] = dict(self.margin)
        data["seen_today"] = sorted(self.seen_today)
        with open(self.state_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)

    def load(self):
        with open(self.state_path, encoding="utf-8") as f:
            data = json.load(f)
        for k in self.FIELDS:
            if k in data:
                setattr(self, k, data[k])
        self.margin = Counter(self.margin)
        self.seen_today = set(data.get("seen_today", []))
        for e in self.dictionary.values():       # older state files
            e.setdefault("keep", 0.0)
        for w, p in self.mismatch.items():
            if "cands" not in p:
                old = self.dictionary.get(w, {}).get("meaning")
                p["cands"] = ([old] if old else []) + list(p.pop("new", {}))

    # ----- core -----
    def see(self, word, line):
        """See a word in a line. Unknown words go to the margin."""
        self.seen_today.add(word)
        entry = self.dictionary.get(word)
        if entry and entry["weight"] >= FLOOR:
            entry["uses"] += 1
            entry["weight"] = min(1.0, entry["weight"] + 0.1)
            self.bump(word, REPEAT_KEEP)
            return "know"
        self.margin[word] += 1
        self.margin_lines.setdefault(word, []).append(line)
        self.margin_weight[word] = min(1.0, self.margin_weight.get(word, 0) + 0.5)
        self.bump(word, REPEAT_KEEP)
        return "margin"

    def bump(self, word, amount):
        """Keep a word longer. Repeat, first time, a scene with feeling,
        and "That" all raise keep. A word with more keep fades slower."""
        if word in self.dictionary:
            e = self.dictionary[word]
            e["keep"] = round(min(1.0, e.get("keep", 0.0) + amount), 3)
        elif word in self.margin:
            self.margin_keep[word] = round(
                min(1.0, self.margin_keep.get(word, 0.0) + amount), 3)

    def ask(self):
        """Words to ask about now."""
        return [w for w, n in self.margin.items() if n >= ASK_AT]

    def learn(self, word, meaning, source=""):
        """Learn a word. Old lines in the margin can be read now.
        Learning again keeps uses and source."""
        old = self.dictionary.get(word, {})
        keep = max(old.get("keep", 0.0), self.margin_keep.pop(word, 0.0))
        self.dictionary[word] = {
            "meaning": meaning,
            "weight": 1.0,
            "keep": keep,
            "uses": old.get("uses", 0),
            "source": source or old.get("source", ""),
        }
        self.seen_today.add(word)
        n = len(self.margin_lines.pop(word, []))
        self.margin.pop(word, None)
        self.margin_weight.pop(word, None)
        return n

    def pace(self, days, keep):
        """How much a word that was not used fades in these nights."""
        return NIGHT ** (days * (1 - KEEP_SLOWS * keep))

    def sleep(self, days=1):
        """Sleep. Words not used today fade. Words used today do not.
        Fading is not deleting. Returns what left the head and the margin."""
        self.day += days
        faded, slipped = [], []
        for word, entry in self.dictionary.items():
            if word in self.seen_today:
                continue
            was = entry["weight"]
            entry["weight"] = round(was * self.pace(days, entry.get("keep", 0.0)), 3)
            if was >= FLOOR > entry["weight"]:
                faded.append(word)
        # A word seen once, in a topic that moved on, fades from the margin too.
        for word in list(self.margin):
            if word in self.seen_today or self.margin[word] >= ASK_AT:
                continue
            w = self.margin_weight.get(word, 1.0) * self.pace(
                days, self.margin_keep.get(word, 0.0))
            if w < GONE:
                for d in (self.margin, self.margin_lines, self.margin_weight,
                          self.margin_keep):
                    d.pop(word, None)
                slipped.append(word)
            else:
                self.margin_weight[word] = round(w, 3)
        # Scenes: feeling fades slowly, line details fade fast.
        for s in self.scenes:
            s["feeling_weight"] = round(s["feeling_weight"] * FEELING_NIGHT ** days, 3)
            s["lines_weight"] = round(s["lines_weight"] * LINES_NIGHT ** days, 3)
            if s["lines_weight"] < GONE:
                s["lines"] = []
                s["claims"] = []
        self.scenes = [s for s in self.scenes if s["feeling_weight"] >= GONE]
        self.seen_today = set()
        self.links = {k: round(w * (0.7 ** days), 3)
                      for k, w in self.links.items()
                      if w * (0.7 ** days) >= 0.1}
        return faded, slipped

    def forget(self, word):
        """Forget a word for good. This is not fading."""
        self.links = {k: w for k, w in self.links.items()
                      if word not in k.split("|")}
        known = self.dictionary.pop(word, None) is not None
        self.mismatch.pop(word, None)
        self.denied.pop(word, None)
        if word in self.margin:
            known = True
            for d in (self.margin, self.margin_lines, self.margin_weight,
                      self.margin_keep):
                d.pop(word, None)
        # Gone for good: the word and the lines that said it leave the scenes too.
        self.seen_today.discard(word)
        said = lambda t: word in re.findall(r"[a-z]+", t.lower())
        self.scene_words = [w for w in self.scene_words if w != word]
        self.scene_claims = [c for c in self.scene_claims if not said(self.claim_text(c))]
        for s in self.scenes:
            s["words"] = [w for w in s["words"] if w != word]
            s["lines"] = [l for l in s["lines"] if not said(l)]
            s["claims"] = [c for c in s["claims"] if not said(self.claim_text(c))]
        return known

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
    STOP = {"that", "which", "who", "where", "and", "but", "because", "if",
            "when", "so"}

    def split(self, text):
        """One line can hold many sentences. Read them one by one."""
        return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]

    def meaning_of(self, phrase):
        """The words after "is a", up to four, cut at a joining word."""
        out = []
        for w in phrase.split():
            if w in self.STOP:
                break
            out.append(w)
        return " ".join(out)

    PREPS = {"of", "for", "in", "with", "by", "on", "at", "to", "from"}

    def head(self, meaning):
        """What kind of thing it is: the last word before "of", "for", ...
        board game -> game. sport of two people -> sport."""
        kind = []
        for w in meaning.split():
            if w in self.PREPS:
                break
            kind.append(w)
        return kind[-1] if kind else meaning

    def read_line(self, name, text, out):
        out.append(f"{name}: {text}")
        words = re.findall(r"[a-z]+", text.lower())
        normal, unknown = False, []
        for sentence in self.split(text):
            seen = self.read_sentence(sentence, out)
            if seen is not None:
                normal = True
                unknown += [w for w in seen if w not in unknown]
        if not normal:
            return
        # Feeling and first time are about the whole line.
        feel = [w for w in words if w in FEELING]
        self.scene_feeling += feel
        if feel:
            out.append("  feeling in this line: keep the scene")
        if "first time" in text.lower():
            for w in unknown:
                self.bump(w, FIRST_KEEP)
            out.append("  first time: keep the scene")

    def read_sentence(self, text, out):
        """Read one sentence. Returns the words it saw, or None when the
        sentence was a move of its own (recall, ask, learn, sleep, ...)."""
        words = re.findall(r"[a-z]+", text.lower())
        unknown = [w for w in words if w not in BASIC]

        # By the way, about shogi. -> bring it back from the dictionary
        m = re.match(r"By the way, about ([a-z]+)", text)
        if m:
            word = m.group(1)
            entry = self.dictionary.get(word)
            if entry:
                entry["weight"] = 1.0
                self.seen_today.add(word)
                out.append(f"  recall {word}: {entry['meaning']} (back in my head)")
                if entry.get("source"):
                    out.append(f"  from: {entry['source']}")
                if entry.get("was"):
                    out.append(f"  I thought before: {', '.join(entry['was'])}")
                near = self.near(word)
                if near:
                    out.append("  near: " + ", ".join(
                        f"{w} {v:.1f}" for w, v in near[:5]))
                for s in [s for s in self.scenes if word in s["words"]][-3:]:
                    feel = ", ".join(s["feeling"]) or "no strong feeling"
                    out.append(f"  scene on day {s['day']}: {feel}")
                    if s["lines"]:
                        out.append(f"    I said: {s['lines'][0]}")
                        for c in s["claims"][:3]:
                            out += ["  " + l for l in self.say_claim(c)]
                    elif s["feeling"]:
                        out.append("    the lines have faded. The feeling stays.")
                    else:
                        out.append("    the lines have faded.")
            else:
                out.append(f"  recall {word}: I do not know it yet")
            return None

        # That is bad. -> that is the scene before
        if text.startswith("That is"):
            self.scene_feeling += [w for w in words if w in FEELING]
            for w in self.scene_words:
                self.bump(w, THAT_KEEP)
            out.append(f"  that = the scene before ({len(self.scene)} sentences)")
            return None

        # What is shogi? -> ask
        m = re.match(r"What is ([a-z]+)\?", text)
        if m:
            out.append(f"  ask {m.group(1)}")
            return None

        # Is shogi a game or a sport? / Is shogi a game? -> a mismatch is being asked about
        m = re.match(r"Is ([A-Za-z]+) an? .+\?$", text)
        if m:
            word = m.group(1).lower()
            if word in self.mismatch:
                self.mismatch[word]["asked"] = True
            out.append(f"  ask {word}")
            return None

        # Shogi is a game. / Shogi is a board game. -> learn
        m = re.match(r"([A-Z][a-z]+) is an? ([a-z]+(?: [a-z]+){0,3})", text)
        if m and m.group(1).lower() not in BASIC:
            word, meaning = m.group(1).lower(), self.meaning_of(m.group(2))
            old = self.dictionary.get(word)
            pend = self.mismatch.get(word)
            if pend:
                if pend["asked"] and meaning in pend["cands"]:
                    return self.settle(word, meaning, text, out)
                # Another way to say it. Keep it too, and ask again.
                self.open_mismatch(word, [], meaning, out)
                return None
            if not old:
                clash = self.denial_against(word, meaning)
                if clash:
                    self.open_mismatch(word, ["not " + clash], meaning, out)
                    return None
            note = ""
            if old and old["meaning"] != meaning:
                a, b = old["meaning"].split(), meaning.split()
                if self.head(old["meaning"]) != self.head(meaning):
                    # A mismatch. Do not overwrite. Keep both, ask again.
                    self.open_mismatch(word, [old["meaning"]], meaning, out)
                    return None
                if len(b) < len(a):
                    # Already said more exactly. Nothing new.
                    self.seen_today.add(word)
                    old["weight"] = 1.0
                    out.append(f"  I know it: {word} is a {old['meaning']}")
                    return None
                note = f", more exact than: {old['meaning']}"
            n = self.learn(word, meaning, source=text)
            self.scene.append(text)
            if word not in self.scene_words:
                self.scene_words.append(word)
            self.link([word, self.head(meaning)])
            out.append(f"  learn {word} {meaning} (I can read {n} old lines now{note})")
            return None

        # Shogi is not a game. -> not so. If it clashes with what I know, ask.
        m = re.match(r"([A-Z][a-z]+) is not an? ([a-z]+(?: [a-z]+){0,3})", text)
        if m and m.group(1).lower() not in BASIC:
            word, meaning = m.group(1).lower(), self.meaning_of(m.group(2))
            old = self.dictionary.get(word)
            pend = self.mismatch.get(word)
            if pend and pend["asked"] and "not " + meaning in pend["cands"]:
                return self.settle(word, "not " + meaning, text, out)
            if pend:
                self.open_mismatch(word, [], "not " + meaning, out)
                return None
            if old and self.words_end_with(old["meaning"], meaning):
                self.open_mismatch(word, [old["meaning"]], "not " + meaning, out)
                return None
            if not old:
                # I do not know it yet. Keep what it is not, for later.
                den = self.denied.setdefault(word, [])
                if meaning not in den:
                    den.append(meaning)
                out.append(f"  not so: {word} is not a {meaning}")
            # then it is read as a normal sentence: see the word, keep the claim

        # Forget shogi. / Please forget shogi.
        m = re.match(r"(?:Please )?forget ([a-z]+)", text, re.I)
        if m:
            ok = self.forget(m.group(1).lower())
            out.append(f"  forget {m.group(1).lower()}: "
                       f"{'gone' if ok else 'I do not know it'}")
            return None

        # Good night. -> sleep
        if re.match(r"Good night", text):
            faded, slipped = self.sleep(1)
            out.append("  sleep")
            for w in faded:
                out.append(f"  {w} faded out of my head. Ask me and it comes back.")
            for w in slipped:
                out.append(f"  {w} slipped out of the margin. Nobody came back to it.")
            return None

        # A normal sentence: see the unknown words
        for w in unknown:
            r = self.see(w, text)
            if r == "know":
                out.append(f"  see {w}: I know it")
            else:
                out.append(f"  see {w}: I do not know it yet ({self.margin[w]})")
        self.scene.append(text)
        for w in unknown:
            if w not in self.scene_words:
                self.scene_words.append(w)
        self.link(unknown + [w for w in words
                             if w in FEELING or w in self.dictionary
                             or w in NOUNS])
        claim = self.claim_of(text)
        if claim:
            self.scene_claims.append(claim)
            out += self.say_claim(claim)
        return unknown

    # ----- a mismatch: keep every candidate, ask, settle -----
    def words_end_with(self, meaning, tail):
        """"board game" ends with "game". Saying it is not a game clashes."""
        m, t = meaning.split(), tail.split()
        return len(t) <= len(m) and m[len(m) - len(t):] == t

    def denial_against(self, word, meaning):
        """A meaning that was said NOT to be, and clashes with this one."""
        for d in self.denied.get(word, []):
            if self.words_end_with(meaning, d):
                return d
        return None

    def said_kind(self, k):
        return f"not a {k[4:]}" if k.startswith("not ") else f"a {k}"

    def open_mismatch(self, word, base, new, out):
        """Do not write over. Keep both and ask again."""
        pend = self.mismatch.setdefault(word, {"cands": [], "asked": False})
        for c in base + [new]:
            if c not in pend["cands"]:
                pend["cands"].append(c)
        pend["asked"] = False
        shown = sorted(pend["cands"], key=lambda c: c.startswith("not "))
        out.append(f"  wait. {word} is "
                   + " or ".join(self.said_kind(c) for c in shown) + "?")

    def question_for(self, word, cands):
        if len(cands) == 2 and ("not " + cands[0] == cands[1]
                                or "not " + cands[1] == cands[0]):
            yes = cands[0] if not cands[0].startswith("not ") else cands[1]
            return f"Is {word} a {yes}?"
        shown = sorted(cands, key=lambda c: c.startswith("not "))
        return f"Is {word} " + " or ".join(self.said_kind(c) for c in shown) + "?"

    def settle(self, word, answer, text, out):
        """The answer after Folly asked. What it thought before stays as a trace."""
        pend = self.mismatch.pop(word)
        was = [self.said_kind(c)[2:] if not c.startswith("not ") else self.said_kind(c)
               for c in pend["cands"] if c != answer]
        self.scene.append(text)
        if word not in self.scene_words:
            self.scene_words.append(word)
        if answer.startswith("not "):
            # What I thought was wrong. It goes back to the margin. Ask again.
            meaning = answer[4:]
            den = self.denied.setdefault(word, [])
            if meaning not in den:
                den.append(meaning)
            if self.dictionary.pop(word, None) is not None:
                self.margin[word] = max(self.margin.get(word, 0), ASK_AT)
                self.margin_weight[word] = 1.0
                self.margin_lines.setdefault(word, [])
                out.append(f"  settled {word} is not a {meaning}. "
                           f"I do not know what it is now.")
            else:
                out.append(f"  settled {word} is not a {meaning}")
            return None
        entry = self.dictionary.get(word)
        if entry is None:
            self.learn(word, answer, source=text)
            entry = self.dictionary[word]
        entry["meaning"], entry["weight"], entry["source"] = answer, 1.0, text
        entry["was"] = was
        self.seen_today.add(word)
        self.link([word, self.head(answer)])
        label = "before" if any(w.startswith("not ") for w in was) else "not"
        out.append(f"  settled {word} {answer} ({label}: {', '.join(was)})")
        return None

    # ----- not / want / may / if / because -----
    def claim_of(self, text):
        """What a sentence says, and how sure: not, want, may, if, because.
        A claim is not a fact. It is kept with the scene, as it was said."""
        if text.endswith("?"):
            return None
        main, cond, cause = text.strip().rstrip(".!"), None, None
        m = re.match(r"If (.+?), (.+)$", main)
        if m:
            cond, main = m.group(1), m.group(2)
        m = re.match(r"(.+?),? because (.+)$", main)
        if m:
            main, cause = m.group(1), m.group(2)
        words = re.findall(r"[a-z]+", main.lower())
        tags = [t for t in ("not", "want", "may") if t in words]
        if "may" in tags and "not" in tags:
            tags.remove("not")      # "may not go" is a maybe, not a plain no
        if not (tags or cond or cause):
            return None
        return {"text": main, "tags": tags, "if": cond, "because": cause,
                "day": self.day}

    def claim_text(self, c):
        return " ".join(filter(None, [c["text"], c["if"], c["because"]]))

    def say_claim(self, c):
        out = []
        if "not" in c["tags"]:
            out.append(f'  not: "{c["text"]}" is not so')
        if "want" in c["tags"]:
            out.append(f'  want: "{c["text"]}" is a wish, not yet')
        if "may" in c["tags"]:
            out.append(f'  may: "{c["text"]}" maybe. keep both ways')
        if c["if"]:
            out.append(f'  if: "{c["if"]}" then "{c["text"]}" (one way, not yet true)')
        if c["because"]:
            out.append(f'  because: "{c["because"]}" is why "{c["text"]}"')
        return out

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
                self.scene_words = []
                self.scene_claims = []
                continue
            if line in ("Later.", "Later"):
                out.append("Later.")
                out.append("  scene end. I keep the scene, not only the end.")
                feeling = sorted(set(self.scene_feeling))
                if feeling:
                    out.append("  keep feeling: " + ", ".join(feeling))
                    for w in self.scene_words:
                        self.bump(w, SCENE_KEEP)
                if self.scene:
                    self.scenes.append({
                        "day": self.day, "feeling": feeling,
                        "words": list(self.scene_words),
                        "lines": list(self.scene),
                        "claims": list(self.scene_claims),
                        "feeling_weight": 1.0 if feeling else 0.5,
                        "lines_weight": 1.0})
                self.scene = []
                self.scene_feeling = []
                self.scene_words = []
                self.scene_claims = []
                continue
            m = re.match(r"([A-Z][a-z]+): (.+)$", line)
            if not m:
                out.append(f"I cannot read this line: {line}")
                continue
            self.read_line(m.group(1), m.group(2), out)
        for w in self.ask():
            out.append(f"Folly: What is {w}?")
        for w, d in self.mismatch.items():
            if not d["asked"]:
                d["asked"] = True
                out.append("Folly: " + self.question_for(w, d["cands"]))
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
        if self.scenes:
            out.append("Scenes:")
            for s in self.scenes:
                feel = ", ".join(s["feeling"]) or "none"
                out.append(f"  day {s['day']} feeling {feel} "
                           f"{s['feeling_weight']:.2f} lines {s['lines_weight']:.2f}")
        self.save()
        return "\n".join(out)


def verify():
    """Run every example and compare it with its .out file.
    The .out file is what the example should say. Rust must say the same."""
    import difflib
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "examples")
    bad = 0
    for fn in sorted(os.listdir(here)):
        if not fn.endswith(".fol"):
            continue
        name = fn[:-4]
        with open(os.path.join(here, fn), encoding="utf-8") as f:
            got = Foliage().run(f.read()) + "\n"
        try:
            with open(os.path.join(here, name + ".out"), encoding="utf-8") as f:
                want = f.read()
        except OSError:
            print(f"no .out  {name}")
            bad += 1
            continue
        if got == want:
            print(f"same     {name}")
        else:
            bad += 1
            print(f"differs  {name}")
            for line in difflib.unified_diff(want.splitlines(), got.splitlines(),
                                             "wanted", "got", lineterm="", n=1):
                print("    " + line)
    return 1 if bad else 0


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(f"Foliage {VERSION}")
        print("use: python3 foliage.py file.fol [--state state.json]")
        print("     python3 foliage.py --verify")
        return 0
    if argv[1] == "--verify":
        return verify()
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
