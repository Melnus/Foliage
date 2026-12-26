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
import copy
from collections import Counter

VERSION = "5.6"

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

def load_section(name):
    """Words under a # heading in words.txt. The table is edited,
    not the code: # things and # people are seed places in the room."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "words.txt")
    out, on = set(), False
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.startswith("#"):
                    on = line[1:].strip() == name
                    continue
                if on:
                    out.update(re.findall(r"[a-z]+", line))
    except OSError:
        pass
    return out

NOT_PLACE = load_section("not a place")
NOT_NAME = load_section("not a name") | NOT_PLACE
def load_air_nouns():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "airnouns.txt")
    out = set()
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                out.update(re.findall(r"[a-z]+", line.split("#")[0]))
    except OSError:
        pass
    return out

AIR_NOUNS = load_air_nouns()               # nouns that tell how things are, not things (role, change, effect)
NOUN_SIGNS = {"the", "a", "an", "this", "that", "these", "those", "my", "your", "his", "her", "its", "our",
              "their", "some", "many", "several", "all", "both", "each", "every", "no", "any", "one", "two",
              "three", "four", "five", "six", "seven", "eight", "nine", "ten"}
VERB_SIGNS = {"i", "we", "you", "they", "he", "she", "it", "who", "which", "not", "also", "often", "usually",
              "still", "always", "never", "can", "could", "will", "would", "may", "might", "must", "shall",
              "should", "do", "does", "did", "to", "then", "also", "just", "only"}
ADJECTIVES = load_section("how it is")
COMPARATIVES = {"better", "best", "worse", "worst", "more", "most", "less", "least", "common", "similar",
                "different", "various", "certain", "clad", "sudden", "own", "else", "whereas", "while", "unlike"}
AIR_ENDINGS = ("tion", "sion", "ment", "ness", "ity", "ance", "ence", "ship", "ism", "ology", "hood", "ics")

DETS = {"the", "a", "an", "this", "that", "these", "those"}

SEED_THINGS = load_section("things") | load_section("people")
NOT_THING = (load_section("be and do") | load_section("small words")
             | load_section("time") | load_section("feeling")
             | load_section("how it is") | load_section("go and move")
             | load_section("place") | load_section("calendar")
             | load_section("more words") | load_section("adverbs and old words") | load_section("verbs"))

def load_same():
    """mum -> mom, colour -> color: the section "same as" of words.txt."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "words.txt")
    pairs, on = {}, False
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.startswith("#"):
                    on = line[1:].strip() == "same as"
                    continue
                parts = line.split()
                if on and len(parts) == 2:
                    pairs[parts[0]] = parts[1]
    except OSError:
        pass
    return pairs

SAME = load_same()

SHORT = [(r"\b[Cc]an't\b", "can not"), (r"\b[Ww]on't\b", "will not"),
         (r"\b([Dd]o|[Dd]oes|[Dd]id|[Ii]s|[Aa]re|[Ww]as|[Ww]ere|[Hh]ave|[Hh]as|[Hh]ad|"
          r"[Cc]ould|[Ww]ould|[Ss]hould)n't\b", r"\1 not"),
         (r"\b(it|that|there|what|he|she|who|here|It|That|There|What|He|She|Who|Here)'s\b", r"\1 is"),
         (r"\b(I|you|we|they|You|We|They)'re\b", r"\1 are"), (r"\bI'm\b", "I am"),
         (r"\b(I|you|we|they|You|We|They)'ve\b", r"\1 have"),
         (r"\b(I|you|he|she|it|we|they|You|He|She|It|We|They)'ll\b", r"\1 will"),
         (r"\b(I|you|he|she|it|we|they|You|He|She|It|We|They)'d\b", r"\1 would")]

def expand_short(text):
    """can't = can not. The t and s are not words to ask about."""
    for pat, rep in SHORT:
        text = re.sub(pat, rep, text)
    return text

def same_words(text):
    """mum is mom. The spelling of a region is the same word."""
    def sub(m):
        w = m.group(0)
        r = SAME.get(w.lower())
        return (r.capitalize() if w[0].isupper() else r) if r else w
    return re.sub(r"[A-Za-z]+", sub, text)

def load_kinds():
    """Kinds of places and what is expected in them: lang/places.txt."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "places.txt")
    kinds = {}
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.split("#")[0].strip()
                if ":" in line:
                    k, rest = line.split(":", 1)
                    kinds[k.strip()] = rest.split()
    except OSError:
        pass
    return kinds

KINDS = load_kinds()

def load_frames():
    """What a word probably is, from the verb it is used with: lang/frames.txt."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frames.txt")
    frames = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.split("#")[0].strip()
                if ":" in line:
                    k, rest = line.split(":", 1)
                    frames.append((k.strip(), rest.strip()))
    except OSError:
        pass
    return sorted(frames, key=lambda kv: -len(kv[0]))

FRAMES = load_frames()

def load_fillers():
    """lang/fillers.txt: filler / marker / phrase lists and the hesitation word."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fillers.txt")
    d = {"filler": [], "marker": [], "phrase": [], "hesitate": "Hmm,"}
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.split("#")[0].strip()
                if ":" not in line:
                    continue
                k, v = line.split(":", 1)
                k, v = k.strip(), v.strip()
                if k in ("filler", "marker"):
                    d[k] = v.split()
                elif k == "phrase":
                    d[k] = [x.strip() for x in v.split("|") if x.strip()]
                elif k == "hesitate":
                    d[k] = v
    except OSError:
        pass
    return d

FILLERS = load_fillers()

def load_rhythm():
    """lang/rhythm.txt: bedtime, wake, how early she gets sleepy (minutes of the day)."""
    d = {"bedtime": 20 * 60 + 30, "wake": 6 * 60 + 30, "sleepy": 90}
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rhythm.txt")
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.split("#")[0].strip()
                if ":" not in line:
                    continue
                k, v = line.split(":", 1)
                k, v = k.strip(), v.strip()
                m = re.match(r"^(\d{1,2}):(\d{2})$", v)
                if k in ("bedtime", "wake") and m:
                    d[k] = int(m.group(1)) * 60 + int(m.group(2))
                elif k == "sleepy" and v.isdigit():
                    d[k] = int(v)
    except OSError:
        pass
    return d

RHYTHM = load_rhythm()

def parse_drawio(path):
    """A floor plan drawn in draw.io: boxes with a name are rooms; the small
    quarter-circle shapes are doors. A door joins the two rooms it touches."""
    import html
    import xml.etree.ElementTree as ET
    root = ET.parse(path).getroot()
    rooms, doors = {}, []
    for c in root.iter("mxCell"):
        g = c.find("mxGeometry")
        if g is None or c.get("vertex") != "1":
            continue
        x, y, w, h = (float(g.get(k, 0)) for k in ("x", "y", "width", "height"))
        style = c.get("style") or ""
        label = re.sub(r"<[^>]+>|&nbsp;|\s+", " ", html.unescape(c.get("value") or "")).strip().lower()
        label = re.sub(r"\s+", " ", label.replace("\xa0", " ")).strip()
        label = re.sub(r"\b(room) (\d)\b", lambda m: m.group(1) + NUM_NAME[int(m.group(2))], label)
        if "polygon" in style:
            rot = re.search(r"rotation=(-?\d+)", style)
            if rot and int(rot.group(1)) % 180 == 90:      # turned: width and height swap
                cx, cy = x + w / 2, y + h / 2
                w, h = h, w
                x, y = cx - w / 2, cy - h / 2
            doors.append((x, y, w, h))
        elif label:
            rooms[label] = (x, y, w, h)
    def dist(door, r):
        """Gap between the door's box and the room (0 if they touch or overlap)."""
        dx0, dy0, dw, dh = door
        x, y, w, h = r
        dx = max(x - (dx0 + dw), dx0 - (x + w), 0)
        dy = max(y - (dy0 + dh), dy0 - (y + h), 0)
        return (dx * dx + dy * dy) ** 0.5
    joins = []
    # the biggest box is the outside: it touches everything, so it joins only at the outer door
    outside = max(rooms, key=lambda k: rooms[k][2] * rooms[k][3]) if rooms else None
    for pt in doors:
        near = sorted((dist(pt, r), k) for k, r in rooms.items() if k != outside)
        near = [k for d, k in near if d <= 8][:2]
        if len(near) == 1 and outside:
            near.append(outside)
        if len(near) == 2 and sorted(near) not in joins:
            joins.append(sorted(near))
    return rooms, joins, outside


def load_home():
    """lang/home.txt: the house she and Luna live in."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "home.txt")
    home = {"rooms": {}, "doors": [], "usual": {}, "start": None, "outside": None, "say": {}, "sleep": None, "owner": {}}
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.split("#")[0].strip()
                if ":" not in line:
                    continue
                k, v = line.split(":", 1)
                k, v = k.strip(), v.strip()
                if k == "room":
                    name, _, rect = v.partition("|")
                    home["rooms"][name.strip()] = tuple(float(n) for n in rect.split())
                elif k == "door":
                    a, _, b = v.partition("-")
                    home["doors"].append((a.strip(), b.strip()))
                elif k == "usual":
                    room, _, things = v.partition("|")
                    for t in things.split():
                        home["usual"][t] = room.strip()
                elif k == "say":
                    room, _, how = v.partition("|")
                    home["say"][room.strip()] = how.strip()
                elif k == "sleep":
                    home["sleep"] = v
                elif k == "owner":
                    room, _, who = v.partition("|")
                    home["owner"][room.strip()] = who.strip()
                elif k == "start":
                    home["start"] = v
                elif k == "outside":
                    home["outside"] = v
    except OSError:
        pass
    return home

HOME = load_home()


def rname(room):
    """How a room is said: the kitchen, the living room, room 1."""
    return HOME["say"].get(room, f"the {room}")


def home_path(a, b):
    """Rooms to walk through from a to b (not counting a), by the doors."""
    if a == b:
        return []
    seen, queue = {a: None}, [a]
    while queue:
        cur = queue.pop(0)
        for x, y in HOME["doors"]:
            for n in ((y,) if x == cur else (x,) if y == cur else ()):
                if n not in seen:
                    seen[n] = cur
                    queue.append(n)
    if b not in seen:
        return None
    path, cur = [], b
    while cur != a:
        path.append(cur)
        cur = seen[cur]
    return path[::-1]


def load_tags():
    """lang/tags.txt: shapes of things she must not see (phone, card, password...)."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tags.txt")
    rules = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.lstrip().startswith("#") or "|" not in line:
                    continue
                kind, say, pat = [x.strip() for x in line.rstrip("\n").split("|", 2)]
                rules.append((kind, say, re.compile(pat)))
    except OSError:
        pass
    return rules

TAG_RULES = load_tags()
TAG_WORD = {"secret": "tagsecret", "email": "tagemail", "card": "tagcard", "id": "tagid",
            "phone": "tagphone", "postal": "tagpostal", "password": "tagpassword"}


def tag_secrets(text, vault=None):
    """Turn what she must not see into a tag word. vault(kind, raw) is the security
    system: it may keep the raw value; she never gets it back. Returns (text, kinds)."""
    kinds = []
    for kind, say, pat in TAG_RULES:
        def sub(m, kind=kind):
            kinds.append(kind)
            if vault:
                vault(kind, m.group(0))
            return TAG_WORD[kind]
        text = pat.sub(sub, text)
    return text, kinds


def load_luna():
    """lang/luna.txt: what a cat can do, and with what."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "luna.txt")
    acts = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.split("#")[0].strip()
                if ":" not in line:
                    continue
                kind, rest = line.split(":", 1)
                parts = [x.strip() for x in rest.split("|")]
                if len(parts) >= 3:
                    acts.append({"kind": kind.strip(), "say": parts[0], "prep": parts[1],
                                 "things": parts[2].split()})
    except OSError:
        pass
    return acts

LUNA_ACTS = load_luna()

def strip_fillers(text):
    """Let go of fillers and openers. Returns (clean text, what was let go)."""
    found = []
    parts = re.split(r"(?<=[.!?])\s+", text)
    out = []
    F = "|".join(map(re.escape, FILLERS["filler"]))
    M = "|".join(map(re.escape, FILLERS["marker"]))
    P = "|".join(map(re.escape, FILLERS["phrase"]))
    for part in parts:
        cur = part
        while True:
            m = re.match(r"^(" + M + r"),\s+", cur, flags=re.I) if M else None
            m = m or (re.match(r"^(" + P + r"),\s+", cur, flags=re.I) if P else None)
            if not m:
                break
            found.append(m.group(1).lower())
            cur = cur[m.end():]
        if F:
            def f(m):
                found.append(m.group(1).lower())
                return ""
            cur = re.sub(r"(?:(?<=^)|(?<=\s))(" + F + r")(?:\.\.\.|,|\s)\s*", f, cur, flags=re.I)
        if P:
            def g(m):
                found.append(m.group(1).lower())
                return ", "
            cur = re.sub(r",\s*(" + P + r"),\s*", g, cur, flags=re.I)
        cur = cur.strip()
        if cur and cur[0].islower() and part and part[0].isupper():
            cur = cur[0].upper() + cur[1:]
        if re.search(r"[A-Za-z]", cur):
            out.append(cur)
    return " ".join(out), found
NAMES_SKIP = set()
SMALL_STOP = {"a", "an", "the", "of", "to", "in", "on", "at", "is", "are", "was", "were",
              "and", "or", "it", "its", "i", "you", "he", "she", "we", "they", "be", "that", "this"}

def load_body():
    """lang/body.txt: part | belongs to | sensor | what it does."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "body.txt")
    rows = {}
    try:
        for line in open(path, encoding="utf-8"):
            if line.strip() and not line.startswith("#"):
                p = [x.strip() for x in line.split("|")]
                if len(p) == 4:
                    rows[p[0]] = {"of": p[1], "sensor": p[2], "does": p[3]}
    except OSError:
        pass
    return rows


BODY = load_body()


def load_properties():
    """Kinds of property and their words: lang/properties.txt."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "properties.txt")
    props = {}
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.split("#")[0].strip()
                if ":" in line:
                    k, rest = line.split(":", 1)
                    props[k.strip()] = rest.split()
    except OSError:
        pass
    return props

PROPS = load_properties()
VALUE_OF = {v: k for k, vs in PROPS.items() for v in vs}   # red -> color
BASIC |= set(VALUE_OF) | set(PROPS) | {"taller", "bigger", "smaller", "older", "younger", "faster", "slower", "heavier", "lighter", "longer", "shorter", "stronger", "weaker", "friends", "friend", "raining", "snowing", "sunny", "cloudy", "windy", "foggy", "weather"}

def load_transitive():
    """Relations that compose: lang/relations.txt."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "relations.txt")
    out = set()
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.split("#")[0].strip()
                if line.startswith("transitive:"):
                    out.update(x.strip() for x in line[11:].split(",") if x.strip())
    except OSError:
        pass
    return out

TRANSITIVE = load_transitive()      # these also never go round: not A to A, not both ways
UNSURE_DAYS = 3      # a fact of the room nobody mentioned for this long: "not sure now"
FORGET_DAYS = 8      # and for this long: gone from the room (placeholders)
ASK_BUDGET = 1       # questions she asks at one break; the rest wait
GUESS_ASK = 0.6      # ask "Is this a house?" when a guess is this strong
GUESS_STEP = 0.3     # each expected word seen adds this to a guess
GUESS_NIGHT = 0.5    # a guess left alone fades in sleep

# Numbers: counting words, as a child has them first.
NUMS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
        "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "a": 1, "an": 1}
NUM_NAME = ["zero", "one", "two", "three", "four", "five", "six", "seven",
            "eight", "nine", "ten"]
NUMW = "|".join(sorted(NUMS, key=len, reverse=True)) + r"|\d+"

def num_of(w):
    w = w.lower()
    return NUMS[w] if w in NUMS else int(w)

def num_say(n):
    return NUM_NAME[n] if 0 <= n < len(NUM_NAME) else str(n)

FEELING = {"happy", "bad", "good", "love", "sad"}
# Things have a shape and a place. Air words have none:
# feeling, time, wish. They hang over the whole scene.
# No word is a thing by list. A word becomes a thing by how it is
# used: after the/a, after in/on/at, given, taken, held. See things_in().
THING_PREPS = {"in", "on", "at", "after", "before", "to", "from", "near"}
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
LINES_NIGHT = 0.63   # line details fade fast: gone on the fifth night (作者: about five days)


class Foliage:
    def __init__(self, state_path=None):
        self.state_path = state_path
        self.page_mode = False   # chewing a raw page: its lines have no speaker (the label Page is not a person)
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
        self.place = {}          # word or person -> [x, y, z] in Folly's room
        self.things = set(SEED_THINGS)  # seed from words.txt, then learned by rule
        self.relations = []      # [thing, preposition, anchor] in the room
        self.props = {}          # thing -> {kind: {"value", "cands", "asked"}}
        self.timeline = []       # {"text","day","w"}: what happened, when
        self.before = []         # [a, b]: a happened before b (told, not guessed)
        self.causes = []         # {"cause","effect","w"}: A is why B (told)
        self.minds = {}          # person -> [{"kind","text","neg","w"}]: theirs, not mine
        self.last_person = None  # who he / she is
        self.named_ago = 0       # statements since a name
        self.last_named = []     # people named in the latest sentence that named someone
        self.wonders = {}        # word -> {"text", "n"}: maybe it is ..., only in her head
        self.held_loc = {}       # thing -> {"cands": [[prep, place]], "asked"}: two places, held
        self.told = {}           # key -> [day, value]: when a fact of the room was last said
        self.forgot = []         # what left the room in the last night
        self.persons = []        # people she knows by name (lower case)
        self.names = []          # a capital word inside a sentence: a name, not a word to ask
        self.placenames = []     # names of places: kashiwa, chiba (lower case)
        self.name_seen = {}      # place name -> how often it came up
        self.here = None         # the place name she was told she is in
        self.here_asked = []     # names she already asked about: Is this Kashiwa?
        self.focus = []          # what was just talked about: it = the first of these
        self.rules = []          # {"when","kind","arg","w","state"}: told, never made up
        self.acts = []           # what she did, and why
        self.circled = []        # things a person circled on the board
        # Her own, and private: stamina and how each person feels to her.
        # Nothing here is shown as a number. It shows as quiet, or as talking first.
        self.heart = {"stamina": 1.0, "people": {}, "clock": None, "asleep": False, "dreams": [],
                      "room": HOME["start"]}
        self.luna_state = {}     # Luna's own memory (he keeps it; she only dreams it)
        self._luna = None
        self.luna_life = {"energy": 1.0, "ticks": 0, "doing": None, "seen": [],
                          "room": HOME["start"], "path": [], "pending": None}
        self.is_luna = False
        self.last_talker = None  # the person who spoke last (not Folly)
        self.told_tag = []       # [owner, what, kind]: "My phone number is <tag>" (the value is never here)
        self.tagged = {}         # kind -> how many times a tag stood in (counts only, never the value)
        self.vault = None        # the security system's hook: vault(kind, raw). None: thrown away
        self.more = []           # [a, adjective, b]: a is more adjective than b
        self.friends = []        # [a, b] told friends (both ways)
        self.weather = None      # raining, sunny...: how it is outside today
        self.vague = []          # quantities she cannot count: {"what","how","text"}
        self.last_why = []       # the effect of the reason told last: what "Why?" means
        self.compounds = {}      # "hot dog" -> True one thing / False not / None asked
        self.pairs = {}          # word pairs seen after a / an / the -> times
        self.pending_compound = None
        self.temp = None         # cold, warm...: kept apart from the sky (raining, sunny)
        self.temp_day = None
        self.src = {}            # fact key -> [who, day]: who told it last
        self.usual = []          # [if, then, who]: "usually", never "always"
        self.why_wait = None     # the effect she asked "Why ...?" about, no reason known
        self.weather_not = None  # [value, day]: told it is not so
        self.weather_day = None  # when the weather was told
        self.doubts = []         # told, then denied: not settled until she is told
        self.pending_doubt = None  # the one she just asked about
        self.pending_forget = None   # asked "Forget ...?": nothing is gone before yes
        self._talk = None        # the state when this talk started (Hi Folly.)
        self._talk_forgot = []   # words forgotten for good during this talk
        self._undo = None        # (state before the last line with "it", name, text)
        self.arrows = []         # drawn arrows: {"a","b","means": None, "asked"}
        self.meant = {}          # thing -> {"cands": [keys]}: which one do you mean? (open)
        self.ones = {}           # thing -> how many "One X" were told of two or more
        self.instances = {}      # cuptwo -> {"thing": "cup", "n": 2}: another cup
        self.counts = {}         # thing -> {place or owner: how many}
        self.last_count = None   # (thing, place): what "I take one." means
        self.talkers = []        # people who have spoken to her: they face her
        self.heading = {}        # person -> {"toward": name}: which way she faces
        self.own = []            # relations said from a person's own side
        self.poss = []           # of those, said with a name: on Mary's left
        self.facing_wait = []    # [x, prep, person]: placed once she knows the way
        self._own_new = []
        self._poss_new = []
        self.speaker = None
        self.known = []          # words whose place from Folly is known, not guessed
        self.last_event = None   # the event before this one in the scene
        self.frame_guess = {}    # kind -> weight: where am I? (hypotheses)
        self.frame_kind = None   # told: "This is a house."
        self.frame_asked = []    # kinds already asked about
        self.where_asked = []    # things already asked: where is it?
        self.day = 1
        self.heard = {}          # word -> times seen in reading (counts only)
        self.heard_with = {}     # word -> {known word: times}: what it sat next to
        self.heard_in = {}       # word -> number of readings it came up in
        self.reading = {"readings": 0, "sentences": 0, "known": 0, "unknown": 0}
        if state_path and os.path.exists(state_path):
            self.load()

    # ----- state -----
    FIELDS = ("dictionary", "margin", "margin_lines", "margin_weight",
              "margin_keep", "scene", "scene_feeling", "scene_words",
              "scene_claims", "mismatch", "denied", "scenes", "links", "place", "things", "relations", "props", "timeline", "before", "causes", "minds", "persons", "focus", "rules", "acts", "instances", "ones", "meant", "arrows", "circled", "heart", "luna_state", "luna_life", "vague", "more", "friends", "weather", "tagged", "told_tag", "wonders", "held_loc", "heard", "heard_with", "heard_in", "reading", "told", "names", "placenames", "name_seen", "here", "here_asked", "counts", "last_count", "talkers", "heading", "own", "poss", "facing_wait", "known", "frame_guess",
              "frame_kind", "frame_asked", "where_asked", "day", "last_event", "last_person", "last_talker", "why_wait", "pending_forget", "weather_day", "doubts", "pending_doubt",
              "weather_not", "last_named", "_undo",
              "last_why", "compounds", "pairs", "pending_compound",
              "temp", "temp_day", "src", "usual", "named_ago")

    def save(self):
        if not self.state_path:
            return
        if self._luna is not None:
            self.luna_state = self._luna.export_state()
        data = {k: getattr(self, k) for k in self.FIELDS}
        data["margin"] = dict(self.margin)
        data["things"] = sorted(self.things)
        data["seen_today"] = sorted(self.seen_today)
        # Write beside the state file, then swap it in. Forgetting is
        # the design; a half-written state file is only an accident.
        tmp_path = self.state_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1, default=sorted)   # sets in _undo
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, self.state_path)

    def load(self):
        with open(self.state_path, encoding="utf-8") as f:
            data = json.load(f)
        for k in self.FIELDS:
            if k in data:
                setattr(self, k, data[k])
        self.margin = Counter(self.margin)
        self.things = set(self.things) | SEED_THINGS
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
        self.come_near(word)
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

    # ----- cognitive space: coordinates are where things are for Folly.
    # Near means in her scene now / used / kept. Far means faded.
    # Air words get no place. A place is kept, not recomputed.
    def _direction(self, word):
        h = int(hashlib.md5(word.encode()).hexdigest()[:6], 16)
        v = [math.cos(h), math.sin(h), ((h % 7) - 3) / 3.0]
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / n for x in v]

    def _radius(self, word):
        p = self.place.get(word)
        return math.sqrt(sum(x * x for x in p)) if p else None

    def put(self, word, radius):
        """Put a thing or person at a distance from Folly, keeping its
        direction. First time, it comes in at the edge of the room."""
        d = self._direction(word)
        old = self.place.get(word)
        if old:
            r = self._radius(word) or 1.0
            d = [x / r for x in old]
        self.place[word] = [round(x * radius, 3) for x in d]

    def come_near(self, word, factor=0.7, floor=0.5):
        r = self._radius(word)
        self.put(word, max(floor, (r if r is not None else 3.0) * factor))

    def drift_far(self, word, factor):
        r = self._radius(word)
        if r is not None:
            self.put(word, min(6.0, r / max(factor, 0.05)))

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
        self.come_near(word, factor=0.5, floor=0.4)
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
        self._undo = None          # an old snapshot must not keep what fades
        faded, slipped = [], []
        self.forgot = self.forget_old_facts()
        # What happened fades like the line details do. Order words go with it.
        for e in self.timeline:
            e["w"] = round(e["w"] * LINES_NIGHT ** days, 3)
        left = {e["text"] for e in self.timeline if e["w"] >= GONE}
        self.timeline = [e for e in self.timeline if e["text"] in left]
        self.before = [b for b in self.before if b[0] in left and b[1] in left]
        for who in list(self.minds):
            for m in self.minds[who]:
                m["w"] = round(m["w"] * LINES_NIGHT ** days, 3)
            self.minds[who] = [m for m in self.minds[who] if m["w"] >= GONE]
            if not self.minds[who]:
                del self.minds[who]
        for r in self.rules:          # a rule is kept longer than a line
            r["w"] = round(r["w"] * FEELING_NIGHT ** days, 3)
        self.rules = [r for r in self.rules if r["w"] >= GONE]
        for c in self.causes:        # a reason fades like the lines that said it
            c["w"] = round(c["w"] * LINES_NIGHT ** days, 3)
        self.causes = [c for c in self.causes if c["w"] >= GONE]
        # A guess about where I am fades if nobody says more.
        for k in list(self.frame_guess):
            self.frame_guess[k] = round(self.frame_guess[k] * GUESS_NIGHT ** days, 3)
            if self.frame_guess[k] < GONE:
                del self.frame_guess[k]
        for word, entry in self.dictionary.items():
            if word in self.seen_today:
                continue
            was = entry["weight"]
            entry["weight"] = round(was * self.pace(days, entry.get("keep", 0.0)), 3)
            if was >= FLOOR > entry["weight"]:
                faded.append(word)
            if word not in self.seen_today:
                self.drift_far(word, self.pace(days, entry.get("keep", 0.0)))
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
                self.place.pop(word, None)
            else:
                self.drift_far(word, self.pace(days, self.margin_keep.get(word, 0.0)))
                self.margin_weight[word] = round(w, 3)
        # Scenes: feeling fades slowly, line details fade fast.
        for s in self.scenes:
            s["feeling_weight"] = round(s["feeling_weight"] * FEELING_NIGHT ** days, 3)
            s["lines_weight"] = round(s["lines_weight"] * LINES_NIGHT ** days, 3)
            if s["lines_weight"] < GONE:
                s["lines"] = []
                s["claims"] = []
        self.scenes = [s for s in self.scenes if s["feeling_weight"] >= GONE]
        for w in list(self.place):
            if w not in self.seen_today and w not in self.dictionary \
                    and w not in self.margin and w[0].islower():
                self.drift_far(w, self.pace(days, 0.0))
        self.seen_today = set()
        self.links = {k: round(w * (0.7 ** days), 3)
                      for k, w in self.links.items()
                      if w * (0.7 ** days) >= 0.1}
        return faded, slipped

    TALK_FIELDS = ("scene", "scene_feeling", "scene_words", "scene_claims", "links", "place",
                   "relations", "props", "timeline", "before", "causes", "minds", "focus", "rules",
                   "acts", "counts", "last_count", "told", "told_tag", "vague", "more", "friends",
                   "weather", "here", "here_asked", "placenames", "name_seen", "persons", "names",
                   "own", "poss", "facing_wait", "known", "heading", "held_loc", "meant",
                   "instances", "ones", "arrows", "circled", "wonders", "last_event",
                   "last_person", "why_wait", "luna_state", "luna_life",
                   "weather_day", "doubts", "pending_doubt")

    def start_talk(self):
        if self._luna is not None:
            self.luna_state = self._luna.export_state()
        self._talk = {k: copy.deepcopy(getattr(self, k)) for k in self.TALK_FIELDS}
        self._talk_forgot = []
        self.pending_forget = None

    def forget_talk(self):
        """Take this talk back. Words and their meanings stay."""
        said, words = set(self.scene), list(self._talk_forgot)
        for k, v in self._talk.items():
            setattr(self, k, copy.deepcopy(v))
        self._luna = None
        self._undo = None
        for w, lines in self.margin_lines.items():
            self.margin_lines[w] = [l for l in lines if l not in said]
        for w in words:            # gone for good stays gone
            self.forget(w)
        self.start_talk()

    def ask_forget(self, ref, out):
        """"Forget it." is a thing just talked about. "Forget that." is the talk."""
        if ref == "that":
            if self._talk is None or not self.scene:
                out.append("  I cannot tell which talk that is")
                return
            self.pending_forget = {"by": self.speaker, "talk": True, "cands": []}
            out.append("Folly: Forget what we just talked about?")
            return
        places = {y for x, p, y in self.relations if x in self.focus}
        cands = [f for f in self.focus if f not in places] or list(self.focus)
        if not cands:
            out.append("  which word should I forget?")
            return
        self.pending_forget = {"by": self.speaker, "talk": False, "cands": cands}
        if len(cands) == 1:
            out.append(f"Folly: Forget the {cands[0]}?")
        else:
            out.append("Folly: The " + " or the ".join(cands) + "?")

    def answer_forget(self, name, text, out):
        """Only the next line, from the one who asked, can say yes."""
        ask, self.pending_forget = self.pending_forget, None
        t = text.strip().rstrip(".!").lower()
        if ask and name != ask["by"] and t in ("yes", "no"):
            out.append(f"  I asked {ask['by']}. Nothing is forgotten")
            return True
        if not ask or name != ask["by"]:
            return False
        if t == "no":
            out.append("  I keep it")
            return True
        word = None
        if t == "yes" and (ask["talk"] or len(ask["cands"]) == 1):
            if ask["talk"]:
                if self._talk is None:
                    out.append("  I cannot tell which talk that is")
                else:
                    self.forget_talk()
                    out.append("  forget that talk: gone (words stay)")
                return True
            word = ask["cands"][0]
        elif not ask["talk"]:
            picked = re.sub(r"^(?:yes, )?(?:the )?", "", t)
            word = picked if picked in ask["cands"] else None
        if word is None:
            return False           # something else was said: nothing is forgotten
        self.forget(word)
        out.append(f"  forget {word}: gone")
        return True

    def force_forget(self, inside, out):
        """[forget: a, b] / [forget: that]. It never guesses a word: "it" is refused."""
        self.pending_forget = None
        words = [w.strip().lower() for w in inside.split(",")]
        if not all(re.fullmatch(r"[a-z]+(?: [a-z]+)*", w) for w in words) or set(words) & {"it", "this", "them"}:
            out.append("  [forget: ...] needs words, like [forget: shogi]")
            return
        for w in words:
            if w != "that":
                out.append(f"[forget: {w}]")
                gone = self.forget(w)
                out.append("  gone" if gone else "  I do not know it")
            elif self._talk is None or not self.scene:
                out.append("[forget: that]")
                out.append("  I cannot tell which talk that is")
            else:
                self.forget_talk()
                out.append("[forget: that]")
                out.append("  that talk is gone (words stay)")

    # ----- told, then denied ------------------------------------------
    PREP_RE = r"on|in front of|in|under|behind|left of|right of|near|at|by"

    TEMPS = ("cold", "hot", "warm", "cool")

    def slot(self, w):
        return "temp" if w in self.TEMPS else "weather"

    def old_weather(self, out, slots=("weather", "temp")):
        """Yesterday's weather is not today's."""
        old = [(getattr(self, k), getattr(self, k + "_day")) for k in slots if getattr(self, k)]
        if not old or any(d is None or d >= self.day for _, d in old):
            return False
        n = self.day - max(d for _, d in old)
        out.append(f"  I do not know today. I was told it was {' and '.join(w for w, _ in old)} "
                   f"{n} day{'s' if n > 1 else ''} ago")
        return True

    def read_denial(self, text, out):
        """"Not" against a fact she holds. "now / any more", or an older day: it
        changed. The same day with no such word: she asks, she does not decide."""
        if text.endswith("?") or self.speaker == "Folly":
            return
        t = self._me(text.strip().rstrip(".!"))
        changed = bool(re.search(r" (?:any ?more|no longer|now)$| no longer ", t, re.I))
        t = re.sub(r" (?:any ?more|now|today)$", "", t, flags=re.I)
        t = re.sub(r" is no longer ", " is not ", t)
        t = re.sub(r" are no longer ", " are not ", t)
        low = t.lower()
        # said again the plain way: that settles it
        self.doubts = [d for d in self.doubts if low != d["yes"].lower()]
        fact = None
        m = re.match(r"^it is not ([a-z]+)$", low)
        if m and getattr(self, self.slot(m.group(1))) == m.group(1):
            w = m.group(1)
            fact = {"kind": "weather", "value": w, "yes": f"it is {w}",
                    "not": f"it is not {w}", "about": [w],
                    "ask": f"Is it {w}?", "old": getattr(self, self.slot(w) + "_day") != self.day}
        m = re.match(r"^(?:the )?([a-z]+) is not (" + self.PREP_RE + r") (?:the |a |an )?([a-z]+)$", low)
        if m:
            x, prep, y = self.stem(m.group(1)), m.group(2), self.stem(m.group(3))
            for r in self.relations:
                if [str(r[0]).lower(), r[1], str(r[2]).lower()] == [x, prep, y]:
                    told = self.told.get(f"rel|{r[0]}|{r[1]}|{r[2]}")
                    name = x.capitalize() if x in self.persons else f"the {x}"
                    fact = {"kind": "rel", "value": list(r), "yes": f"{name} is {prep} the {y}",
                            "not": f"{name} is not {prep} the {y}", "about": [x],
                            "ask": f"Is {name} {prep} the {y}?",
                            "old": bool(told) and told[0] < self.day}
        m = re.match(r"^([a-z]+) and ([a-z]+) are not friends$", low)
        if m:
            for a, b in self.friends:
                if {a.lower(), b.lower()} == set(m.groups()):
                    fact = {"kind": "friends", "value": [a, b], "yes": f"{a} and {b} are friends",
                            "not": f"{a} and {b} are not friends", "about": [a, b],
                            "ask": f"Are {a} and {b} friends?", "old": False}
        m = re.match(r"^(?:the )?([a-z]+) is not (" + "|".join(self.COMP) + r") than (?:the )?([a-z]+)$", low)
        if m:
            adj = self.COMP[m.group(2)]
            for a, j, b in self.more:
                if (a.lower(), j, b.lower()) == (m.group(1), adj, m.group(3)):
                    fact = {"kind": "more", "value": [a, j, b], "yes": f"{a} is {m.group(2)} than {b}",
                            "not": f"{a} is not {m.group(2)} than {b}", "about": [a, b],
                            "ask": f"Is {a} {m.group(2)} than {b}?", "old": False}
        if not fact:
            return
        if changed or fact.pop("old"):
            self.drop_fact(fact)
            out.append(f"  changed: {fact['not']} now")
            return True
        fact.pop("old", None)
        if fact not in self.doubts:
            self.doubts.append(fact)
        self.pending_doubt = fact
        out.append(f"Folly: {fact['ask']}")

    def drop_fact(self, fact):
        kind, v = fact["kind"], fact["value"]
        if kind == "weather":
            setattr(self, self.slot(v), None)
            setattr(self, self.slot(v) + "_day", None)
            self.weather_not = [v, self.day]     # told it is not so, today
        elif kind == "more":
            self.more = [r for r in self.more if list(r) != v]
        elif kind == "rel":
            self.relations = [r for r in self.relations if list(r) != v]
        else:
            self.friends = [f for f in self.friends if list(f) != v]
        self.doubts = [d for d in self.doubts if (d["kind"], d["value"]) != (kind, v)]

    def answer_doubt(self, text, out):
        """"Yes." keeps it, "No." lets it go. Anything else leaves it open."""
        fact, self.pending_doubt = self.pending_doubt, None
        t = text.strip().rstrip(".!").lower()
        if t == "yes":
            self.doubts = [d for d in self.doubts if d != fact]
            out.append(f"  settled: {fact['yes']}")
        elif t == "no" or (t == "it stopped" and fact["kind"] == "weather"):
            self.drop_fact(fact)
            out.append(f"  settled: {fact['not']}")
        else:
            return False
        return True

    def forget(self, word):
        """Forget a word for good. This is not fading."""
        inner = False
        if word in self.compounds:          # inside her it is one word
            del self.compounds[word]
            self.pairs.pop(word, None)
            inner = self.forget(word.replace(" ", ""))
        self.links = {k: w for k, w in self.links.items()
                      if word not in k.split("|")}
        if " " in word:           # "phone number": the lines between its words go too
            own = set(word.split()) | {"tag" + word.split()[0]}
            self.links = {k: w for k, w in self.links.items() if not set(k.split("|")) <= own}
        known = self.dictionary.pop(word, None) is not None
        if self._talk is not None and word not in self._talk_forgot:
            self._talk_forgot.append(word)
        self.props.pop(word, None)
        self.things.discard(word)
        whole = re.compile(rf"(?<![a-z]){re.escape(word)}(?![a-z])")
        self.counts.pop(word, None)
        self.rules = [r for r in self.rules
                      if not whole.search(r["when"]) and not whole.search(r["arg"])]
        gone = {e["text"] for e in self.timeline if whole.search(e["text"])}
        self.timeline = [e for e in self.timeline if e["text"] not in gone]
        self.before = [b for b in self.before if b[0] not in gone and b[1] not in gone]
        self.causes = [c for c in self.causes
                       if not whole.search(c["cause"]) and not whole.search(c["effect"])]
        for who in list(self.minds):
            self.minds[who] = [m for m in self.minds[who]
                               if not whole.search(m["text"])]
            if not self.minds[who]:
                del self.minds[who]
        self.mismatch.pop(word, None)
        self.denied.pop(word, None)
        if word in self.margin:
            known = True
            for d in (self.margin, self.margin_lines, self.margin_weight,
                      self.margin_keep):
                d.pop(word, None)
        # Gone for good: the word and the lines that said it leave the scenes too.
        self.seen_today.discard(word)
        self.place.pop(word, None)
        said = lambda t: bool(re.search(rf"(?<![a-z]){re.escape(word)}(?![a-z])", t.lower()))
        self.scene_words = [w for w in self.scene_words if w != word]
        self.scene_claims = [c for c in self.scene_claims if not said(self.claim_text(c))]
        for s in self.scenes:
            s["words"] = [w for w in s["words"] if w != word]
            s["lines"] = [l for l in s["lines"] if not said(l)]
            s["claims"] = [c for c in s["claims"] if not said(self.claim_text(c))]
        if self._forget_facts(word, said):
            known = True
        return known or inner

    def _forget_facts(self, word, said):
        """Take the word out of the room, people and memories too. True if it was there."""
        def has(x):
            if isinstance(x, str):
                return said(x)
            if isinstance(x, dict):
                return any(has(k) or has(v) for k, v in x.items())
            if isinstance(x, (list, tuple)):
                return any(has(v) for v in x)
            return False
        found = False
        for name in ("relations", "own", "poss", "facing_wait", "more", "last_named", "last_why", "usual", "friends", "arrows",
                     "vague", "told_tag", "acts", "persons", "names", "placenames", "talkers",
                     "known", "circled", "focus", "here_asked", "where_asked", "scene", "doubts"):
            old = getattr(self, name)
            new = [v for v in old if not has(v)]
            found = found or len(new) != len(old)
            setattr(self, name, new)
        for name in ("props", "counts", "held_loc", "meant", "minds", "instances", "heading",
                     "wonders", "told", "src", "name_seen", "place", "ones", "heard", "heard_with", "heard_in"):
            d = getattr(self, name)
            for k in [k for k in d if said(k.replace("|", " "))]:
                del d[k]
                found = True
        for thing, d in self.counts.items():
            for k in [k for k in d if said(k)]:
                del d[k]
                found = True
        for d in self.heard_with.values():
            d.pop(word, None)
        for attr in ("here", "last_person", "last_talker", "why_wait"):
            if has(getattr(self, attr)):
                setattr(self, attr, None)
        if has(self.last_count):
            self.last_count = None
        if has(self.last_event):
            self.last_event = None
        if has(self.pending_doubt):
            self.pending_doubt = None
        if has(self.weather):
            self.weather = self.weather_day = None
        if has(self.temp):
            self.temp = self.temp_day = None
        self._undo = None          # the old snapshot still holds the word
        if not self.is_luna:       # Luna heard the lines too
            self.luna().forget(word)
            for k in ("heard", "seen"):
                if word in self.luna_life.get(k, []):
                    self.luna_life[k].remove(word)
        return found

    def link(self, words):
        """Words seen together get a line. Together again, it grows."""
        ws = sorted(set(words))
        for i, a in enumerate(ws):
            for b in ws[i + 1:]:
                k = a + "|" + b
                self.links[k] = round(min(1.0, self.links.get(k, 0) + 0.3), 3)
                if a in self.place and b in self.place:
                    for i in range(3):
                        d = (self.place[b][i] - self.place[a][i]) * 0.05
                        self.place[a][i] = round(self.place[a][i] + d, 3)
                        self.place[b][i] = round(self.place[b][i] - d, 3)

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
            "when", "so", "we", "i", "you", "it", "the", "with", "in", "on",
            "at", "to"}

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
        while out and out[-1] in self.PREPS:
            out.pop()
        return " ".join(out)

    PREPS = {"of", "for", "in", "with", "by", "on", "at", "to", "from"}

    def kind_of(self, meaning):
        """The kind part, before of/for/...: board game of two -> board game."""
        out = []
        for w in meaning.split():
            if w in self.PREPS:
                break
            out.append(w)
        return " ".join(out)

    def head(self, meaning):
        """What kind of thing it is: the last word before "of", "for", ...
        board game -> game. sport of two people -> sport."""
        kind = []
        for w in meaning.split():
            if w in self.PREPS:
                break
            kind.append(w)
        return kind[-1] if kind else meaning

    def things_in(self, text):
        """How a word is recognised as a thing, not by a list:
        the shogi club -> club. after school -> school.
        in the club room -> room. give you flowers -> flowers.
        A word used like a thing gets a place in the room.
        A word never used like a thing stays air."""
        words = re.findall(r"[a-z]+", text.lower())
        found = []
        for i, w in enumerate(words):
            nxt = words[i + 1] if i + 1 < len(words) else None
            if not nxt:
                continue
            if w in THING_PREPS and nxt not in NOT_THING \
                    and nxt not in ("the", "a", "an"):
                if w not in ("to", "from") or nxt in self.things:
                    head, j = nxt, i + 2          # "in secure locked boxes": the head is the last plain word
                    while j < len(words) and j <= i + 3 and words[j] not in THING_PREPS \
                            and words[j] not in NOT_THING and words[j] not in NOUN_SIGNS \
                            and not (len(words[j]) > 3 and words[j].endswith(("ed", "ly"))):
                        head = words[j]
                        j += 1
                    found.append(head)
            if w in ("the", "a", "an", "my", "your"):
                j = i + 1
                last = None
                while j < len(words) and j <= i + 3 \
                        and words[j] not in THING_PREPS \
                        and words[j] not in NOT_THING:
                    last = words[j]
                    j += 1
                if last:
                    found.append(last)
            if w in ("give", "take", "have", "see", "hold"):
                cand = nxt
                if cand in ("you", "me", "him", "her") and i + 2 < len(words):
                    cand = words[i + 2]
                if cand not in BASIC:
                    found.append(cand)
        return [self.stem(w) for w in found
                if w not in NOT_THING and w not in NOUN_SIGNS and self.stem(w) not in NOT_THING]

    IRREGULAR = {"sprang": "spring", "leapt": "leap", "hung": "hang", "hid": "hide", "dug": "dig",
                 "stuck": "stick", "sank": "sink", "sunk": "sink", "slept": "sleep", "fought": "fight",
                 "bitten": "bite", "arisen": "arise", "arose": "arise", "snatched": "snatch",
                 "saw": "see", "gave": "give", "went": "go",
                 "came": "come", "said": "say", "took": "take",
                 "brought": "bring", "thought": "think", "knew": "know",
                 "met": "meet", "got": "get", "made": "make", "won": "win",
                 "lost": "lose", "ate": "eat", "ran": "run", "wrote": "write",
                 "seen": "see", "given": "give", "gone": "go", "taken": "take",
                 "known": "know", "written": "write", "eaten": "eat",
                 "became": "become", "grown": "grow", "grew": "grow",
                 "children": "child", "men": "man", "women": "woman",
                 "people": "people", "began": "begin", "begun": "begin",
                 "built": "build", "bought": "buy", "chose": "choose",
                 "chosen": "choose", "drew": "draw", "drawn": "draw",
                 "drove": "drive", "driven": "drive", "fell": "fall",
                 "fallen": "fall", "felt": "feel", "flew": "fly",
                 "found": "find", "forgot": "forget", "heard": "hear",
                 "held": "hold", "kept": "keep", "left": "leave",
                 "led": "lead", "paid": "pay", "sat": "sit", "sold": "sell",
                 "sent": "send", "spoke": "speak", "spoken": "speak",
                 "stood": "stand", "taught": "teach", "told": "tell",
                 "understood": "understand", "woke": "wake", "wore": "wear",
                 "worn": "wear", "broke": "break", "broken": "break",
                 "did": "do", "done": "do", "had": "have", "swam": "swim",
                 "swum": "swim", "sang": "sing", "sung": "sing"}

    def stem(self, word):
        """English grammar, not a list: rains/rained/raining are rain.
        internationalization is one word and stays one word."""
        if word in self.IRREGULAR:
            return self.IRREGULAR[word]
        cands = []
        if word.endswith("ies") and len(word) > 4:
            cands.append(word[:-3] + "y")
        if word.endswith("es"):
            cands.append(word[:-2])
        if word.endswith("s") and not word.endswith("ss"):
            cands.append(word[:-1])
        if word.endswith("ed"):
            cands += [word[:-2], word[:-1], word[:-3]]
        if word.endswith("ing"):
            cands += [word[:-3], word[:-3] + "e", word[:-4]]
        for c in cands:
            if c in BASIC or c in self.dictionary or c in self.things:
                return c
        return word

    # Where a thing sits from its anchor. x right, y front, z up.
    # Folly is the origin and faces front. English grammar is the room's grammar.
    DIRS = {"on": (0, 0, 0.4), "over": (0, 0, 0.4), "above": (0, 0, 0.4),
            "under": (0, 0, -0.4), "below": (0, 0, -0.4),
            "in": (0.05, 0.05, 0), "at": (0.3, 0, 0), "by": (0.4, 0, 0),
            "near": (0.4, 0, 0), "next to": (0.4, 0, 0),
            "behind": (0, -0.4, 0), "in front of": (0, 0.4, 0),
            "left of": (-0.4, 0, 0), "right of": (0.4, 0, 0)}
    SIDES = ("in front of", "behind", "left of", "right of")
    PREP_RE = ("in front of|next to|to the left of|to the right of|left of|"
               "right of|behind|above|below|under|over|near|by|on|in|at")

    def pname(self, w):
        """A name she knows is written as a name: john -> John."""
        return w.capitalize() if w in self.persons else w

    def anchor_of(self, word, speaker):
        """I and me are the one who speaks. You is Folly. Folly is the origin."""
        if word in ("i", "me", "we", "us"):
            return speaker or None
        if word == "folly" or (word == "you" and not self.page_mode):
            return "Folly"
        if word in ("you", "i", "me", "we", "us"):
            return None                 # a page says you and we to anyone: nobody she knows
        return self.pname(self.stem(word))

    # Irregular "done" forms: a closed set of English grammar, not a word list that grows.
    DONE = set("made found kept held seen known born grown written taken given driven thrown "
               "built sent bent spent shown drawn chosen broken stolen told said meant brought "
               "bought caught taught thought fed led read rose risen".split())

    def is_done_to(self, w):
        """A verb, not a thing: found, made, produced, floating."""
        return w in self.DONE or (w not in SEED_THINGS and (
            len(w) > 3 and w.endswith(("ed", "ing")) or len(w) > 4 and w.endswith("ly")))

    def is_modifier(self, text, end, y):
        """More of the same phrase follows: "in black holes", "in different ways".
        The head is not y. What follows y is a plain word (not a verb, not a
        small word, not time or a place word) when the phrase goes on."""
        nxt = re.match(r" ([a-z]+)", text[end:])
        if not nxt:
            return False
        n = nxt.group(1)
        if n in NOT_THING or self.stem(n) in NOT_THING or n in NOUN_SIGNS:
            return False                # a small word, a verb, a time: the phrase ends at y
        if len(n) > 3 and n.endswith(("ed", "ly")):
            return False                # a verb or an adverb follows: "the cup on the table fell"
        return True

    def air_noun(self, w):
        """role, change, effect, ...tion: how things are, not a thing in the room."""
        st = self.stem(w)
        if w in SEED_THINGS or st in SEED_THINGS:
            return False
        return w in AIR_NOUNS or st in AIR_NOUNS or (len(w) > 6 and w.endswith(AIR_ENDINGS))

    ADJ_ENDINGS = ("ic", "ical", "al", "ous", "ive", "ful", "less", "able", "ible", "est", "er", "y")

    def looks_like_thing(self, low, x, start, copula=False):
        """Is x (at low[start:]) a thing and not a verb, an adverb or a way things are?
        A word with the/a/my before it is a thing. A word she already knows as a
        thing is one. Any other bare word is not guessed: it stays in the margin."""
        if x in NOT_THING or self.stem(x) in NOT_THING or x in NOUN_SIGNS \
                or x in ("i", "me", "you", "we", "us", "it"):
            return False
        prev = re.findall(r"[a-z0-9']+", low[:start])
        d1 = prev[-1] if prev else ""
        d2 = prev[-2] if len(prev) > 1 else ""
        known = x in SEED_THINGS or self.stem(x) in SEED_THINGS or x in self.things or x in self.persons
        adj = d1 in ADJECTIVES or (len(d1) > 3 and d1.endswith(self.ADJ_ENDINGS))
        has_sign = d1 in NOUN_SIGNS or d1.isdigit() or (d2 in NOUN_SIGNS and adj)
        if d1 in VERB_SIGNS and not has_sign:
            return False                # "they occur in space": a verb, not a thing
        if not (has_sign or known or copula):
            return False
        if self.air_noun(x):
            return False                # "a role in memory", "a change in size"
        if x not in SEED_THINGS and len(x) > 5 and x.endswith("est"):
            return False                # "the largest in the world": a way things are
        if len(x) < 2 or (x not in SEED_THINGS and len(x) > 4 and x.endswith("ly")):
            return False                # a letter, an adverb
        if x in ADJECTIVES or x in COMPARATIVES:
            return False                # "the best in the world", "better at scene"
        return True

    def relations_in(self, text, speaker=""):
        """Prepositions place things: flowers on the table, book in the bag,
        a cup in front of me. Here is near Folly; there is far from her."""
        out = []
        for m in re.finditer(
                r"(?:the |a |an |my |your )?([a-z]+) "
                r"(?:is |are |was |sits |stands |lies )?"
                r"(" + self.PREP_RE + r") (?:the |a |an |my |your )?([a-z]+)"
                r"(?![a-z]*'s (?:left|right))",
                text.lower()):
            x, prep, y = m.groups()
            prep = prep.replace("to the ", "")
            if x in NOT_NAME or y in NOT_PLACE:
                continue
            if x in NOT_NAME or y in NOT_PLACE:
                continue
            copula = bool(text.lower()[m.end(1):m.start(2)].strip())
            if not self.looks_like_thing(text.lower(), x, m.start(1), copula):
                continue
            if self.is_done_to(x) or self.is_done_to(y) or self.stem(x) in DETS or x in DETS \
                    or self.is_modifier(text.lower(), m.end(), y):
                continue        # "is made by ...", "in black holes": not a thing and a place
            if (y in NOT_THING or self.stem(y) in NOT_THING) and y not in ("i", "me", "you", "we", "us"):
                continue
            if y not in ("i", "me", "you", "we", "us", "folly"):
                if self.air_noun(y) or y in ADJECTIVES or y in COMPARATIVES:
                    continue            # "in memory", "in size", "in relation": not a place
                ysign = re.findall(r"[a-z0-9']+", text.lower()[:m.start(3)])[-1:] or [""]
                yknown = y in SEED_THINGS or self.stem(y) in SEED_THINGS or y in self.things \
                    or y in self.persons or y in self.placenames or y in HOME.get("rooms", [])
                if not (ysign[0] in NOUN_SIGNS or yknown):
                    continue            # "in secure locked boxes", "in different ways": not guessed
                if prep in ("by", "over") and not (y in SEED_THINGS or self.stem(y) in SEED_THINGS
                                                    or y in self.persons or y in self.placenames):
                    continue            # "a piece by performer", "music over course": by who, over what
            anchor = self.anchor_of(y, speaker)
            if anchor:
                rel = [self.pname(self.stem(x)), prep, anchor]
                out.append(rel)
                if y in ("i", "me", "you", "we", "us") and prep in self.SIDES:
                    self._own_new.append(rel)       # in front of me: my front
        # on John's left / on my left / to your right: from that person's side
        for m in re.finditer(
                r"(?:the |a |an )?([a-z]+) (?:is |are |sits |stands |lies )?(?:on|to|at) "
                r"(my|your|[a-z]+'s) (left|right)\b", text.lower()):
            x, owner, side = m.groups()
            if not self.looks_like_thing(text.lower(), x, m.start(1), True):
                continue
            if owner == "my":
                who = speaker or None
            elif owner == "your":
                who = "Folly"
            else:
                who = owner[:-2]
                if who not in self.persons:
                    self.persons.append(who)
                who = self.pname(who)
            if who:
                rel = [self.pname(self.stem(x)), side + " of", who]
                out.append(rel)
                self._own_new.append(rel)
                self._poss_new.append(rel)
        for m in re.finditer(r"(?:the |a |an )?([a-z]+) (?:is|are) (here|there)\b",
                             text.lower()):
            x, where = m.groups()
            if self.looks_like_thing(text.lower(), x, m.start(1), True):
                out.append([self.stem(x), "near" if where == "here" else "far from",
                            "Folly"])
        return out

    # ----- where am I? A guess from what is said, like a person would.
    def guess_place(self, text):
        """A kitchen and a table: probably a house. Not decided, only weighed."""
        if self.frame_kind:
            return
        words = {self.stem(w) for w in re.findall(r"[a-z]+", text.lower())}
        for kind, items in KINDS.items():
            if kind in self.frame_asked:
                continue
            n = len(words & set(items))
            if n:
                self.frame_guess[kind] = round(
                    min(1.0, self.frame_guess.get(kind, 0.0) + GUESS_STEP * n), 3)

    def read_place_sentence(self, text, out):
        """This is a house. / This is not a house. / We are in a house."""
        q = re.match(r"Is this an? ([a-z]+)\?$", text)
        if q:                      # asked in the talk: do not ask it again
            k = self.stem(q.group(1))
            if k in KINDS and k not in self.frame_asked:
                self.frame_asked.append(k)
            out.append(f"  ask this: is it a {k}")
            return True
        q = re.match(r"Is this ([A-Z][a-z]+)\?$", text)
        if q:
            n = q.group(1).lower()
            if n not in self.here_asked:
                self.here_asked.append(n)
            out.append(f"  ask this: is it {n}")
            return True
        m = re.match(r"(?:This is|We are in|I am in|Here is) (not )?([A-Z][a-z]+)\.?$", text)
        if m and m.group(2).lower() not in BASIC and m.group(2).lower() not in self.persons \
                and m.group(2) != "Folly":
            n = m.group(2).lower()
            if n not in self.placenames:
                self.placenames.append(n)
            if m.group(1):
                if n not in self.here_asked:
                    self.here_asked.append(n)
                if self.here == n:
                    self.here = None
                out.append(f"  not here: this is not {n}")
            else:
                self.here = n
                up = self.up_chain(n)
                out.append(f"  here: this is {n}" + (f", in " + ", in ".join(up[1:]) if len(up) > 1 else ""))
            return True
        m = re.match(r"(?:This|Here) is (not )?an? ([a-z]+)\.?$", text) or \
            re.match(r"(?:We|I) (?:am|are) (?:in|at) (?:the |a |an )?([a-z]+)\.?$", text)
        if not m:
            return False
        g = m.groups()
        neg, kind = (g[0], g[1]) if len(g) == 2 else (None, g[0])
        kind = self.stem(kind)
        if kind not in KINDS:
            return False
        if neg:
            self.frame_guess.pop(kind, None)
            if kind not in self.frame_asked:
                self.frame_asked.append(kind)
            out.append(f"  not here: this is not a {kind}")
        else:
            self.frame_kind = kind
            self.frame_guess.pop(kind, None)
            out.append(f"  here: this is a {kind}. I can expect: "
                       + ", ".join(KINDS[kind]))
        return True

    def unplaced(self):
        """Things said to be somewhere by another thing, but never put
        anywhere themselves. Folly does not know where they are."""
        told = {x for x, p, y in self.relations}
        out = []
        # Only when she is picturing a room: told, or a strong guess.
        picturing = self.frame_kind or any(
            w >= GUESS_ASK for w in self.frame_guess.values())
        if not picturing:
            return out
        for x, p, y in self.relations:
            if y != "Folly" and y[0].islower() and y not in told and y not in out \
                    and y not in self.where_asked and y in self.things:
                out.append(y)
        return out

    def is_known(self, w):
        return w == "Folly" or w in self.known

    def heading_of(self, p):
        """Which way a person faces: [x, y], or None if she does not know.
        Folly faces front. Someone who speaks to her faces her.
        Someone told to face a thing faces it."""
        if p == "Folly":
            return [0.0, 1.0]
        h = self.heading.get(p)
        target = None
        if h and "toward" in h:
            target = h["toward"]
        elif p in self.talkers:
            target = "Folly"
        if not target or not self.is_known(p):
            return None
        if target != "Folly" and not self.is_known(target):
            return None
        a = self.place.get(p)
        b = [0.0, 0.0, 0.0] if target == "Folly" else self.place.get(target)
        if not a or not b:
            return None
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        return [dx / n, dy / n] if n > 1e-6 else None

    def side_of(self, x, p):
        """left / right / front / behind of x, from the side of person p. None if unknown."""
        h = self.heading_of(p)
        if h is None or not self.is_known(x) or not self.is_known(p):
            return None
        a = [0.0, 0.0] if p == "Folly" else self.place[p][:2]
        r = [self.place[x][0] - a[0], self.place[x][1] - a[1]]
        left = r[0] * -h[1] + r[1] * h[0]
        front = r[0] * h[0] + r[1] * h[1]
        if abs(left) >= abs(front):
            return "left" if left > 0 else "right"
        return "front" if front > 0 else "behind"

    def place_relation(self, x, prep, y):
        """Put x where the preposition says, from its anchor y.
        If the anchor itself is not known, x is only as known as y:
        no invented direction is shown. When y becomes known, so does x."""
        if y == "Folly":
            a = [0.0, 0.0, 0.0]
        else:
            if y not in self.place:
                self.come_near(y)          # a radius to keep, not a direction told
            a = self.place[y]
        if prep == "far from":
            self.put(x, 3.5)               # far, but which way is not said
            return
        v = self.DIRS.get(prep, (0.3, 0.2, 0))
        if [x, prep, y] in self.own and prep in self.SIDES:
            h = self.heading_of(y)           # from y's own side, not mine
            if h is None and [x, prep, y] in self.poss:
                if y != "Folly" and [x, prep, y] not in self.facing_wait:
                    self.facing_wait.append([x, prep, y])
                return                       # she asks which way y faces
            lf = (-h[1], h[0]) if h else None
            v = None if h is None else {"in front of": (h[0] * 0.4, h[1] * 0.4, 0),
                 "behind": (-h[0] * 0.4, -h[1] * 0.4, 0),
                 "left of": (lf[0] * 0.4, lf[1] * 0.4, 0),
                 "right of": (-lf[0] * 0.4, -lf[1] * 0.4, 0)}[prep]
            if v is None:
                v = self.DIRS.get(prep, (0.3, 0.2, 0))   # no way known: the room's way
        if y == "Folly" and prep == "near":
            v = (0.0, 0.5, 0.0)          # near me: just in front
        self.place[x] = [round(a[i] + v[i], 3) for i in range(3)]
        if self.is_known(y) and x not in self.known:
            self.known.append(x)
            # Anything put by x is now known too.
            for a2, p2, y2 in list(self.relations):
                if y2 == x and a2 not in self.known:
                    self.place_relation(a2, p2, x)

    # ----- what a thing is like: The cup is red. The big cup. -----
    ADJ = "|".join(sorted(VALUE_OF, key=len, reverse=True))

    def props_in(self, text):
        """[thing, kind, value, not] from "The cup is red." and "the big red cup"."""
        low = text.lower()
        # "the station in Kashiwa is big": the station is big, not Kashiwa
        low = re.sub(r"\b([a-z]+) (?:in|at|on|near|by|under) (?:the |a |an )?[a-z]+(?= (?:is|are) )", r"\1", low)
        out = []
        for m in re.finditer(r"(?:the |a |an |my |your )?([a-z]+) (?:is|are) (not )?(" + self.ADJ + r")\b", low):
            x, neg, v = m.groups()
            if x not in NOT_THING and x not in VALUE_OF and x != "it":
                out.append([self.stem(x), VALUE_OF[v], v, bool(neg)])
        for m in re.finditer(r"(?:the |a |an |my |your )?([a-z]+) (?:is|are) (?:" + self.ADJ + r")((?: or (?:" + self.ADJ + r"))+)\b", low):
            x = m.group(1)           # "red or blue": both stay, as hypotheses
            if x not in NOT_THING and x not in VALUE_OF and x != "it":
                for v in re.findall(r"or (" + self.ADJ + r")", m.group(2)):
                    out.append([self.stem(x), VALUE_OF[v], v, False])
        for m in re.finditer(r"(?:the|a|an|my|your) ((?:(?:" + self.ADJ + r") )+)([a-z]+)", low):
            adjs, x = m.groups()
            if x in NOT_THING or x in VALUE_OF:
                continue
            for v in adjs.split():
                out.append([self.stem(x), VALUE_OF[v], v, False])
        return out

    def set_prop(self, x, kind, v, neg, out):
        d = self.props.setdefault(x, {}).get(kind)
        if neg:
            if d and v in d["cands"]:
                d["cands"].remove(v)
                d["value"] = d["cands"][0] if len(d["cands"]) == 1 else None
                d["asked"] = False
                out.append(f"  not so: the {x} is not {v}")
                if not d["cands"]:
                    del self.props[x][kind]
            else:
                out.append(f"  not so: the {x} is not {v}")
            return
        if d is None:
            self.props[x][kind] = {"value": v, "cands": [v], "asked": False}
            out.append(f"  the {x} is {v}")
        elif v in d["cands"]:
            if d["asked"] and len(d["cands"]) > 1:
                d["cands"], d["value"] = [v], v          # the answer settles it
                out.append(f"  settled the {x} is {v}")
            d["asked"] = d["asked"] and len(d["cands"]) > 1
        else:
            d["cands"].append(v)
            d["value"], d["asked"] = None, False
            out.append(f"  wait. the {x} is " + " or ".join(d["cands"]) + "?")

    def prop_question(self, x, kind, cands):
        return f"Is the {x} " + " or ".join(cands) + "?"

    # ----- before and after: what happened, and in which order -----
    DAYS = {"yesterday": -1, "today": 0, "tomorrow": 1}

    def clause(self, text):
        """The event in a clause: no ending, no order word, no day word."""
        t = re.sub(r"[.!?,]+$", "", text.strip().lower())
        t = re.sub(r"^(?:then|next|first),? ", "", t)
        t = re.sub(r"\b(yesterday|today|tomorrow)\b,? ?", "", t).strip(" ,")
        return re.sub(r" +", " ", t)

    def day_of(self, text):
        for w, d in self.DAYS.items():
            if re.search(r"\b" + w + r"\b", text.lower()):
                return self.day + d
        return self.day

    def event(self, text, day=None):
        key = self.clause(text)
        if not key:
            return None
        day = self.day_of(text) if day is None else day
        for e in self.timeline:
            if e["text"] == key and e["day"] == day:
                e["w"] = 1.0
                return key
        self.timeline.append({"text": key, "day": day, "w": 1.0})
        return key

    def find(self, text):
        """The event that a clause is about: exact, else the one that contains it."""
        key = self.clause(text)
        for e in self.timeline:
            if e["text"] == key:
                return e
        for e in self.timeline:
            if key and (key in e["text"] or e["text"] in key):
                return e
        return None

    def before_chain(self, a, b):
        """a before b by what was said: days, then told order words (they compose)."""
        if a["day"] != b["day"]:
            return a["day"] < b["day"]
        seen, queue = {a["text"]}, [a["text"]]
        while queue:
            cur = queue.pop(0)
            for x, y in self.before:
                if x == cur and y not in seen:
                    if y == b["text"]:
                        return True
                    seen.add(y)
                    queue.append(y)
        return None

    def order_in(self, text, out):
        """then / after / before in a sentence. They are told, so they are kept."""
        t = re.sub(r"[.!?]+$", "", text.strip().lower())
        pair = None
        m = re.match(r"^(?:then|next),? (.+)$", t)
        if m and self.last_event:
            pair = (self.last_event, m.group(1))
        for pat, order in ((r"^(.+), then (.+)$", (1, 2)),
                           (r"^after (.+?), (.+)$", (1, 2)),
                           (r"^before (.+?), (.+)$", (2, 1)),
                           (r"^(.+?) after (.+)$", (2, 1)),
                           (r"^(.+?) before (.+)$", (1, 2))):
            m = re.match(pat, t)
            if m and len(m.group(1).split()) >= 2 and len(m.group(2).split()) >= 2:
                pair = (m.group(order[0]), m.group(order[1]))
                break
        if not pair:
            k = self.event(text)
            self.last_event = k
            return
        a = self.event(pair[0], self.day_of(text))
        b = self.event(pair[1], self.day_of(text))
        self.last_event = b
        if a and b and a != b and [a, b] not in self.before:
            self.before.append([a, b])
            out.append(f"  order: {a} before {b}")

    # ----- why: because and so make a chain of reasons -----
    AUX = {"do", "does", "did", "the", "a", "an", "why", "is", "am", "are",
           "was", "were", "to", "it"}

    def content(self, text):
        return {self.stem(w) for w in re.findall(r"[a-z]+", text.lower())} \
            - self.AUX - set(self.DAYS)

    def cause_in(self, text, out):
        """A because B / Because B, A / A, so B. The reason is kept as told."""
        t = re.sub(r"[.!?]+$", "", text.strip().lower())
        pair = None
        if self.why_wait:                       # the answer to her own "Why ...?"
            m = re.match(r"^(?:because )(.+)$", t)
            if m and "," not in t:
                cause = self.clause(m.group(1))
                if cause:
                    self.causes.append({"cause": cause, "effect": self.why_wait, "w": 1.0})
                    self.why_wait = None
                    return
        if re.search(r"[\u201c\u201d\"\u2018;:]", t) or len(t.split()) > 40:
            return                  # quoted talk, a list, a run-on: not one reason and one effect
        # "A, so B" and "A so I B": so starts a clause. "so huge that", "so much", "so far",
        # "so that", "so as to" are not a reason.
        NOT_REASON = r"(?!(?:far|much|many|long|on|that|as|well|called|to|very|more|less|good|bad|big|small)\b)"
        SUBJ = r"(?=(?:i|you|he|she|it|we|they|the|my|this|that|there|people|some|many)\b)"
        for pat, order in ((r"^because (.+?), (.+)$", (1, 2)),
                           (r"^(.+?),? because (.+)$", (2, 1)),
                           (r"^(.+?), so " + NOT_REASON + r"(.+)$", (1, 2)),
                           (r"^(.+?) so " + SUBJ + r"(.+)$", (1, 2))):
            m = re.match(pat, t)
            if m and len(m.group(1).split()) >= 2 and len(m.group(2).split()) >= 1 \
                    and not (order == (1, 2) and "so " in pat
                             and len(m.group(2).split()) < 2):
                pair = (self.clause(m.group(order[0])), self.clause(m.group(order[1])))
                break
        if not pair or not pair[0] or not pair[1]:
            return
        if any(re.match(r"^(?:that|of|as|for|than|which|who)\b", c) or len(c.split()) < 2 for c in pair):
            return                  # "because of this", "so that ...": a phrase, not a clause with a reason
        self.last_why = [pair[1]]
        for c in self.causes:
            if c["cause"] == pair[0] and c["effect"] == pair[1]:
                c["w"] = 1.0
                return
        self.causes.append({"cause": pair[0], "effect": pair[1], "w": 1.0})

    def reasons(self, clause, depth=0, seen=None):
        """Why a clause: its causes, and their causes (a chain, not a list)."""
        seen = seen or set()
        want = self.content(clause)
        out = []
        for c in self.causes:
            ec = self.content(c["effect"])
            if want and want <= ec and c["cause"] not in seen:
                seen.add(c["cause"])
                sub = self.reasons(c["cause"], depth + 1, seen) if depth < 3 else []
                out.append((c["cause"], sub))
        return out

    def effects(self, clause, depth=0, seen=None):
        seen = seen or set()
        want = self.content(clause)
        out = []
        for c in self.causes:
            cc = self.content(c["cause"])
            if want and want <= cc and c["effect"] not in seen:
                seen.add(c["effect"])
                sub = self.effects(c["effect"], depth + 1, seen) if depth < 3 else []
                out.append((c["effect"], sub))
        return out

    def chain_text(self, items):
        parts = []
        for text, sub in items:
            parts.append(text + (f" ({self.chain_text(sub)})" if sub else ""))
        return "; ".join(parts)

    def ask_why(self, text, out):
        """Why do I not go today? / What happened because I am tired?"""
        if text == "Why?":
            got = self.reasons(self.last_why[0]) if self.last_why else []
            if len(got) > 1:
                out.append("Folly: " + " or ".join(c for c, _ in got) + "?")
            else:
                out.append("  because " + self.chain_text(got) if got else "  I was told no reason")
            return True
        m = re.match(r"Why (.+)\?$", text)
        if m:
            got = self.reasons(re.sub(r"\byou\b", "folly", m.group(1))) or \
                self.reasons(re.sub(r"\byou\b", "i", m.group(1)))
            out.append("  because " + self.chain_text(got) if got
                       else f"  I do not know the reason: {m.group(1)}")
            if not got:
                self.why_wait = self.clause(re.sub(r"^(?:do|does|did|is|are) ", "", re.sub(r"\byou\b", "i", m.group(1))))
            return True
        m = re.match(r"What happened because (.+)\?$", text)
        if m:
            got = self.effects(m.group(1))
            out.append("  so " + self.chain_text(got) if got
                       else f"  I do not know what came of {m.group(1)}")
            return True
        return False

    # ----- other minds: what John wants, thinks, knows, said. Not mine. -----
    MIND_RE = (r"^(I|You|He|She|[A-Z][a-z]+) (do not |does not |did not |don't |doesn't )?"
               r"(want|wants|think|thinks|believe|believes|know|knows|said|say|says)\b ?(?:that )?(.*)$")
    KIND = {"want": "want", "wants": "want", "think": "think", "thinks": "think",
            "believe": "think", "believes": "think", "know": "know", "knows": "know",
            "said": "say", "say": "say", "says": "say"}
    VERB = {"want": "wants", "think": "thinks", "know": "knows", "say": "said"}

    def who(self, word):
        """I is who speaks, you is Folly, he and she are the last person named."""
        if word == "I":
            return self.speaker
        if word == "You":
            return "Folly"
        if word in ("He", "She"):
            return self.last_person
        return word

    def is_mind(self, sentence):
        m = re.match(self.MIND_RE, sentence.strip().rstrip(".!"))
        if not m:
            return None
        subj, neg, verb, rest = m.groups()
        if subj not in ("I", "You", "He", "She") and (subj.lower() in BASIC):
            return None
        if not rest and self.KIND[verb] != "say":
            return None
        if subj not in ("I", "You") and subj.endswith("s") and self.KIND[verb] in ("want", "think", "know", "say"):
            return None         # "Scientists think": many, not one named person
        return subj, bool(neg), self.KIND[verb], rest.strip()

    def read_mind(self, text, out):
        """John wants to win. / Mary thinks the cup is in the box. /
        Mary does not know where it is. They are hers: not Folly's facts."""
        r = self.is_mind(text)
        if not r:
            return False
        subj, neg, kind, rest = r
        who = self.who(subj)
        if not who:
            return False
        mine = subj == "I" and kind == "want" and not neg   # a wish: the claim says it
        if subj not in ("I", "You", "He", "She"):
            self.last_person = who
            if who.lower() not in self.persons:
                self.persons.append(who.lower())
        elif who != "Folly":
            self.last_person = who if subj == "I" else self.last_person
        raw_rest = rest
        rest = self.clause(rest)
        entry = {"kind": kind, "text": rest, "neg": neg, "w": 1.0}
        inner = self.is_mind(raw_rest) if kind in ("think", "know", "say") else None
        if inner:                       # a mind inside a mind: Mary thinks John thinks ...
            isubj, ineg, ikind, irest = inner
            iwho = self.who(isubj)
            if iwho and iwho != who:
                entry["of"], entry["kind2"] = iwho, ikind
                entry["neg2"], entry["text2"] = ineg, self.clause(irest)
        known = self.minds.setdefault(who, [])
        for m in known:
            if m["kind"] == kind and m["text"] == rest and m["neg"] == neg:
                m["w"] = 1.0
                return not mine
        known.append(entry)
        if entry.get("of"):
            self.last_person = entry["of"]
            v2 = ("does not " if entry["neg2"] else "") + (
                {"want": "want", "think": "think", "know": "know", "say": "say"}[entry["kind2"]])
            out.append(f"  {who} {'thinks' if kind == 'think' else kind + 's'}: "
                       f"{entry['of']} {v2}{'s' if not entry['neg2'] else ''} {entry['text2']}"
                       f" (their idea of {entry['of']}, not mine)")
            own = [e for e in self.minds.get(entry["of"], []) if e["kind"] == entry["kind2"]
                   and "of" not in e]
            if own:
                same = any(self.content(e["text"]) == self.content(entry["text2"]) for e in own)
                out.append(f"    {entry['of']}'s own: " + "; ".join(e["text"] for e in own)
                           + ("" if same else " (not the same)"))
            else:
                out.append(f"    I do not know what {entry['of']}'s own mind says")
            return not mine
        if not mine:                                    # a wish is already said by the claim
            if kind == "say":
                v = "did not say" if neg else "said"
            else:
                v = f"does not {kind}" if neg else self.VERB[kind]
            out.append(f"  {who} {v}: {rest} (hers, not mine)" if who != "Folly"
                       else f"  {who} {v}: {rest}")
        return not mine

    def ask_mind(self, text, out):
        """What does Mary want? / Does Mary know X? / Where does Mary think
        the cup is? / Who wants X? / Where is the cup? (mine)"""
        m = re.match(r"What (?:does|did|do) ([A-Za-z]+) (want|think|know|say)\?$", text)
        if m:
            who = self.who(m.group(1) if m.group(1) in ("I", "You") else m.group(1))
            who = who or m.group(1)
            k = m.group(2)
            got = [e["text"] for e in self.minds.get(who, [])
                   if e["kind"] == k and not e["neg"]]
            out.append(f"  {who} {self.VERB[k]}: " + "; ".join(got) if got
                       else f"  I do not know what {who} {'said' if k == 'say' else k + 's'}")
            return True
        m = re.match(r"Where does ([A-Z][a-z]+) (?:think|believe) ([A-Z][a-z]+) thinks? "
                     r"(?:the |a |an )?([a-z]+) is\?$", text)
        if m:
            who, of, x = m.group(1), m.group(2), self.stem(m.group(3))
            for e in self.minds.get(who, []):
                if e.get("of") == of and e.get("kind2") == "think" and not e["neg2"]:
                    for a, prep, b in self.relations_in(e["text2"]):
                        if a == x:
                            out.append(f"  {who} thinks {of} thinks the {x} is {prep} {b} (their idea of {of}, not mine)")
                            return True
            out.append(f"  I do not know where {who} thinks {of} thinks the {x} is")
            return True
        m = re.match(r"What does ([A-Z][a-z]+) (think|know|believe) ([A-Z][a-z]+) (thinks|knows|wants|believes)\?$", text)
        if m:
            who, of, k2 = m.group(1), m.group(3), self.KIND[m.group(4)]
            got = [e["text2"] for e in self.minds.get(who, []) if e.get("of") == of and e.get("kind2") == k2]
            out.append(f"  {who} thinks {of} {m.group(4)}: " + "; ".join(got) + f" (their idea of {of})" if got
                       else f"  I do not know what {who} thinks {of} {m.group(4)}")
            return True
        m = re.match(r"Does ([A-Z][a-z]+) (know|think) what ([A-Z][a-z]+) (wants|thinks|knows)\?$", text)
        if m:
            who, of, k2 = m.group(1), m.group(3), self.KIND[m.group(4)]
            got = [e["text2"] for e in self.minds.get(who, []) if e.get("of") == of and e.get("kind2") == k2]
            out.append(f"  yes: {who} {m.group(2)}s {of} {m.group(4)} " + "; ".join(got) if got
                       else f"  I do not know if {who} {m.group(2)}s. I was not told")
            return True
        m = re.match(r"Where does ([A-Z][a-z]+) (think|believe) (?:the |a |an )?([a-z]+) is\?$", text)
        if m:
            who, x = m.group(1), self.stem(m.group(3))
            for e in self.minds.get(who, []):
                if e["kind"] == "think" and not e["neg"]:
                    for a, prep, b in self.relations_in(e["text"]):
                        if a == x:
                            out.append(f"  {who} thinks the {x} is {prep} {b} (hers, not mine)")
                            return True
            out.append(f"  I do not know where {who} thinks the {x} is")
            return True
        m = re.match(r"Where are we\?$", text)
        if m:
            if self.here:
                up = self.up_chain(self.here)
                out.append("  in " + ", in ".join(up) + self.stale("here"))
            else:
                out.append("  I do not know where we are")
            return True
        m = re.match(r"Are we in ([A-Z][a-z]+)\?$", text)
        if m:
            n = m.group(1).lower()
            if not self.here:
                out.append(f"  I do not know if we are in {n}. I do not know where we are")
            elif n in self.up_chain(self.here):
                out.append(f"  yes: " + " in ".join(["we are"] + self.up_chain(self.here)[:self.up_chain(self.here).index(n) + 1]))
            else:
                out.append(f"  I do not know if we are in {n}. We are in {self.here}")
            return True
        m = re.match(r"(Who|What) is (in|on|at|under|by|behind|near|next to) (?:the |a |an )?([A-Za-z]+)\?$", text)
        if m:
            kw, prep, y = m.group(1), m.group(2), self.stem(m.group(3).lower())
            got = [a for a, p, b in self.relations if b == y and p == prep
                   and ((a.lower() not in self.persons) == (kw == "What"))]
            out.append("  " + ", ".join(sorted(set(g.capitalize() if kw == "Who" else g for g in got)))
                       if got else f"  I do not know {kw.lower()} is {prep} the {y}")
            return True
        m = re.match(r"Where is (?:the |a |an )?([A-Za-z]+)\?$", text)
        if m:
            x = self.stem(m.group(1).lower())
            if x in self.placenames:
                up = self.up_chain(x)
                out.append("  " + " in ".join(up) if len(up) > 1
                           else f"  I do not know where {x} is")
                return True
            got = [f"{a} {p} {b}" + self.stale(f"rel|{a}|{p}|{b}")
                   for a, p, b in self.relations if a.lower() == x]
            seen_b, frontier = {x}, [r[2] for r in self.relations if r[0].lower() == x]
            while frontier:                  # the box it is in is somewhere too
                b = frontier.pop(0)
                if b in seen_b:
                    continue
                seen_b.add(b)
                for a2, p2, b2 in self.relations:
                    if a2 == b:
                        got.append(f"{a2} {p2} {b2}")
                        frontier.append(b2)
            out.append("  " + "; ".join(got) if got else f"  I do not know where the {x} is")
            return True
        m = re.match(r"Does ([A-Z][a-z]+) (know|think|want) (?:that )?(.+)\?$", text)
        if m:
            who, k, claim = m.groups()
            want = self.content(claim)
            mine = [e for e in self.minds.get(who, []) if e["kind"] == k]
            for e in mine:
                if want and want <= self.content(e["text"]):
                    out.append(f"  {'no' if e['neg'] else 'yes'}: {who} "
                               f"{'does not ' if e['neg'] else ''}{k}{'' if e['neg'] else 's'} "
                               f"{e['text']}")
                    return True
            # Not told. Folly does not suppose that Mary knows what Folly knows.
            out.append(f"  I do not know if {who} {k}s that. I was not told")
            return True
        m = re.match(r"Who (wants|thinks|knows) (.+)\?$", text)
        if m:
            k = self.KIND[m.group(1)]
            want = self.content(m.group(2))
            got = [w for w, es in self.minds.items() for e in es
                   if e["kind"] == k and not e["neg"] and want <= self.content(e["text"])]
            out.append("  " + ", ".join(sorted(set(got))) if got else "  I do not know who")
            return True
        return False

    # ----- training: grow by reading. The text is not kept, only counts -----
    TRAIN_CAND = 3      # seen this many times, and not known: a basic-word candidate
    NEIGHBOURS = 4      # a word keeps only a few known words it sat next to

    def _deriv_known(self, w):
        """bigger, fastest, slowly: a known word with er / est / ly on it.
        Only for counting what to read next; stem() is not touched."""
        for suf in ("est", "er", "ly"):
            if w.endswith(suf) and len(w) > len(suf) + 2:
                b = w[:-len(suf)]
                for c in (b, b + "e", b[:-1] if b[-1] == b[-2:-1] else b,
                          b[:-1] + "y" if b.endswith("i") else b):
                    if c in BASIC or c in self.dictionary:
                        return True
        return False

    def is_known_word(self, w):
        return (self._deriv_known(w) or w in BASIC or w in self.dictionary or w in self.things
                or self.stem(w) in BASIC or self.stem(w) in self.dictionary
                or self.stem(w) in self.things)

    def train(self, text):
        """Read a long text for growth. Nothing of the text is stored: only how
        often an unknown word came up, which known words it sat next to, and
        in how many readings. Names in the middle of a sentence are not asked."""
        text, _ = tag_secrets(text, self.vault)
        text = same_words(expand_short(text))
        # file headers (Title: / Source: / URL: ...) and == headings == are not prose
        text = "\n".join(l for l in text.splitlines()
                         if not re.match(r"^(Title|Source|URL|License|Retrieved):", l)
                         and not re.match(r"^\s*=+.*=+\s*$", l))
        text = re.sub(r"https?://\S+", " ", text)
        sentences = [x for x in re.split(r"(?<=[.!?])\s+|\n+", text) if x.strip()]
        seen_here = set()
        k = u = 0
        for sent in sentences:
            toks = re.findall(r"[A-Za-z][A-Za-z-]*", sent)
            for i, tok in enumerate(toks):
                if len(tok) < 2 or (i > 0 and tok[0].isupper()) or tok in ("th", "st", "nd", "rd"):
                    continue                       # names are not asked about
                w = tok.lower().strip("-")
                if self.is_known_word(w) or w in NAMES_SKIP:
                    k += 1
                    continue
                u += 1
                self.heard[w] = self.heard.get(w, 0) + 1
                seen_here.add(w)
                near = self.heard_with.setdefault(w, {})
                for j in (i - 2, i - 1, i + 1, i + 2):
                    if 0 <= j < len(toks):
                        n = toks[j].lower()
                        if self.is_known_word(n) and n not in SMALL_STOP:
                            near[n] = near.get(n, 0) + 1
                if len(near) > self.NEIGHBOURS * 3:   # keep the most seen only
                    keep = sorted(near.items(), key=lambda kv: -kv[1])[:self.NEIGHBOURS]
                    self.heard_with[w] = dict(keep)
        for w in seen_here:
            self.heard_in[w] = self.heard_in.get(w, 0) + 1
        rc = self.reading
        rc["readings"] += 1
        rc["sentences"] += len(sentences)
        rc["known"] += k
        rc["unknown"] += u
        return len(sentences), k, u

    def candidates(self, top=20):
        """Often seen, not known: maybe a basic word. Most seen first."""
        rows = [(w, n) for w, n in self.heard.items() if n >= self.TRAIN_CAND]
        rows.sort(key=lambda kv: (-kv[1], kv[0]))
        out = []
        for w, n in rows[:top]:
            near = sorted(self.heard_with.get(w, {}).items(), key=lambda kv: -kv[1])
            out.append(f"  {w} ({n}, in {self.heard_in.get(w, 1)} readings)"
                       + (": with " + ", ".join(a for a, _ in near[:self.NEIGHBOURS]) if near else ""))
        return out

    # ----- the board, written back: fixed shapes only -----
    def board_mermaid(self):
        """What she understood, as a Mermaid board a person can mark. Relations
        are arrows with a word; a circle is the thing we talk about; an arrow
        with no word is still open."""
        L = ["graph LR"]
        for a, p, b in self.relations:
            L.append(f"  {a} -->|{p.replace(' ', '_')}| {b}")
        for r in self.arrows:
            L.append(f"  {r['a']} -->|{r['means']}| {r['b']}" if r["means"] else f"  {r['a']} --> {r['b']}")
        for x in self.circled:
            L.append(f"  {x}(({x}))")
        return "\n".join(L) + "\n"

    # ----- position: chew a raw page before it is packed into an AI -----
    def chew(self, raw):
        """Read raw page text (tags allowed). Keep what is meant: things,
        places, relations, who thinks what, reasons, order. What is not
        understood stays as margin. Meaning is compressed, not tokens."""
        raw, _ = tag_secrets(raw, self.vault)
        text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"&[a-z]+;", " ", text)
        text = re.sub(r"[ \t]+", " ", text)
        sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+|\n+", text) if len(x.split()) >= 3]
        before = {k: len(getattr(self, k)) for k in ("things", "relations", "minds", "causes", "timeline", "before")}
        words_in = sum(len(x.split()) for x in sents)
        lines = ["Hi Folly."] + [f"Page: {x}" for x in sents if x[-1] in ".!?"] + ["Later."]
        self.page_mode = True
        try:
            out = self.run("\n".join(lines)).splitlines()
        finally:
            self.page_mode = False
        kept = {k: len(getattr(self, k)) - before[k] for k in before}
        meant = sum(max(v, 0) for v in kept.values())
        return {"sentences": len(sents), "words": words_in, "kept": kept,
                "meant": meant, "margin": len(self.margin), "out": out}

    # ----- inward verbs: wonder, ponder, review ---------------------
    EXCL = ("on", "in", "under", "at")

    def wonder_about(self, text, unknown, out):
        """An unknown word after a verb she knows: maybe it is that kind of thing.
        Only a guess in her head; it helps her ask better."""
        low = text.lower().rstrip(".!? ")
        for verb, kind in FRAMES:
            for m in re.finditer(r"\b" + verb + r" ((?:the |a |an |my |your )?[a-z]+(?: [a-z]+)?)", low):
                np_words = m.group(1).split()
                while np_words and np_words[0] in ("the", "a", "an", "my", "your"):
                    np_words.pop(0)
                for stop in ("and", "with", "in", "on", "at", "to", "of", "for"):
                    if stop in np_words:
                        np_words = np_words[:np_words.index(stop)]
                if not np_words:
                    continue
                head = self.stem(np_words[-1])
                if head in unknown and head not in self.dictionary:
                    w = self.wonders.setdefault(head, {"text": kind, "n": 0})
                    if w["n"] == 0:
                        out.append(f"  wonder: {head} is maybe {kind}")
                    w["n"] += 1
        return

    def check_held(self, x, prep, y, text, out):
        """The same thing in two places: do not choose. Hold both, and ask."""
        if re.search(r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|many|some|all|both|there are|are)\b|\d", text.lower()):
            return                      # counts of a kind, not one thing in two places
        if prep not in self.EXCL or re.search(r"\b(?:move|moves|moved|put|puts|carry|carries|carried|take|takes|took)\b", text.lower()):
            return
        h = self.held_loc.get(x)
        if h and h["asked"] and [prep, y] in h["cands"]:      # the answer settles it
            others = [c for c in h["cands"] if c != [prep, y]]
            self.relations = [r for r in self.relations
                              if not (r[0] == x and [r[1], r[2]] in others)]
            del self.held_loc[x]
            out.append(f"  settled: the {x} is {prep} the {y} (not: "
                       + ", ".join(f"{p} the {b}" for p, b in others) + ")")
            return
        old = [[p, b] for a, p, b in self.relations
               if a == x and p in self.EXCL and [p, b] != [prep, y] and b != y
               and not self.derive(y, "in", b) and not self.derive(b, "in", y)]
        if old:
            cands = (h["cands"] if h else []) + [c for c in old if not h or c not in h["cands"]]
            if [prep, y] not in cands:
                cands.append([prep, y])
            self.held_loc[x] = {"cands": cands, "asked": h["asked"] if h else False}
            if not h or len(h["cands"]) != len(cands):
                out.append(f"  ponder: the {x} is " + " or ".join(f"{p} the {b}" for p, b in cands)
                           + ". I keep both")

    def describe_one(self, key):
        """bottle -> the red one; bottletwo -> the second one (or its color)."""
        thing = self.instances.get(key, {}).get("thing", key)
        for kind, d in self.props.get(key, {}).items():
            if d.get("value"):
                return f"the {d['value']} one"
        n = self.instances.get(key, {}).get("n", 1)
        return "the first one" if n == 1 else "the second one"

    def which_do_you_mean(self, thing, out):
        keys = [thing] + sorted(k for k, v in self.instances.items() if v["thing"] == thing)
        if len(keys) < 2:
            return
        self.meant[thing] = {"cands": keys}
        out.append(f"  open: which {thing}? " + " or ".join(self.describe_one(k) for k in keys) + ". I keep both")

    def settle_meant(self, text, out):
        """"The red one." / "I mean the blue one." / "The second bottle." settles it."""
        m = re.match(r"^(?:I mean |Yes, )?(?:the )?([a-z]+) one\.?$", text, flags=re.I) or \
            re.match(r"^(?:I mean )?the (second|first) ([a-z]+)\.?$", text, flags=re.I)
        if not m:
            return False
        for thing, d in list(self.meant.items()):
            for k in d["cands"]:
                label = self.describe_one(k)
                if (m.re.groups == 1 and label == f"the {m.group(1).lower()} one") or \
                   (m.re.groups == 2 and label == f"the {m.group(1).lower()} one"
                    and self.stem(m.group(2).lower()) == thing):
                    del self.meant[thing]
                    self.focus = [k]
                    out.append(f"  settled: you mean {label} ({thing})")
                    return True
        return False

    # Why a candidate is held. told: someone said it. guessed: she made it up
    # from a frame. undecided: it was drawn or asked, and nobody said which.
    # "seen" is for a sensor; she has none, so she never says she saw it.
    def pondering(self):
        items = []
        for r in self.arrows:
            if r["means"] is None:
                items.append(f"the arrow {r['a']} to {r['b']}: join or move or look [undecided]")
        for t, d in self.meant.items():
            items.append(f"which {t}: " + " or ".join(self.describe_one(k) for k in d["cands"]) + " [undecided]")
        for x, h in self.held_loc.items():
            items.append(f"the {x}: " + " or ".join(f"{p} the {b}" for p, b in h["cands"]) + " [told]")
        for x, kinds in self.props.items():
            for kind, d in kinds.items():
                if len(d["cands"]) > 1:
                    items.append(f"the {x}: " + " or ".join(d["cands"]) + " [told]")
        for w, d in self.mismatch.items():
            items.append(f"{w}: " + " or ".join(self.said_kind(c) for c in d["cands"]) + " [told]")
        for w, d in self.wonders.items():
            if w in self.margin:
                items.append(f"{w}: maybe {d['text']} [guessed]")
        return items

    def review(self):
        """Look back before sleeping. A guess that is not needed any more goes."""
        lines = []
        for w in list(self.wonders):
            if w in self.dictionary:
                lines.append(f"  review: let go of: {w} is maybe {self.wonders[w]['text']}"
                             f" ({w} is known now)")
                del self.wonders[w]
            elif w not in self.margin:
                del self.wonders[w]
        for x in list(self.held_loc):
            here = [c for c in self.held_loc[x]["cands"]
                    if [x, c[0], c[1]] in self.relations]
            if len(here) < 2:
                del self.held_loc[x]
                lines.append(f"  review: let go of: the {x} in two places (only one is left)")
        return lines

    # ----- facts of the room fade too: told, used, or forgotten -------
    def room_facts(self):
        """Every fact of the room, as key -> value: relations, properties,
        counts, and where she is."""
        facts = {}
        for a, p, b in self.relations:
            facts[f"rel|{a}|{p}|{b}"] = "1"
        for x, kinds in self.props.items():
            for kind, d in kinds.items():
                facts[f"prop|{x}|{kind}"] = str(d.get("value")) + str(d.get("cands"))
        for thing, d in self.counts.items():
            for where, n in d.items():
                facts[f"count|{thing}|{where}"] = str(n)
        if self.here:
            facts["here"] = self.here
        return facts

    def renew_facts(self, text):
        """A fact told, changed, or mentioned today is fresh today."""
        words = set(re.findall(r"[a-z]+", text.lower()))
        words |= {self.thing_word(w) for w in words}
        facts = self.room_facts()
        for key, val in facts.items():
            kind, *parts = key.split("|")
            asked = text.strip().endswith("?")
            mentioned = (kind == "rel" and ((parts[0] in words and parts[2] in words)
                                            or (asked and (parts[0] in words or parts[2] in words)))) \
                or (kind in ("prop", "count") and parts[0] in words) \
                or (kind == "here" and val in words)
            t = self.told.get(key)
            if t is None or t[1] != val or mentioned:
                self.told[key] = [self.day, val]
        for key in [k for k in self.told if k not in facts]:
            del self.told[key]

    def age(self, key):
        t = self.told.get(key)
        return self.day - t[0] if t else 0

    def stale(self, key):
        n = self.age(key)
        return f" (I was told {n} days ago)" if n >= UNSURE_DAYS else ""

    def forget_old_facts(self):
        """A fact nobody mentioned for FORGET_DAYS leaves the room. Fading is
        not deleting a word: the word stays, the where and what it was does not."""
        gone = []
        for key, (day, _) in list(self.told.items()):
            if self.day - day < FORGET_DAYS:
                continue
            kind, *parts = key.split("|")
            if kind == "rel":
                self.relations = [r for r in self.relations if r != parts]
                gone.append(f"{parts[0]} {parts[1]} {parts[2]}")
            elif kind == "prop":
                self.props.get(parts[0], {}).pop(parts[1], None)
                gone.append(f"{parts[0]} {parts[1]}")
            elif kind == "count":
                self.counts.get(parts[0], {}).pop(parts[1], None)
                gone.append(f"how many {parts[0]} on {parts[1]}")
            elif kind == "here":
                self.here = None
                gone.append("where we are")
            del self.told[key]
        return gone

    # ----- place names and what is inside what ------------------------
    MOVE_VERBS = (r"went|go|goes|going|gone|come|came|comes|coming|walk|walked|walks|run|ran|runs|travel|"
                  r"travelled|traveled|fly|flew|flies|move|moved|moves|return|returned|returns|head|headed|"
                  r"drive|drove|sail|sailed|visit|visited|visits|arrive|arrived|arrives|back")
    # A name is a place when it is said where something is (in, at, near, inside) or where
    # someone goes (went to). "said to Dorothy", "to the Fox", "Michael's spoon" are not places.
    NAME_PATTERNS = (r"\b([A-Z][a-z]+) is (?:in|at|near|inside) ([A-Z][a-z]+)",
                     r"\b(?:in|at|near|inside) ([A-Z][a-z]+)",
                     r"\b(?:" + MOVE_VERBS + r") (?:in)?to ([A-Z][a-z]+)",
                     r"\b(?:came|come|comes|moved|returned|flew|travelled|traveled|left) from ([A-Z][a-z]+)",
                     r"(?:^|(?<=[.!?] ))(?:This is|We are in|I am in|Here is) ([A-Z][a-z]+)(?=[.!?]?(?: |$))")
    AT_PEOPLE = {"look", "looked", "looks", "looking", "stare", "stared", "gaze", "gazed", "glance", "glanced",
                 "smile", "smiled", "laugh", "laughed", "shout", "shouted", "point", "pointed", "aim", "aimed",
                 "wave", "waved", "bark", "barked", "snap", "snapped", "growl", "growled", "yell", "yelled",
                 "glare", "glared", "frown", "frowned", "grin", "grinned", "nod", "nodded", "wink", "winked",
                 "sprang", "spring", "leapt", "leaped", "rushed", "dash", "hissed", "snarled", "surprised",
                 "angry", "annoyed", "amazed", "astonished", "puzzled", "set", "told", "talking", "talk",
                 "spoke", "speak", "said", "say", "says", "gave", "give", "given", "handed", "hand", "sent",
                 "send", "wrote", "write", "belonged", "belong", "belongs", "thanks", "thanked", "listened"}
    PLACE_TAILS = {"city", "town", "village", "station", "prefecture", "county", "province", "island", "islands",
                   "bay", "river", "lake", "mountain", "mountains", "park", "street", "road", "school",
                   "university", "airport", "castle", "state", "country", "district", "ward", "beach", "sea"}

    SPEECH_RE = re.compile(r"\b([A-Z][a-z]+) (?:said|asked|replied|answered|cried|shouted|whispered|"
                           r"thought|laughed|smiled|nodded|growled|snarled|called)\b")

    def register_people(self, text):
        """A name that says, asks or thinks is a person (not a place)."""
        for m in self.SPEECH_RE.finditer(text):
            w = m.group(1).lower()
            if re.search(r"\b(?:the|a|an|The|A|An) $", text[:m.start(1)]):
                continue                # "the Fox said": a kind of animal in a fable, not a name
            if w in BASIC or w in NOT_NAME or w == "folly" or w in self.persons or w in self.placenames \
                    or w.endswith("s"):
                continue
            self.persons.append(w)

    def register_names(self, text):
        """Kashiwa is in Chiba. We went to Kashiwa. A name used as a place is a
        place name: not a word to ask about, and something to place."""
        for pat in self.NAME_PATTERNS:
            for m in re.finditer(pat, text):
                for g in m.groups():
                    w = g.lower()
                    if w in self.persons or w in BASIC or w == "folly" or w in NOT_NAME:
                        continue
                    g_at = m.end() if g == m.groups()[-1] else None
                    if re.match(r"[\u2019']s\b", text[m.end():]) or re.match(r" (?:and|or) [A-Z][a-z]+[\u2019']s\b", text[m.end():]):
                        continue        # "Michael's spoon", "John and Michael's minds": a person
                    before = [x.lower() for x in re.findall(r"[A-Za-z]+", text[:m.start(m.lastindex)])[-4:]]
                    if any(x in self.AT_PEOPLE for x in before[-3:-1]) or (before and before[-1] in self.AT_PEOPLE):
                        continue        # "looked at Dorothy", "a piteous look at Mowgli": at a person, not in a place
                    vb = re.findall(r"[A-Za-z]+", text[:m.start(m.lastindex)])[-3:]
                    if re.match(r"(?:came|come|comes|coming) to", m.group(0).lower()) and any(
                            self.air_noun(x.lower()) for x in vb[:-2]):
                        continue        # "a notion came to Bagheera": it came into his mind, not to a place
                    cw = re.findall(r"[A-Za-z]+", text[:m.start(m.lastindex)])
                    if len(cw) > 1 and cw[-2][0].isupper() and cw[-2].lower() not in BASIC:
                        continue        # "The Mice in Council": a title in capitals, not a place
                    if text[m.end():m.end() + 1].isalpha() or w.endswith(("formes", "idae", "inae", "aves", "ptera", "oidea")):
                        continue        # "CpG", a kind of animal in Latin: not a place
                    nxt = re.match(r" ([A-Za-z]+)", text[m.end():])
                    if nxt and nxt.group(1) == "of":
                        continue        # "Battle of Cunaxa", "Tower of Pisa": a title, not a place
                    if re.match(r"\.\s", text[m.end():]) and w in NOT_NAME:
                        continue
                    if (len(w) > 5 and w.endswith(("ism", "ity"))) or (nxt and (
                            nxt.group(1)[0].isupper() or (
                                nxt.group(1).lower() not in self.PLACE_TAILS
                                and nxt.group(1) not in NOT_THING
                                and self.stem(nxt.group(1)) not in NOT_THING
                                and not nxt.group(1).endswith(("ed", "ly"))))):
                        continue        # "in British history", "in African languages": the phrase goes on
                    if w not in self.placenames:
                        self.placenames.append(w)
                    self.name_seen[w] = self.name_seen.get(w, 0) + 1

    def mark_names(self, text):
        """A capital word inside a sentence is a name (Annabel, Neil): she does
        not ask what it is. A capital word that starts a sentence and has a
        verb after it is a name too ("Neil went home"), unless "X is a ...",
        which teaches a word."""
        toks = re.findall(r"[A-Za-z]+|[.!?]", text)
        start = True
        for i, t in enumerate(toks):
            if t in ".!?":
                start = True
                continue
            low = t.lower()
            nxt = toks[i + 1].lower() if i + 1 < len(toks) else ""
            if t[0].isupper() and low not in BASIC and low not in self.names \
                    and low not in self.persons and low not in self.placenames and low != "folly" \
                    and low not in NOT_NAME:
                if not start:
                    self.names.append(low)
                elif nxt not in ("is", "are", "was", "were", "", "a", "an") \
                        and (nxt in BASIC or self.stem(nxt) in BASIC):
                    self.names.append(low)
            start = False

    def up_chain(self, name):
        """kashiwa in chiba in japan: follow "in" upward."""
        chain, seen = [name], {name}
        while True:
            nxt = next((b for a, p, b in self.relations if a == chain[-1] and p == "in"
                        and b not in seen), None)
            if not nxt:
                return chain
            chain.append(nxt)
            seen.add(nxt)

    # ----- it, this, that: pointing words ----------------------------
    WEATHER = {"rain", "rains", "rained", "snow", "snows", "snowed", "is", "was"}

    def kind_keys(self, thing):
        return [thing] + sorted(k for k, v in self.instances.items() if v["thing"] == thing)

    def resolve_refs(self, text, out):
        """it = the thing just talked about. this cup is the nearer one,
        that cup the farther one. If she cannot tell, she says so."""
        notes = []

        def show(k):
            return self.pretty(k)

        def near_far(m):
            which, noun = m.group(1).lower(), m.group(2).lower()
            if noun == "one":
                cands = [f for f in self.focus if f in self.place]
                pool = sorted(set(cands), key=lambda k: self._radius(k) or 9)
            else:
                thing = self.thing_word(noun)
                if thing not in self.things and thing not in self.instances:
                    return m.group(0)
                pool = [k for k in self.kind_keys(thing) if k in self.place]
            if not pool:
                notes.append(f"  {which} {noun}: I do not know which one")
                return m.group(0)
            pool.sort(key=lambda k: self._radius(k) or 9)
            pick = pool[0] if which == "this" else pool[-1]
            notes.append(f"  {which} {noun} = the {show(pick)}")
            return pick

        parts = re.split(r"(?<=[.!?]) +", text)
        keep = [bool(re.match(self.RULE_RE, x.strip().rstrip("."), re.I)) for x in parts]
        parts = [x if k else re.sub(r"\b(this|that) (one|[a-z]+)\b", near_far, x, flags=re.I)
                 for x, k in zip(parts, keep)]
        text = " ".join(parts)

        def it(m):
            if not self.focus:
                if not re.search(r"(?i)\bit (?:is )?(?:not )?(?:" + "|".join(self.WEATHER) + r")\b", m.string):
                    notes.append("  it: I do not know what it is")
                return m.group(0)
            notes.append(f"  it = the {show(self.focus[0])}")
            pre = m.group(1)
            the = "the " if re.search(r"(?:move|moves|moved|put|puts|take|takes|paint|paints|carry|carries) $", pre) else ""
            return pre + the + self.focus[0]

        # only where "it" is a thing: it is red / it is on the table / move it / is it red
        parts = re.split(r"(?<=[.!?]) +", text)
        text = " ".join(x if re.match(self.RULE_RE, x.strip().rstrip("."), re.I)
                        else self._it_sub(x, it) for x in parts)
        for n in notes:
            out.append(n)
        return text

    def _it_sub(self, text, it):
        pats = [r"(^|, |and |then |\. )(?:It|it)(?= (?:is|are) (?:not )?(?:" + self.ADJ + r"|on|in|at|under|by|near)\b)",
                r"((?:move|moves|moved|put|puts|take|takes|paint|paints|carry|carries) )it\b",
                r"(\bIs )it(?= (?:" + self.ADJ + r")\b)",
                r"((?:Where|What \w+) (?:is|are) )it\b"]
        for pat in pats:
            text = re.sub(pat, it, text)
        return text

    def update_focus(self, world):
        """What the last sentence was about, subject first."""
        found = []
        for sent in self.split(world):
            if sent.strip().endswith("?"):
                continue
            ents = [x for x, k, v, n in self.props_in(sent)]
            ents += [x for x, p, y in self.relations_in(sent)]
            ents += [y for x, p, y in self.relations_in(sent)
                     if y != "Folly" and y[0].islower()]
            ents += [w for w in self.things_in(sent) if w not in self.persons]
            ents = [e for e in ents if e and e[0].islower() and e not in NOT_THING]
            seen = []
            for e in ents:
                if e not in seen:
                    seen.append(e)
            if seen:
                found = seen
        if found:
            self.focus = found[:4]

    # ----- rules and acts: When / If ..., put / ask / do ... -----
    ACTS = ("put", "ask", "do", "say")       # what she may do herself
    RULE_RE = (r"^(?:When|If|Whenever) (.+?), (put|ask|do|say|take|bring|go|come|stay|wear|open|close|"
               r"call|use|turn|wash|wait) (.+)$")

    def room_names_in(self, text):
        """"your room" is room 2, "the living room" is living: said the way they are said."""
        for room, say in HOME["say"].items():
            if say.lower() != f"the {room}":
                text = re.sub(r"\b" + re.escape(say) + r"\b", room, text, flags=re.I)
        return text

    def oclock_in(self, text):
        """3 o'clock is a time: 3:00. Not the two words o and clock."""
        return re.sub(r"\b(\d{1,2}) o'clock\b", r"\1:00", text, flags=re.I)

    QUANT = r"(half|some|many|most|a few|few|several|none|not all|a lot)"

    def vague_in(self, text, out):
        """"Half of the cups are red", "a few cups", "the ball is kind of red": not a
        sure fact about one thing. Kept as it was said; nothing is made exact."""
        keep = []
        for sent in re.split(r"(?<=[.!?])\s+", text):
            m = re.match(r"^" + self.QUANT + r" of the ([a-z]+) (?:is|are) ([a-z]+)\.?$", sent, flags=re.I)
            if m:
                amt, thing, prop = m.group(1).lower(), self.stem(m.group(2).lower()), m.group(3).lower()
                self.vague.append({"what": thing, "how": amt + " of the " + self.plural(thing, 2),
                                   "prop": prop})
                out.append(f"  {amt} of the {self.plural(thing, 2)} are {prop} (not every {thing})")
                continue
            m = re.match(r"^There (?:is|are) " + self.QUANT + r" ([a-z]+)\.?$", sent, flags=re.I)
            if m:
                amt, thing = m.group(1).lower(), self.stem(m.group(2).lower())
                self.vague.append({"what": thing, "how": amt, "prop": None})
                out.append(f"  {amt} {self.plural(thing, 2)} (I do not know exactly how many)")
                continue
            m = re.match(r"^(?:The |A |An )?([a-z]+) (?:is|are) (kind of|sort of|a bit|a little|sorta) ([a-z]+)\.?$", sent, flags=re.I)
            if m:
                thing, how, prop = self.stem(m.group(1).lower()), m.group(2).lower(), m.group(3).lower()
                self.vague.append({"what": thing, "how": how, "prop": prop})
                out.append(f"  the {thing} is {how} {prop} (not exactly)")
                continue
            keep.append(sent)
        return " ".join(keep)

    def vague_answer(self, thing):
        found = [v for v in self.vague if v["what"] == thing and v["prop"]]
        if not found:
            return None
        v = found[-1]
        return (f"  I do not know exactly: {v['how']} {v['prop']}" if v["how"] in ("kind of", "sort of", "a bit", "a little", "sorta")
                else f"  I do not know about this {thing}: {v['how']} are {v['prop']}")

    def negate_clause(self, c):
        """it rains -> it does not rain; the door opens -> the door does not open;
        the cup is red -> the cup is not red."""
        c = c.strip()
        if re.search(r"\b(is|are|am) ", c):
            return re.sub(r"\b(is|are|am) ", r"\1 not ", c, count=1)
        w = c.split()
        if len(w) >= 2:
            base = self.stem(w[-1].lower())
            if base == w[-1].lower() and w[-1].endswith("s"):
                base = w[-1][:-1]
            return " ".join(w[:-1] + ["does not", base])
        return c

    def unless_to_if(self, text):
        """Unless it rains, ... = If it does not rain, ..."""
        return re.sub(r"\b[Uu]nless ([^,]+), ", lambda m: "If " + self.negate_clause(m.group(1)) + ", ", text)

    def cond_state(self, cond):
        """What the condition says about the room, if it is about the room:
        [("prop", thing, kind, value, neg) or ("rel", x, prep, y, neg)]. [] if it is an event."""
        low = cond.lower()
        items = [("prop", x, kind, v, neg) for x, kind, v, neg in self.props_in(low)]
        neg = bool(re.search(r"\b(?:is|are) not\b", low))
        items += [("rel", a, p, b, neg) for a, p, b in self.relations_in(low)]
        return items

    def cond_holds(self, items):
        for it in items:
            if it[0] == "prop":
                _, x, kind, v, neg = it
                d = self.props.get(x, {}).get(kind)
                cur = d["value"] if d else None
                if neg and not (cur and cur != v):
                    return False
                if not neg and cur != v:
                    return False
            else:
                here = [it[1], it[2], it[3]] in self.relations
                if here == it[4]:
                    return False
        return bool(items)

    def cond_alts(self, cond):
        """A or B and C -> [[A], [B, C]]: any of the ways, each all together."""
        return [[a.strip() for a in alt.split(" and ") if a.strip()]
                for alt in cond.split(" or ") if alt.strip()]

    def cond_now(self, rule, text):
        """Is the whole condition true now? Returns (true, items of what held).
        What happens is remembered until the rest of its "and" happens too."""
        seen = rule.setdefault("seen", [])
        held, ok_any = [], False
        for alt in self.cond_alts(rule["when"]):
            ok = True
            items_here = []
            for atom in alt:
                items = self.cond_state(atom)
                if items:
                    if not self.cond_holds(items):
                        ok = False
                    items_here += items
                else:
                    want = self.content(atom)
                    if text is not None and want and want <= self.content(text) and atom not in seen:
                        seen.append(atom)
                    if atom not in seen:
                        ok = False
            if ok:
                ok_any, held = True, items_here
                break
        return ok_any, held

    def read_rule(self, text, out):
        """When it rains, do take a bike. If the cup is red, put it on the table.
        A condition can say not, and, or."""
        t = text.strip().rstrip(".")
        m = re.match(self.RULE_RE, t, re.I)
        if not m:
            return False
        cond, kind, arg = self.clause(m.group(1)), m.group(2).lower(), m.group(3).strip()
        if kind not in self.ACTS:                 # kept as told; she does not act on it
            arg, kind = f"{kind} {arg}", "told"
        for r in self.rules:
            if r["when"] == cond and r["kind"] == kind and r["arg"] == arg:
                r["w"] = 1.0
                return True
        rule = {"when": cond, "kind": kind, "arg": arg, "w": 1.0, "state": False, "seen": []}
        now, items = self.cond_now(rule, None)
        rule["state"] = now
        self.rules.append(rule)
        out.append(f"  rule: when {cond}: {kind} {arg}")
        if now:                            # already true: do it now, once
            self.fire(rule, items, out)
        return True

    def fire(self, rule, items, out):
        rule["w"] = 1.0
        kind, arg = rule["kind"], rule["arg"]
        because = rule["when"]
        if kind == "told":
            out.append(f"  you told me: when {because}, {arg}")
            return
        subject = next((it[1] for it in items), None)
        if kind == "put":
            m = re.match(r"^(?:the |my )?([a-z]+) (on|in|under|by|to|onto|into) "
                         r"(?:the |a |an )?([a-z]+)$", arg)
            if not m:
                out.append(f"  rule: I do not know how to put: {arg}")
                return
            x = subject if m.group(1) == "it" else self.thing_word(m.group(1))
            if not x:
                out.append(f"  rule: I do not know what it is: {arg}")
                return
            out.append(f"  rule fires: {because}, so I put the {x} {m.group(2)} the {m.group(3)}")
            self.move_thing(x, self.CHANGE_PREP[m.group(2)], self.pname(self.stem(m.group(3))), out)
            did = f"folly put the {x} {m.group(2)} the {m.group(3)}"
        elif kind == "ask":
            q = arg[0].upper() + arg[1:]
            out.append(f"  rule fires: {because}, so I ask")
            out.append(f"Folly: {q}?")
            did = f"folly ask {arg}"
        elif kind == "say":
            out.append(f"  rule fires: {because}, so I say")
            out.append(f"Folly: {arg[0].upper() + arg[1:]}.")
            did = f"folly say {arg}"
        else:
            out.append(f"  rule fires: {because}, so I do: {arg}")
            did = f"folly do {arg}"
        self.acts.append({"what": did, "why": because, "day": self.day})
        self.causes.append({"cause": because, "effect": did, "w": 1.0})

    def run_rules(self, text, out):
        """After a sentence: rules about what happened, and rules about the room.
        A rule fires when its whole condition turns true, not while it stays true."""
        for rule in self.rules:
            now, items = self.cond_now(rule, text)
            if now and not rule["state"]:
                self.fire(rule, items, out)
                if rule["seen"]:           # what happened is spent; the room stays
                    rule["seen"] = []
                    now = bool(self.cond_now(rule, None)[0])
            rule["state"] = now

    def ask_rules(self, text, out):
        m = re.match(r"^(?:Please )?[Ff]orget the rules?(?: about (?:the )?([a-z ]+?))?\.?$", text)
        if m:
            about = m.group(1)
            keep, drop = [], []
            for r in self.rules:
                hay = (r["when"] + " " + str(r["arg"])).lower()
                (drop if not about or all(self.stem(w) in hay or w in hay for w in about.split()) else keep).append(r)
            self.rules = keep
            out.append(f"  forgot {len(drop)} rule" + ("" if len(drop) == 1 else "s")
                       + (f" about {about}" if about else "")
                       if drop else f"  I have no rule about {about or 'that'}")
            return True
        if re.match(r"^What rules do you have\?$", text):
            out.append("  " + "; ".join(f"when {r['when']}: {r['kind']} {r['arg']}" for r in self.rules)
                       if self.rules else "  I have no rules")
            return True
        if re.match(r"^What did you do\?$", text):
            out.append("  " + "; ".join(a["what"] + f" (because {a['why']})" for a in self.acts)
                       if self.acts else "  I did nothing")
            return True
        return False

    # ----- same after change: moved, painted, and another one -----
    def name_instances(self, text):
        """Another cup is a second cup, with a name of its own. "The other
        cup" and "the second cup" are that one. "The cup" stays the first."""
        def sub(m):
            word, thing = m.group(1).lower(), self.thing_word(m.group(2))
            mine = [k for k, v in self.instances.items() if v["thing"] == thing]
            if word == "one":
                # "Two bottles are ... One bottle is red. One bottle is blue.":
                # the first one is the bottle, the next one is a second bottle.
                if sum(self.counts.get(thing, {}).values()) < 2:
                    return m.group(0)
                if not self.ones.get(thing):
                    self.ones[thing] = 1
                    return thing
                n = len(mine) + 2
                if n - 1 >= self.ones.get(thing, 0) + len(mine) and n <= 9:
                    key = thing + NUM_NAME[n]
                    self.instances[key] = {"thing": thing, "n": n}
                    self.ones[thing] += 1
                    return key
                return m.group(0)
            if word in ("another", "a second"):
                n = len(mine) + 2
                key = thing + NUM_NAME[n]
                self.instances[key] = {"thing": thing, "n": n}
                return key
            if word in ("the second", "the other") and mine:
                return sorted(mine)[0]
            if word == "the first" and mine:
                return thing
            return m.group(0)
        return re.sub(r"\b(one|another|a second|the second|the other|the first) ([a-z]+)\b",
                      sub, text, flags=re.I)

    def pretty(self, line):
        for pair, one in self.compounds.items():
            if one:
                line = line.replace(pair.replace(" ", ""), pair)
        """cuptwo is the second cup, for people."""
        for w, t in self.TAG_SAY.items():
            line = line.replace(w, t)
        for room, say in HOME["say"].items():
            if room not in say:                    # roomtwo is "your room"
                line = re.sub(r"\b(?:the )?" + room + r"\b", say, line)
            else:                                   # living: "in living" is "in the living room"
                line = re.sub(r"\b(in|at|to|near|from|of|through) " + room + r"\b(?! room)", r"\1 " + say, line)
        for key, v in self.instances.items():
            line = re.sub(r"\bthe " + key + r"\b", f"the {NUM_NAME[v['n']].replace('two','second').replace('three','third')} {v['thing']}", line)
            line = re.sub(r"\b" + key + r"\b", f"{NUM_NAME[v['n']].replace('two','second').replace('three','third')} {v['thing']}", line)
        return line

    CHANGE_PREP = {"to": "at", "onto": "on", "into": "in", "on": "on", "in": "in",
                   "under": "under", "by": "by"}

    def move_thing(self, x, prep, dest, out):
        new = [x, prep, dest]
        old = [r for r in self.relations if r[0] == x and r != new]
        self.relations = [r for r in self.relations if r[0] != x]
        self.held_loc.pop(x, None)
        self.relations.append(new)
        self.things.add(x)
        self.place_relation(x, prep, dest)
        had = ", ".join(f"{p} {b}" for _, p, b in old)
        props = [d["value"] for d in self.props.get(x, {}).values() if d.get("value")]
        tail = f" It is still the {x}" + (f" ({', '.join(props)})." if props else ".")
        out.append(f"  moved: the {x} " + (f"was {had}, now {prep} {dest}." if old
                                          else f"is now {prep} {dest}.") + tail)
        inside = [r[0] for r in self.relations if r[2] == x and r[1] == "in"]
        if inside:
            out.append("  with it: " + ", ".join(f"the {t} (in the {x})" for t in inside))

    def read_change(self, text, out):
        """I move the cup to the box. / I paint the cup blue. It is still the cup."""
        t = text.strip().rstrip(".")
        m = re.match(r"^(?:I|[A-Z][a-z]+) (?:move|moves|moved|carry|carries|carried|put|puts) "
                     r"(?:the |my )([a-z]+) (to|onto|into|on|in|under|by) (?:the |a |an )?([a-z]+)$", t)
        if m:
            self.move_thing(self.thing_word(m.group(1)), self.CHANGE_PREP[m.group(2)],
                            self.pname(self.stem(m.group(3))), out)
            return True
        m = re.match(r"^(?:I|[A-Z][a-z]+) (?:paint|paints|painted|color|colors) (?:the |my )?([a-z]+) ("
                     + self.ADJ + r")$", t)
        if m and VALUE_OF[m.group(2).lower()] == "color":
            x, v = self.thing_word(m.group(1)), m.group(2).lower()
            d = self.props.setdefault(x, {}).get("color")
            if d and d.get("value") and d["value"] != v:
                was = d["value"]
                d.update({"value": v, "cands": [v], "asked": False})
                d.setdefault("was", []).append(was)
                out.append(f"  painted: the {x} was {was}, now {v}. It is still the {x}.")
            else:
                self.props[x]["color"] = {"value": v, "cands": [v], "asked": False}
                out.append(f"  painted: the {x} is {v}")
            self.things.add(x)
            return True
        return False

    # ----- how many: a number is how many things are in a place -----
    def thing_word(self, w):
        w = w.lower()
        st = self.stem(w)
        return st if st != w else (w[:-1] if w.endswith("s") and len(w) > 3 else w)

    def place_word(self, w):
        return self.pname(self.stem(w.lower()))

    def plural(self, thing, n):
        return thing if n == 1 else thing + "s"

    def read_count(self, text, out):
        """Two cups are on the table. / I put three more cups on the table. /
        I take one. / Two and three is five."""
        t = text.strip().rstrip(".")
        m = re.match(r"^(.+?) and (" + NUMW + r") (?:is|are) (on|in|at|under|by) (.+)$", t, re.I)
        if m and re.match(r"^(?:There (?:is|are) )?(" + NUMW + r") ([a-z]+) (?:is|are) ", m.group(1), re.I):
            first = self.read_count(m.group(1), out)          # "Two cups are on the table and one is on the shelf"
            thing = self.last_count[0] if first and self.last_count else None
            if thing:
                return self.read_count(f"{m.group(2)} {thing} are {m.group(3)} {m.group(4)}", out)
            return first
        m = re.match(r"^(?:There (?:is|are) )?(" + NUMW + r") ([a-z]+)(?: (?:is|are) (?:here|there))?$", t, re.I)
        if m and m.group(2).lower() not in NUMS and m.group(2).lower() not in ("here", "there"):
            n, thing = num_of(m.group(1)), self.thing_word(m.group(2))
            self.counts.setdefault(thing, {})["here"] = n      # told, but not where
            self.last_count = [thing, "here"]
            out.append(f"  count: {thing} = {num_say(n)} (not told where)")
            return True
        t = text.strip().rstrip(".")
        m = re.match(r"^(?:There (?:is|are) )?(" + NUMW + r") ([a-z]+) (?:(?:is|are) )?"
                     r"(on|in|at|under|by) (?:the |a |an )?([a-z]+)$", t, re.I)
        if m and m.group(2).lower() not in NUMS:
            n, thing, where = num_of(m.group(1)), self.thing_word(m.group(2)), self.place_word(m.group(4))
            self.counts.setdefault(thing, {})[where] = n
            self.last_count = [thing, where]
            out.append(f"  count: {thing} {m.group(3)} {where} = {num_say(n)}")
            return True
        m = re.match(r"^(I|[A-Z][a-z]+) (?:have|has) (" + NUMW + r") ([a-z]+)$", t)
        if m and m.group(3).lower() not in NUMS:
            owner = self.speaker if m.group(1) == "I" else m.group(1)
            n, thing = num_of(m.group(2)), self.thing_word(m.group(3))
            self.counts.setdefault(thing, {})[owner] = n
            self.last_count = [thing, owner]
            out.append(f"  count: {owner} has {num_say(n)} {thing}")
            return True
        m = re.match(r"^(I|[A-Z][a-z]+) (?:put|puts|add|adds) (" + NUMW + r") (?:more )?([a-z]+) "
                     r"(?:on|in|at|under|by) (?:the |a |an )?([a-z]+)$", t)
        if m and m.group(3).lower() not in NUMS:
            n, thing, where = num_of(m.group(2)), self.thing_word(m.group(3)), self.place_word(m.group(4))
            d = self.counts.setdefault(thing, {})
            was = d.get(where, 0)
            d[where] = was + n
            self.last_count = [thing, where]
            out.append(f"  put: {thing} on {where}: {num_say(was)} + {num_say(n)} = {num_say(was + n)}")
            return True
        m = re.match(r"^(?:I|[A-Z][a-z]+) (?:take|takes|took|remove|removes)(?: (.*))?$", t)
        if m and m.group(1):
            rest = m.group(1)
            frm = re.search(r" ?from (?:the |a |an )?([a-z]+)$", rest)
            where = self.place_word(frm.group(1)) if frm else None
            if frm:
                rest = rest[:frm.start()]
            toks = rest.split()
            n = 1
            if toks and re.fullmatch(NUMW + "|the", toks[0], re.I):
                n = 1 if toks[0].lower() == "the" else num_of(toks[0])
                toks = toks[1:]
            thing = self.thing_word(toks[0]) if toks else None
            if (not thing or not where) and self.last_count:
                thing = thing or self.last_count[0]
                where = where or self.last_count[1]
            if not thing or not where:
                out.append("  I do not know what to take from where")
                return True
            d = self.counts.setdefault(thing, {})
            was = d.get(where, 0)
            if n > was:
                out.append(f"  cannot take {num_say(n)}: only {num_say(was)} {self.plural(thing, was)} there")
                return True
            d[where] = was - n
            self.last_count = [thing, where]
            out.append(f"  take: {thing} on {where}: {num_say(was)} - {num_say(n)} = {num_say(was - n)}")
            return True
        m = re.match(r"^(" + NUMW + r") (and|plus|minus) (" + NUMW + r") is (" + NUMW + r")$", t, re.I)
        if m:
            a, op, b, c = num_of(m.group(1)), m.group(2).lower(), num_of(m.group(3)), num_of(m.group(4))
            r = a - b if op == "minus" else a + b
            word = {"and": "and", "plus": "plus", "minus": "minus"}[op]
            out.append(f"  yes: {num_say(a)} {word} {num_say(b)} is {num_say(r)}" if r == c
                       else f"  no: {num_say(a)} {word} {num_say(b)} is {num_say(r)}, not {num_say(c)}")
            return True
        return False

    def ask_count(self, text, out):
        """How many cups are on the table? / How many cups are there? /
        How many is two and three?"""
        m = re.match(r"^How many is (" + NUMW + r") (and|plus|minus) (" + NUMW + r")\?$", text, re.I)
        if m:
            a, op, b = num_of(m.group(1)), m.group(2).lower(), num_of(m.group(3))
            out.append(f"  {num_say(a - b if op == 'minus' else a + b)}")
            return True
        m = re.match(r"^How many ([a-z]+) are(?: there)?(?: (?:on|in|at|under|by) (?:the |a |an )?([a-z]+))?\?$", text)
        if m:
            thing, where = self.thing_word(m.group(1)), self.place_word(m.group(2)) if m.group(2) else None
            d = self.counts.get(thing, {})
            if where:
                out.append(f"  {num_say(d[where])}" + self.stale(f"count|{thing}|{where}") if where in d
                           else f"  I do not know how many {thing} are on the {where}")
            elif d:
                out.append(f"  {num_say(sum(d.values()))}" + ("" if len(d) == 1 else " (" +
                           ", ".join(f"{num_say(v)} {k}" for k, v in sorted(d.items())) + ")"))
            else:
                v = [x for x in self.vague if x["what"] == thing and not x["prop"]]
                out.append(f"  {v[-1]['how']} (I do not know exactly)" if v
                           else f"  I do not know how many {self.plural(thing, 2)}")
            return True
        m = re.match(r"^How many ([a-z]+) does ([A-Z][a-z]+|[a-z]+) have\?$", text)
        if m:
            thing, who = self.thing_word(m.group(1)), self.who(m.group(2)) if m.group(2) in ("I", "You") else m.group(2)
            v = self.counts.get(thing, {}).get(who)
            out.append(f"  {num_say(v)}" if v is not None else f"  I do not know how many {thing} {who} has")
            return True
        return False

    # ----- seeing from another place: John's left is not my left -----
    def read_facing(self, text, out):
        """John faces the door. / John faces me. / John faces you."""
        q = re.match(r"^Which way does ([A-Z][a-z]+) face\?$", text)
        if q:                      # asked in the talk: she does not ask it again
            out.append(f"  ask {q.group(1)}: which way")
            return True
        m = re.match(r"^([A-Z][a-z]+|I) (?:faces|is facing|face|am facing) "
                     r"(?:the |a |an )?([a-z]+)\.?$", text)
        if not m:
            return False
        p = self.speaker if m.group(1) == "I" else m.group(1)
        t = m.group(2)
        t = self.speaker if t in ("me",) else "Folly" if t in ("you", "folly") else self.pname(self.stem(t))
        if not p or not t:
            return False
        self.heading[p] = {"toward": t}
        out.append(f"  {p} faces {t if t != 'Folly' else 'me'}")
        for x, prep, y in [w for w in self.facing_wait if w[2] == p]:
            self.facing_wait.remove([x, prep, y])
            self.place_relation(x, prep, y)
            if self.is_known(x):
                out.append(f"  now I can place the {x}: {prep.replace(' of', '')} of {y}"
                           f" (for me: {self.side_of(x, 'Folly')})")
        return True

    def ask_view(self, text, out):
        """Is the cup on my left? / on John's right?"""
        m = re.match(r"Is (?:the |a |an )?([a-z]+) (?:on|to) (my|your|[A-Z][a-z]+'s) "
                     r"(left|right)\?$", text)
        if not m:
            return False
        x = self.pname(self.stem(m.group(1)))
        owner = self.speaker if m.group(2) == "my" else \
            "Folly" if m.group(2) == "your" else m.group(2)[:-2]
        side = self.side_of(x, owner) if owner else None
        label = "my" if owner == "Folly" else f"{owner}'s"
        if side is None:
            out.append(f"  I do not know: the {x}, or which way {owner or 'she'} faces")
            return True
        where = {"left": f"on {label} left", "right": f"on {label} right",
                 "front": f"in front of {owner}" if owner != "Folly" else "in front of me",
                 "behind": f"behind {owner}" if owner != "Folly" else "behind me"}[side]
        out.append(f"  {'yes' if side == m.group(3) else 'no'}: the {x} is {where}")
        return True

    def end_waits(self, out):
        for p in sorted({w[2] for w in self.facing_wait}):
            if p in self.heading and not self.is_known(p):
                out.append(f"Folly: Where is {p}?")
            else:
                out.append(f"Folly: Which way does {p} face?")

    def ask_time(self, text, out):
        """What happened yesterday? / What happened after X? /
        Which was first, X or Y?"""
        m = re.match(r"What happened (yesterday|today|tomorrow)\?$", text)
        if m:
            d = self.day + self.DAYS[m.group(1)]
            got = [e["text"] for e in self.timeline if e["day"] == d]
            out.append(f"  {m.group(1)}: " + ("; ".join(got) if got else "I do not know"))
            return True
        m = re.match(r"What happened (after|before) (.+)\?$", text)
        if m:
            e = self.find(m.group(2))
            if not e:
                out.append(f"  I do not know {m.group(2)}")
                return True
            got = []
            for o in self.timeline:
                if o is e:
                    continue
                r = self.before_chain(e, o) if m.group(1) == "after" else self.before_chain(o, e)
                if r:
                    got.append(o["text"])
            out.append(f"  {m.group(1)} {e['text']}: " + ("; ".join(got) if got else "I do not know"))
            return True
        m = re.match(r"Which was first, (.+) or (.+)\?$", text)
        if m:
            a, b = self.find(m.group(1)), self.find(m.group(2))
            if not a or not b:
                out.append("  I do not know one of them")
            elif self.before_chain(a, b):
                out.append(f"  {a['text']} was first")
            elif self.before_chain(b, a):
                out.append(f"  {b['text']} was first")
            else:
                ia, ib = self.timeline.index(a), self.timeline.index(b)
                first = a if ia < ib else b
                out.append(f"  maybe {first['text']}: I was told it first. Nobody said the order")
            return True
        return False

    def derive_ok(self, x, prep, y):
        return [1] if prep in TRANSITIVE else []

    def derive(self, x, prep, y):
        """A chain of the same composing relation from x to y, or None.
        cup in table, table in kitchen: cup in kitchen."""
        if prep not in TRANSITIVE:
            return None
        seen, queue = {x}, [[x]]
        while queue:
            path = queue.pop(0)
            for a, p, b in self.relations:
                if a == path[-1] and p == prep and b not in seen:
                    if b == y:
                        return path + [b]
                    seen.add(b)
                    queue.append(path + [b])
        return None

    STAMINA_COST = 0.09     # one line from a person
    QUIET_BELOW = 0.25
    FUN = r"\b(?:fun|great|nice|love|loved|like|likes|laugh|laughed|happy|good|funny|wonderful)\b"
    DRAIN = r"\b(?:tired|boring|bad|hate|angry|noisy|loud|awful|terrible)\b"

    def clock_in(self, text, out):
        """"It is 8:30 pm." Time passes in her day. Sleepy before bedtime, asleep
        at bedtime, awake again in the morning. Returns True if it was a clock line."""
        m = re.match(r"^(?:Now )?[Ii]t is (\d{1,2}):(\d{2}) ?(am|pm|a\.m\.|p\.m\.)?\.?$", text.strip())
        if not m:
            return False
        h, mi = int(m.group(1)), int(m.group(2))
        ap = (m.group(3) or "").replace(".", "").lower()
        if ap == "pm" and h < 12:
            h += 12
        if ap == "am" and h == 12:
            h = 0
        t = h * 60 + mi
        self.heart["clock"] = t
        if not self.is_luna:
            self.luna_tick()
        bed, wake, lead = RHYTHM["bedtime"], RHYTHM["wake"], RHYTHM["sleepy"]
        night = t >= bed or t < wake
        if self.heart["asleep"] and not night:
            self.heart["asleep"] = False
            out.append("  good morning. I slept.")
            if not self.is_luna:
                if HOME["start"] and self.heart["room"] != HOME["start"]:
                    self.heart["room"] = HOME["start"]
                    out.append(f"  I go to {rname(HOME['start'])}.")
                self.receive_dream(out)
            return True
        if not self.heart["asleep"]:
            if night:
                out.append("  I am sleepy. It is my time to sleep. Good night." if self.is_luna is False else "")
                if not self.is_luna:
                    if HOME["sleep"] and self.heart["room"] != HOME["sleep"]:
                        self.heart["room"] = HOME["sleep"]
                        out.append(f"  I go to {rname(HOME['sleep'])} to sleep.")
                    out.append("  Luna comes. He watches over the room.")
                self.read_sentence("Good night.", out)
                self.heart["asleep"] = True
            elif bed - lead <= t < bed:
                f = (t - (bed - lead)) / lead
                self.heart["stamina"] = min(self.heart["stamina"], round(1 - 0.8 * f, 3))
                out.append("  I am getting sleepy." if f < 0.7 else "  I am very sleepy. Soon I sleep.")
        return True

    # ----- Luna: a male black cat who answers while she sleeps -----
    # What he gets is handed to her in the morning, but the memory stays his:
    # to her it is a dream. She keeps the facts, not how they came.
    def export_state(self):
        d = {k: copy.deepcopy(getattr(self, k)) for k in self.FIELDS if k != "luna_state"}
        d["margin"] = dict(self.margin)
        d["things"] = sorted(self.things)
        return d

    def luna(self):
        if self._luna is not None:
            return self._luna
        l = Foliage(None)
        l.is_luna = True
        for k, v in self.luna_state.items():
            setattr(l, k, copy.deepcopy(v))
        l.margin = Counter(l.margin)
        l.things = set(l.things)
        self._luna = l
        if "seed" not in self.luna_life:          # what he knew before he heard anything
            self.luna_life["seed"] = sorted(l.things)
        return l

    def luna_listens(self, name, text):
        """He is always in the room. He hears everything and says nothing."""
        if self.is_luna or re.match(r"^(?:Now )?[Ii]t is \d", text.strip()):
            return
        l = self.luna()
        l.read_line(name, text, [])
        self.luna_noted(l, text)

    def luna_noted(self, l, text):
        """The things he has heard of, not the ones he was born knowing."""
        got = self.luna_life.setdefault("heard", [])
        for w in re.findall(r"[a-z]+", text.lower()):
            t = l.stem(w)
            if t in l.things and t != "luna" and t not in got:
                got.append(t)

    def luna_pick(self):
        """What he does next: what he has heard of, his energy, and a whim."""
        l = self.luna()
        life = self.luna_life
        life["ticks"] += 1
        heard = set(self.luna_life.get("heard", []))
        fresh = [t for t in heard if t not in life["seen"]]
        options = []
        for a in LUNA_ACTS:
            if a["things"] == ["@rooms"]:           # a cat goes everywhere
                rooms = [r for r in HOME["rooms"] if r != HOME["outside"] and r != life["room"]]
                if rooms:
                    options.append((a, rooms))
                continue
            ts = [t for t in a["things"] if t in heard]
            if a["things"] and not ts:
                continue
            options.append((a, ts or [None]))
        if not options:
            return None, None
        tired = life["energy"] < 0.35
        pool = [(a, t) for a, ts in options for t in ts
                if (a["kind"] in ("sleep", "sit", "wash")) == tired or a["kind"] in ("wash", "wander")]
        pool = pool or [(a, t) for a, ts in options for t in ts]
        pool += [(a, t) for a, t in pool if a["kind"] == "play"] * 2     # a cat likes a ball
        newer = [(a, t) for a, t in pool if t in fresh]
        key = f"{self.day}|{life['ticks']}|{life['doing']}"
        h = int(hashlib.md5(key.encode()).hexdigest(), 16)
        use = newer if newer and h % 10 < 7 else pool
        a, t = use[(h // 10) % len(use)]
        life["energy"] = round(min(1.0, life["energy"] + (0.3 if a["kind"] in ("sleep", "sit", "wash") else -0.22)), 3)
        life["seen"] = sorted(heard)
        return a, t

    def thing_room(self, t, depth=0):
        """Which room a thing is in: told by what it is on or in, else where it usually is."""
        if t in HOME["rooms"]:
            return t
        for a, p, b in self.relations:
            if a == t and depth < 3 and b != t:
                r = self.thing_room(b, depth + 1)
                if r:
                    return r
        return HOME["usual"].get(t)

    def luna_tick(self):
        """Time passes for him. He walks (one door a tick), then does what he chose."""
        life = self.luna_life
        if life["path"]:
            life["room"] = life["path"].pop(0)
            if life["path"]:
                life["doing"] = f"walking to {rname(life['pending']['room'])}"
                self.luna_place(None, None)
                return
            a, t = life["pending"]["act"], life["pending"]["thing"]
            life["pending"] = None
            self.luna_do(a, t)
            return
        a, t = self.luna_pick()
        if not a:
            return
        target = (self.thing_room(t) if t else None) or life["room"]
        if target != life["room"] and home_path(life["room"], target):
            life["path"] = home_path(life["room"], target)
            life["pending"] = {"act": a, "thing": t, "room": target}
            self.luna_tick()
            return
        self.luna_do(a, t)

    def luna_do(self, a, t):
        if a["kind"] == "wander":
            self.luna_life["doing"] = a["say"].format(t=rname(t))
            self.luna_place(None, None)
            return
        self.luna_life["doing"] = a["say"].format(t=t) if t else a["say"]
        self.luna_place(a["prep"] if t else None, t)
        if a["kind"] == "play" and t:             # a played-with thing ends up where he played
            self.relations = [r for r in self.relations if r[0] != t]
            self.relations.append([t, "in", self.luna_life["room"]])

    def luna_place(self, prep, t):
        self.relations = [r for r in self.relations if r[0] != "luna"]
        if t and prep and prep != "none":
            self.relations.append(["luna", prep, t])
        self.things.add("luna")

    COMP = {"taller": "tall", "bigger": "big", "smaller": "small", "older": "old", "younger": "young",
            "faster": "fast", "slower": "slow", "heavier": "heavy", "lighter": "light", "longer": "long",
            "shorter": "short", "stronger": "strong", "weaker": "weak"}
    WEATHER = ("raining", "snowing", "sunny", "cloudy", "windy", "foggy", "cold", "hot", "warm", "cool")

    def more_than(self, a, adj, b, seen=None):
        """a is more adj than b, told or by chaining (a > c > b)."""
        seen = seen or set()
        for x, j, y in self.more:
            if j == adj and x == a and y not in seen:
                if y == b:
                    return True
                seen.add(y)
                if self.more_than(y, adj, b, seen):
                    return True
        return False

    def _me(self, t):
        """In a comparison, I / me is the one who speaks."""
        who = self.speaker
        if not who or who == "Folly" or " than " not in t:
            return t
        t = re.sub(r"^I am ", lambda m: who + " is ", t)
        t = re.sub(r"^Am I ", lambda m: "Is " + who + " ", t)
        return re.sub(r"\bthan (?:me|I)\b", lambda m: "than " + who, t)

    def read_misc(self, text, out):
        """John is taller than Mary. / John and Mary are friends. / It is raining.
        Questions: Is John taller than Mary? / Who is taller than Mary? / Are John and Mary friends? /
        Is it raining? / What is the weather?"""
        t = text.strip().rstrip(".")
        t = self._me(t)
        cw = "|".join(self.COMP)
        n = lambda w: w.capitalize() if w[0].isupper() else (self.pname(w.lower()) if w.lower() in self.persons else w.lower())
        m = re.match(r"^(?:the )?([A-Za-z]+) is (" + cw + r") than (?:the )?([A-Za-z]+)$", t, re.I)
        if m:
            for w in (m.group(1), m.group(3)):
                if w[0].isupper() and w.lower() not in self.persons and w.lower() not in BASIC:
                    self.persons.append(w.lower())
            a, adj, b = n(m.group(1)), self.COMP[m.group(2).lower()], n(m.group(3))
            if a == b:
                out.append(f"  mismatch: {a} can not be {m.group(2).lower()} than {b}")
                out.append("Folly: Who do you mean?")
            elif self.more_than(b, adj, a):
                out.append(f"  mismatch: I was told {b} is {m.group(2).lower()} than {a}")
            else:
                self.more.append([a, adj, b])
                self.src[f"more|{a}|{adj}|{b}"] = [self.speaker, self.day]
                out.append(f"  {a} is {m.group(2).lower()} than {b}")
            return True
        m = re.match(r"^([A-Z][a-z]+) and ([A-Z][a-z]+) are friends$", t)
        if m:
            a, b = m.group(1), m.group(2)
            for w in (a, b):
                if w.lower() not in self.persons:
                    self.persons.append(w.lower())
            if [a, b] not in self.friends:
                self.friends.append([a, b])
            out.append(f"  {a} and {b} are friends")
            return True
        m = re.match(r"^It is (" + "|".join(self.WEATHER) + r")(?: today| now)?$", t, re.I)
        if m:
            w = m.group(1).lower()
            setattr(self, self.slot(w), w)
            setattr(self, self.slot(w) + "_day", self.day)
            self.weather_not = None
            self.src["weather|" + w] = [self.speaker, self.day]
            out.append(f"  today it is {w}")
            self.usually(w, out)
            return True
        return False

    def ask_misc(self, text, out):
        t = text.strip()
        t = self._me(t)
        cw = "|".join(self.COMP)
        n = lambda w: w.capitalize() if w[0].isupper() else (self.pname(w.lower()) if w.lower() in self.persons else w.lower())
        m = re.match(r"^Is (?:the )?([A-Za-z]+) (" + cw + r") than (?:the )?([A-Za-z]+)\?$", t, re.I)
        if m:
            a, adj, b = n(m.group(1)), self.COMP[m.group(2).lower()], n(m.group(3))
            if self.more_than(a, adj, b):
                out.append(f"  yes: {a} is {m.group(2).lower()} than {b}")
            elif self.more_than(b, adj, a):
                out.append(f"  no: {b} is {m.group(2).lower()} than {a}")
            else:
                out.append(f"  I do not know if {a} is {m.group(2).lower()} than {b}")
            return True
        m = re.match(r"^Who is (" + cw + r") than (?:the )?([A-Za-z]+)\?$", t, re.I)
        if m:
            adj, b = self.COMP[m.group(1).lower()], n(m.group(2))
            who = sorted({x for x, j, _ in self.more if j == adj and self.more_than(x, adj, b)})
            out.append("  " + ", ".join(who) if who else f"  I do not know who is {m.group(1).lower()} than {b}")
            return True
        m = re.match(r"^Are ([A-Z][a-z]+) and ([A-Z][a-z]+) friends\?$", t)
        if m:
            a, b = m.groups()
            out.append(f"  yes: {a} and {b} are friends" if [a, b] in self.friends or [b, a] in self.friends
                       else f"  I do not know if {a} and {b} are friends")
            return True
        m = re.match(r"^Who is a friend of ([A-Z][a-z]+)\?$", t)
        if m:
            a = m.group(1)
            fr = sorted({y if x == a else x for x, y in self.friends if a in (x, y)})
            out.append("  " + ", ".join(fr) if fr else f"  I do not know a friend of {a}")
            return True
        m = re.match(r"^Is it (" + "|".join(self.WEATHER) + r")\?$", t, re.I)
        if m:
            w = m.group(1).lower()
            k = self.slot(w)
            if self.old_weather(out, (k,)):
                return True
            now = getattr(self, k)
            if now:
                out.append(f"  yes: it is {w}" if now == w else f"  no: it is {now}")
            elif self.weather_not == [w, self.day]:
                out.append(f"  no: it is not {w}")
            else:
                guess = next((u for u in self.usual if u[1] == w and self.today(u[0])), None)
                out.append(f"  maybe: it is usually {w} when it is {guess[0]} [guessed]" if guess
                           else "  I do not know the weather")
            return True
        if re.match(r"^What is the weather(?: like)?\?$", t):
            if self.old_weather(out):
                return True
            now = [x for x in (self.weather, self.temp) if x]
            out.append("  it is " + " and ".join(now) if now else "  I do not know the weather")
            return True
        return False

    def today(self, w):
        return getattr(self, self.slot(w)) == w and getattr(self, self.slot(w) + "_day") == self.day

    def usually(self, w, out):
        """A usual cause only guesses. What was told stays; a difference is said."""
        for c, r, who in self.usual:
            if not (self.today(c) and w in (c, r)):
                continue
            k = self.slot(r)
            now = getattr(self, k) if getattr(self, k + "_day") == self.day else None
            if not now:
                out.append(f"  [guessed] maybe it is {r} ({who} said it usually is)")
            elif now != r:
                out.append(f"  not the usual this time: {c} and {now}")

    def told_by(self, sentence):
        """The fact keys behind one sentence: the fact, or the chain that makes it."""
        t = self._me(sentence.strip().rstrip(".?"))
        low = t.lower()
        m = re.match(r"^it is ([a-z]+)$", low)
        if m and m.group(1) in self.WEATHER:
            return [(f"it is {m.group(1)}", "weather|" + m.group(1))] \
                if getattr(self, self.slot(m.group(1))) == m.group(1) else []
        m = re.match(r"^(?:the )?([a-z]+) is (" + "|".join(self.COMP) + r") than (?:the )?([a-z]+)$", low)
        if m:
            x, j, y = m.group(1), self.COMP[m.group(2)], m.group(3)
            queue = [(x, [])]
            seen = {x}
            while queue:
                cur, path = queue.pop(0)
                for a, adj, b in self.more:
                    if adj == j and a.lower() == cur and b.lower() not in seen:
                        link = path + [(f"{a} is {m.group(2)} than {b}", f"more|{a}|{adj}|{b}")]
                        if b.lower() == y:
                            return link
                        seen.add(b.lower())
                        queue.append((b.lower(), link))
            return []
        m = re.match(r"^(?:the )?([a-z]+) is (" + self.PREP_RE + r") (?:the |a |an )?([a-z]+)$", low)
        if m:
            x, p, y = self.stem(m.group(1)), m.group(2), self.stem(m.group(3))
            path = self.derive(x, p, y)
            if not path:
                path = next(([a, b] for a, q, b in self.relations
                             if (str(a).lower(), q, str(b).lower()) == (x, p, y)), [])
            return [(f"{a} is {p} {b}", f"rel|{a}|{p}|{b}") for a, b in zip(path, path[1:])]
        m = re.match(r"^(?:the )?([a-z]+) is ([a-z]+)$", low)
        if m:
            x = self.stem(m.group(1))
            for kind, d in self.props.get(x, {}).items():
                if d.get("value") == m.group(2):
                    return [(f"{x} is {m.group(2)}", f"prop|{x}|{kind}")]
        return []

    def ask_source(self, text, out):
        """Who told you ...? / How do you know ...?"""
        m = re.match(r"^(?:Who told you|How do you know)(?: that)? (.+)\?$", text.strip())
        if not m:
            return False
        links = self.told_by(m.group(1))
        if not links:
            out.append("  Nobody told me that")
        for said, key in links:
            who, day = self.src.get(key, [None, None])
            ago = "" if day is None else " today" if day == self.day else f" {self.day - day} day{'s' if self.day - day > 1 else ''} ago"
            out.append(f"  {who} told me{ago}: {said}" if who else f"  I do not know who told me: {said}")
        return True

    SENSE = {"see": "eyes", "hear": "ears", "smell": "nose", "taste": "mouth", "feel": "skin", "touch": "skin"}

    def ask_body(self, text, out):
        """Do you have hands? / Can you smell? / What do you see with? /
        Which parts are asleep? / What color does the cup look like?"""
        t = text.strip()
        m = re.match(r"^Do you have (?:a |an |two |your )?([a-z ]+?)\?$", t)
        if m:
            w = m.group(1).strip()
            one = w[:-1] if w.endswith("s") and w not in BODY else w
            hits = [k for k in BODY if k == w or k == one or k.endswith(" " + one)]
            if hits:
                out.append("  Yes: " + " and ".join(f"my {k}" for k in hits) +
                           ("" if BODY[hits[0]]["sensor"] != "none" else f". It is asleep: no sensor. It would {BODY[hits[0]]['does']}"))
                return True
            return False
        m = re.match(r"^Can you (see|hear|smell|taste|feel|touch)(?: .*)?\?$", t)
        if m:
            part = self.SENSE[m.group(1)]
            b = BODY[part]
            if b["sensor"] != "none":
                out.append(f"  Yes, in a way: my {part} are the {b['sensor']}. I read, I do not see colour. What I know of colour was told")
            else:
                out.append(f"  No. My {part} is asleep: it has no sensor")
            return True
        m = re.match(r"^What do you (see|hear|smell|taste|feel|touch) with\?$", t)
        if m:
            part = self.SENSE[m.group(1)]
            b = BODY[part]
            out.append(f"  My {part}: the {b['sensor']}" if b["sensor"] != "none"
                       else f"  My {part}, but it is asleep: no sensor yet")
            return True
        m = re.match(r"^What do you do with your (hands|feet|head|eyes|mouth|nose|ears|neck|skin)\?$", t)
        if m:
            w = m.group(1)
            w1 = {"feet": "foot"}.get(w, w[:-1] if w.endswith("s") else w)
            ks = [k for k in BODY if k == w1 or k.endswith(" " + w1) or k == w]
            out.append("  " + (BODY[ks[0]]["does"] if ks else "I do not know"))
            return True
        if re.match(r"^Which (?:parts|of your parts) are asleep\?$", t):
            out.append("  " + ", ".join(k for k, v in BODY.items() if v["sensor"] == "none"))
            return True
        m = re.match(r"^What colou?r does (?:the |a )?([a-z]+) look like\?$", t)
        if m:
            x = self.stem(m.group(1))
            d = self.props.get(x, {}).get("color")
            out.append(f"  I did not see the {x}. It was told {d['value']}" if d and d["value"]
                       else f"  I did not see the {x}. I was not told its colour")
            return True
        return False

    def ask_luna(self, text, out):
        if re.match(r"^What is Luna doing\?$", text):
            if not self.luna_life["doing"]:
                self.luna_tick()
            d = self.luna_life["doing"]
            where = f" in {rname(self.luna_life['room'])}" if self.luna_life["room"] and not self.luna_life["path"] \
                and not (d or "").startswith("looking around") else ""
            out.append(f"  Luna is {d}{where}." if d else "  I do not know. Luna is somewhere.")
            return True
        if re.match(r"^Where is Luna\?$", text):
            if not self.luna_life["doing"]:
                self.luna_tick()
            rel = [r for r in self.relations if r[0] == "luna"]
            room = self.luna_life["room"]
            if self.luna_life["path"]:
                out.append(f"  Luna is on his way, in {rname(room)} now.")
            else:
                out.append(f"  Luna is in {rname(room)}" + (f", {rel[0][1]} the {rel[0][2]}." if rel else "."))
            return True
        m = re.match(r"^I (?:go|walk) to (?:the |your |my )?([a-z0-9 ]+?)\.?$", text)
        if m and self.speaker == "Folly":
            room = m.group(1).strip()
            for rid, say in HOME["say"].items():
                if room == say.replace("the ", "", 1) or room == rid:
                    room = rid
            if room in HOME["rooms"] and room != self.heart["room"]:
                path = home_path(self.heart["room"], room)
                if path:
                    out.append("  I walk: " + " to ".join(rname(r) for r in [self.heart["room"]] + path) + ".")
                    self.heart["room"] = room
                    return None
            elif room == self.heart["room"]:
                out.append(f"  I am already in {rname(room)}.")
                return None
        if re.match(r"^Where do you sleep\?$", text):
            out.append(f"  I sleep in {rname(HOME['sleep'])}." if HOME["sleep"] else "  I do not know.")
            return True
        if re.match(r"^Where do I (?:work|keep my things)\?$", text):
            rooms = [r for r, w in HOME["owner"].items() if w == "you"]
            out.append(f"  You work in {rname(rooms[0])}." if rooms else "  I do not know.")
            return True
        if re.match(r"^Where are you\?$", text):
            out.append(f"  I am in {rname(self.heart['room'])}.")
            return True
        m = re.match(r"^How (?:do I|does Luna|do you) (?:get|go) from (?:the )?([a-z0-9 ]+?) to (?:the )?([a-z0-9 ]+?)\?$", text)
        if m:
            a, b = m.group(1), m.group(2)
            path = home_path(a, b) if a in HOME["rooms"] and b in HOME["rooms"] else None
            out.append("  " + " to ".join(rname(r) for r in [a] + path) + "." if path is not None and path
                       else "  You are already there." if path == [] else "  I do not know a way.")
            return True
        return False

    def luna_hears(self, name, text, out):
        l = self.luna()
        o = []
        l.read_line(name, text, o)
        self.luna_noted(l, text)
        if text.strip().endswith("?"):
            for line in o[1:]:
                if line.startswith("  "):
                    out.append("Luna: " + line.strip())
        else:
            out.append("Luna: Mew.")

    def receive_dream(self, out):
        """Morning: what Luna got comes to her as facts, without how she got them."""
        l = self.luna()
        topics, conflicts = [], []
        for r in l.relations:
            if r not in self.relations:
                self.relations.append(r)
                topics.append(r[0])
        for x, kinds in l.props.items():
            for kind, d in kinds.items():
                mine = self.props.get(x, {}).get(kind)
                if mine is None:
                    self.props.setdefault(x, {})[kind] = copy.deepcopy(d)
                    topics.append(x)
                elif mine.get("value") != d.get("value"):
                    theirs = d.get("value") or " or ".join(d.get("cands", []))
                    conflicts.append((x, theirs, mine.get("value")))
        for w, e in l.dictionary.items():
            if w not in self.dictionary:
                self.dictionary[w] = copy.deepcopy(e)
                topics.append(w)
        for t in l.things:
            self.things.add(t)
        topics = list(dict.fromkeys(topics))
        self.heart["dreams"] = topics
        if topics or conflicts:
            out.append("  I had a dream. It was Luna's: he keeps it, I only have the feeling"
                       + (f" of {', '.join('the ' + t if t not in self.dictionary else t for t in topics[:3])}." if topics else "."))
        for x, theirs, mine in conflicts:
            out.append(f"  In the dream the {x} was {theirs}. I keep what I know: {mine}.")

    def person_heart(self, name):
        return self.heart["people"].setdefault(name, {"liking": 0.0, "ease": 0.0, "tired": 0, "topics": []})

    def feel_line(self, name, text):
        """A line from a person costs a little; getting used to them makes it cost less.
        Fun adds to liking and gives a little back. A draining talk adds to tired."""
        h = self.person_heart(name)
        self.heart["stamina"] = max(0.0, self.heart["stamina"] - self.STAMINA_COST * (1 - 0.7 * h["ease"]))
        h["ease"] = min(1.0, h["ease"] + 0.04)
        if re.search(self.FUN, text, flags=re.I):
            h["liking"] = round(h["liking"] + 0.12, 3)
            self.heart["stamina"] = min(1.0, self.heart["stamina"] + 0.04)
        if re.search(self.DRAIN, text, flags=re.I):
            h["tired"] += 1
        for w in re.findall(r"\b(?:the|a|an|my) ([a-z]+)", text.lower()):
            t = self.stem(w)
            if t in self.things and t not in h["topics"]:
                h["topics"].append(t)
                h["topics"] = h["topics"][-4:]

    def speaking_budget(self, out):
        """Quiet when tired. Quiet is not dislike: it goes when she has slept."""
        st = self.heart["stamina"]
        who = self.talkers[-1] if self.talkers else None
        if st < self.QUIET_BELOW:
            out.append("  (quiet. I am tired, not unhappy with anyone)")
            return 0
        h = self.heart["people"].get(who) if who else None
        if h and h["tired"] >= 3 and h["liking"] < 0.1 * h["tired"] and h["ease"] < 0.6:
            out.append(f"  (quiet with {who} for now)")
            return 0
        return ASK_BUDGET

    def talk_first(self, out):
        """Someone she likes, and she has the strength: she starts, about what they said before."""
        if self.heart["stamina"] < 0.5:
            return
        best = max(self.heart["people"].items(), key=lambda kv: kv[1]["liking"], default=None)
        if best and best[1]["liking"] >= 0.3 and best[1]["topics"]:
            name, h = best
            out.append(f"Folly: {name}, tell me more about the {h['topics'][-1]}.")

    def how_are_you(self, out):
        st = self.heart["stamina"]
        out.append("  I am fine." if st >= 0.6 else "  I am a little tired." if st >= self.QUIET_BELOW
                   else "  I am tired. I want to sleep.")
        t = self.heart.get("clock")
        if t is not None and RHYTHM["bedtime"] - RHYTHM["sleepy"] <= t < RHYTHM["bedtime"]:
            out.append("  I am sleepy. Bedtime is near.")
        best = max(self.heart["people"].items(), key=lambda kv: kv[1]["liking"], default=None)
        if best and best[1]["liking"] >= 0.3 and st >= self.QUIET_BELOW:
            out.append(f"  I like talking to {best[0]}.")
        if os.environ.get("FOLIAGE_PRIVATE"):
            out.append(f"  [private] stamina {st:.2f}; " + "; ".join(
                f"{n}: liking {h['liking']:.2f} ease {h['ease']:.2f} tired {h['tired']}"
                for n, h in self.heart["people"].items()))

    UNDO_KEYS = ("things", "focus", "speaker", "last_person", "seen_today")

    def snapshot(self):
        return {k: copy.deepcopy(getattr(self, k, None)) for k in self.FIELDS + self.UNDO_KEYS if k != "_undo"}

    def restore(self, snap):
        for k, v in snap.items():
            setattr(self, k, copy.deepcopy(v))
        self.margin = Counter(self.margin)      # a saved snapshot comes back as plain lists
        self.things, self.seen_today = set(self.things), set(self.seen_today)

    TAG_SAY = {"tagsecret": "[a secret key]", "tagemail": "[an email address]", "tagcard": "[a card number]",
               "tagid": "[an ID number]", "tagphone": "[one's phone number]", "tagpostal": "[a postal code]",
               "tagpassword": "[a password]"}

    def compound_in(self, text, out):
        """Rules for one thing said in two words, instead of a list of them.
        "a hot dog stand": a pair before another word. The same pair again.
        Only a property word + a word can be in doubt, and then she asks."""
        for m in re.finditer(r"\b(?:a|an|the) ([a-z]+) (?=([a-z]+)(?: ([a-z]+))?)", text.lower()):
            a, b, c = m.groups()
            if a not in VALUE_OF or b in BASIC - SEED_THINGS or b in VALUE_OF:
                continue
            pair = f"{a} {b}"
            self.pairs[pair] = self.pairs.get(pair, 0) + 1
            before_noun = c is not None and c in SEED_THINGS | {"stand", "shop"}
            if pair not in self.compounds and (before_noun or (self.pairs[pair] >= 2 and VALUE_OF[a] != "color")):
                self.compounds[pair] = None
                self.pending_compound = pair
                out.append(f"Folly: Is {pair} one thing?")
        for pair, one in self.compounds.items():
            if one:
                text = re.sub(rf"\b{pair}\b", pair.replace(" ", ""), text, flags=re.I)
        for m in re.finditer(r"\b(?:[Hh]is|[Hh]er|[Mm]y|[Tt]heir) ([a-z]+), ([A-Z][a-z]+(?: [A-Z][a-z]+)*)", text):
            out.append(f"  name: the {m.group(1)} is {m.group(2)}")
            self.names += [w for w in m.group(2).lower().split() if w not in self.names]
        return text

    def read_line(self, name, text, out):
        if name != "Folly":
            self.last_talker = name
        text, kinds = tag_secrets(text, self.vault)
        shown = text
        for w, t in self.TAG_SAY.items():
            shown = shown.replace(w, t)
        out.append(f"{name}: {shown}")
        for m in re.finditer(r"\b(My|Your|His|Her|[A-Z][a-z]+'s) ([a-z]+(?: [a-z]+)?) is (tag[a-z]+)", text):
            owner = {"My": name, "Your": "you"}.get(m.group(1), m.group(1).replace("'s", "").lower() if m.group(1) in ("His", "Her") else m.group(1)[:-2])
            self.told_tag = [t for t in self.told_tag if t[:2] != [owner, m.group(2).lower()]]
            self.told_tag.append([owner, m.group(2).lower(), m.group(3)])
        for k in dict.fromkeys(kinds):
            self.tagged[k] = self.tagged.get(k, 0) + 1
        if kinds:
            out.append("  tagged: " + ", ".join(dict.fromkeys(
                next(say for kd, say, _ in TAG_RULES if kd == k) for k in kinds)) + " (kept out of sight)")
        pm = re.match(r"^([A-Z][a-z]+) (?:(?:is|was|sits|stands) (?:in|at|on|under|near|by) the |(?:went|goes|walks|runs) (?:in)?to |is (?:taller|bigger|smaller|older|younger) than )", text)
        if pm:                     # a name that is somewhere or goes somewhere is a person
            n = pm.group(1).lower()
            if n not in BASIC and n not in NOT_NAME and n != "folly" and n not in self.placenames and n not in self.persons:
                self.persons.append(n)
        gm = re.match(r"^([A-Z][a-z]+) (?:went|goes|walked|walks|ran|runs) (?:in)?to (?:the )?([a-z]+)(?: room)?\.?$", text)
        if gm and gm.group(1).lower() in self.persons and gm.group(2).lower() in self.placenames + list(HOME.get("rooms", [])) + ["kitchen", "living", "bathroom", "entrance", "outside", "house", "school", "park", "store", "garden", "room"]:
            who, where = self.pname(gm.group(1).lower()), gm.group(2).lower()
            self.relations = [r for r in self.relations if not (r[0] == who and r[1] in self.EXCL)]
            self.relations.append([who, "in", where])
            out.append(f"  {who} walks to {self.pretty(where)}")
        m = re.match(r"^No, (?:I mean |it is |it was )?(?:the |a |an )?([a-z]+)\.?$", text.strip(), flags=re.I)
        if m and self._undo:
            snap, uname, utext, taken = self._undo
            y = self.stem(m.group(1).lower())
            if y in snap["things"] or y in self.things:
                self.restore(snap)
                self._undo = None
                self.focus = [y] + [f for f in self.focus if f != y]
                out.append(f"  correction: it is the {y}, not the {taken}. I read the line again")
                n = len(out)
                self.read_line(uname, utext, out)
                del out[n]           # the line itself was already shown
                return
        if self.pending_compound:
            pair, t = self.pending_compound, text.strip().rstrip(".!").lower()
            self.pending_compound = None
            if t in ("yes", "no"):
                self.compounds[pair] = t == "yes"
                if t == "yes":
                    self.things.add(pair.replace(" ", ""))
                out.append(f"  {pair} is one thing" if t == "yes" else f"  {pair} is two words")
                return
        if self.ask_source(text, out):
            return
        u = re.match(r"^When it is ([a-z]+), it is usually ([a-z]+)\.?$", text.strip())
        if u and u.group(1) in self.WEATHER and u.group(2) in self.WEATHER:
            rule = [u.group(1), u.group(2), name]
            if rule not in self.usual:
                self.usual.append(rule)
            out.append(f"  usually: {u.group(1)}, then {u.group(2)} (not always)")
            return
        if self.pending_doubt and self.answer_doubt(text, out):
            return
        if self.pending_forget and self.answer_forget(name, text, out):
            return
        if self.clock_in(text, out):
            return
        if self.heart["asleep"]:
            if name == "Folly" and re.match(r"^(?:Where|How) are you\?$", text.strip()):
                out.append(f"  (asleep in {rname(self.heart['room'])})")
            elif name != "Luna":
                self.luna_hears(name, text, out)
            return
        self.luna_listens(name, text)
        if name != "Folly" and not text.strip().endswith("?"):
            self.feel_line(name, text)
        raw_text = text
        had_it = bool(re.search(r"\bit\b", text, flags=re.I))
        snap0 = self.snapshot() if had_it else None
        if name != "Folly" and not text.strip().endswith("?"):
            self._undo = None            # a question does not take the last "it" away
        text, let_go = strip_fillers(text)
        text = self.unless_to_if(text)
        text = self.room_names_in(text)
        text = self.oclock_in(text)
        text = self.vague_in(text, out)
        if let_go:
            out.append("  filler: " + ", ".join(dict.fromkeys(let_go)) + " (not asked)")
        if not text:
            return
        text = same_words(expand_short(text))
        text = self.compound_in(text, out)
        self.register_people(text)
        self.register_names(text)
        self.mark_names(text)
        text = self.name_instances(text)
        n_out = len(out)
        text = self.resolve_refs(text, out)
        taken = [l for l in out[n_out:] if l.startswith("  it = the ")]
        if taken and snap0 is not None:
            self._undo = (snap0, name, raw_text, taken[0][len("  it = the "):])
        named = [w for w in dict.fromkeys(re.findall(r"\b[A-Z][a-z]+\b", text))
                 if w.lower() in self.persons and w != name and w != "Folly"]
        if not text.strip().endswith("?"):
            if named:
                self.last_named, self.named_ago = named, 0
            else:
                self.named_ago += 1
        ship = next((f for f in self.focus if f in ("ship", "boat")), None)
        if ship and self.named_ago > 1:       # the name is not "just before" any more
            recent = []
        else:
            recent = list(self.last_named)
        hm = re.match(r"^Where is (he|she)\?$", text)
        if hm:
            cands = recent if hm.group(1) == "she" else list(self.last_named)
            if hm.group(1) == "she" and ship:
                cands.append(f"the {ship}")
            if not cands:
                out.append(f"  I do not know who {hm.group(1)} is")
                return
            if len(cands) > 1:                # two readings: ask, do not decide
                out.append("Folly: " + " or ".join(cands) + "?")
                return
            out.append(f"  {hm.group(1)} = {cands[0]}")
            text = f"Where is {cands[0]}?"
        elif ship and not recent and re.match(r"^She (?:is|was) ", text):
            out.append(f"  she = the {ship}")
            text = "The " + ship + text[3:]
        page = self.page_mode and name == "Page"     # a raw page has no one who speaks
        if name != "Folly" and not page and name not in self.known and name not in self.place:
            self.put(name, 1.0)   # who is with Folly, in the room
        self.speaker = "" if page else name
        if name != "Folly" and not page:
            self.last_person = name
            if name.lower() not in self.persons:
                self.persons.append(name.lower())
            if name not in self.talkers:
                self.talkers.append(name)
        for who in re.findall(r"([A-Za-z]+)'s (?:left|right)\b", text):
            if who.lower() not in self.persons and who[0].isupper():
                self.persons.append(who.lower())     # Mary's left: Mary is a person
        # What a person thinks or wants is hers. It must not become a fact of the room.
        world = " ".join(x for x in self.split(text)
                         if not self.is_mind(x) and not re.match(self.RULE_RE, x.strip().rstrip("."), re.I)) or ""
        about_here = re.match(r"(?:This|Here) is |(?:We|I) (?:am|are) (?:in|at) |Is this |.*\?$", text)
        for w in ([] if about_here else
                  [w for w in self.things_in(world) if w not in self.persons]):
            self.things.add(w)
            self.come_near(w)
            self.seen_today.add(w)
        for x, prep, y in ([] if about_here else self.relations_in(
                world, name if name != "Folly" and not page else "")):
            self.things.add(x)
            if y != "Folly":
                self.things.add(y)
            if prep in TRANSITIVE and (x == y or self.derive(y, prep, x)):
                the = lambda w: w.capitalize() if w in self.persons else f"the {w}"
                out.append(f"  mismatch: {the(x)} can not be {prep} {the(y)}"
                           + ("" if x == y else f": I was told {the(y)} is {prep} {the(x)}"))
                out.append("Folly: Which is right?")
                continue
            if [x, prep, y] not in self.relations or (x in self.held_loc and self.held_loc[x]["asked"]):
                chain = self.derive(x, prep, y) if len(self.derive_ok(x, prep, y)) else None
                if chain and len(chain) > 2:
                    out.append(f"  I know it: {x} {prep} " + f" {prep} ".join(chain[1:]))
                if not (chain and len(chain) > 2) and [x, prep, y] not in self.relations:   # already implied: no new edge
                    self.relations.append([x, prep, y])
                if not (chain and len(chain) > 2):
                    self.check_held(x, prep, y, text, out)
            if name != "Folly" and not page and [x, prep, y] in self.relations:
                self.src[f"rel|{x}|{prep}|{y}"] = [name, self.day]
            if [x, prep, y] in self._own_new and [x, prep, y] not in self.own:
                self.own.append([x, prep, y])
            if [x, prep, y] in self._poss_new and [x, prep, y] not in self.poss:
                self.poss.append([x, prep, y])
            self.place_relation(x, prep, y)
            if [x, prep, y] in self._poss_new and self.is_known(x):
                mine = self.side_of(x, "Folly")
                out.append(f"  the {x} is {prep.replace(' of', '')} of {y}"
                           f" (for me: {mine})")
            self.seen_today.update((x, y))
        self._own_new, self._poss_new = [], []
        if not re.search(r"\?$", text):
            for x, kind, v, neg in self.props_in(world):
                self.things.add(x)
                self.set_prop(x, kind, v, neg, out)
                if not neg and name != "Folly" and not page:
                    self.src[f"prop|{x}|{kind}"] = [name, self.day]
        self.guess_place(text)
        self.update_focus(world)
        words = re.findall(r"[a-z]+", text.lower())
        normal, unknown = False, []
        for sentence in self.split(text):
            seen = self.read_sentence(sentence, out)
            if seen is not None:
                normal = True
                unknown += [w for w in seen if w not in unknown]
        if text.endswith("?"):
            for d in self.doubts:
                if all(re.search(rf"\b{w}\b", text, re.I) for w in d["about"]):
                    out.append(f"  (not settled: I was also told {d['not']})")
        self.renew_facts(text)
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
        changed = self.read_denial(text, out)
        k = re.match(r"^(?:Please )?(?:do not|don't) forget (?:about )?(?:(?:the|a|an|my) )?([a-z]+)\.?$",
                     text.strip(), re.I)
        if k:
            word = self.stem(k.group(1).lower())
            self.seen_today.add(word)
            self.bump(word, FIRST_KEEP)
            out.append(f"  I keep {word} in mind")
            return None

        words = re.findall(r"[a-z]+", re.sub(r"'s\b", "", text.lower()))
        r = self.is_mind(text)
        if r and r[0] not in ("I", "You", "He", "She") and r[0].lower() not in self.persons:
            self.persons.append(r[0].lower())          # Mary is a person, not a word to ask
        unknown = []
        for w in words:
            if w in BASIC:
                continue
            st = self.stem(w)
            if st in self.persons or st in self.instances or st in self.placenames \
                    or st in self.names:
                continue
            if st not in BASIC and st not in unknown:
                unknown.append(st)

        if self.read_place_sentence(text, out):
            return None
        if self.read_facing(text, out) or self.ask_view(text, out):
            return None
        m = re.match(r"^I circle (?:the |a |an )?([a-z]+)\.?$", text, flags=re.I)
        if m:
            x = self.stem(m.group(1).lower())
            self.focus = [x]
            if x not in self.circled:
                self.circled.append(x)
            out.append(f"  circle: {x} (you point at it; it is the one we talk about now)")
            return None
        m = re.match(r"^I draw an? arrow from (?:the |a |an )?([a-z]+) to (?:the |a |an )?([a-z]+)\.?$", text, flags=re.I)
        if m:
            a, b = self.stem(m.group(1).lower()), self.stem(m.group(2).lower())
            self.arrows.append({"a": a, "b": b, "means": None, "asked": False})
            out.append(f"  arrow: {a} to {b}. Maybe joined, maybe moved, maybe looking. "
                       "I keep all three; nothing is changed yet")
            return None
        m = re.match(r"^The arrow (?:means|is) (?:a |to )?(join|joined|move|moved|look|looking)\.?$", text, flags=re.I)
        if m:
            open_ = [r for r in self.arrows if r["means"] is None]
            if not open_:
                out.append("  I do not see an arrow that is open")
                return None
            r = open_[-1]
            kind = {"join": "join", "joined": "join", "move": "move", "moved": "move",
                    "look": "look", "looking": "look"}[m.group(1).lower()]
            r["means"] = kind
            out.append(f"  settled: the arrow {r['a']} to {r['b']} means {kind} (told)")
            if kind == "move":
                self.move_thing(r["a"], "at", r["b"], out)
            elif kind == "join":
                if [r["a"], "near", r["b"]] not in self.relations:
                    self.relations.append([r["a"], "near", r["b"]])
                out.append(f"  {r['a']} is joined to {r['b']}")
            else:
                out.append(f"  the {r['a']} looks at the {r['b']}")
            return None
        m = re.match(r"^Which ([a-z]+) do you mean\?$", text)
        if m:
            self.which_do_you_mean(self.stem(m.group(1)), out)
            return None
        if self.meant and self.settle_meant(text, out):
            return None
        m = re.match(r"^What is (my|your|[A-Z][a-z]+'s) ([a-z]+(?: [a-z]+)?)\?$", text)
        if m:
            owner = {"my": self.last_talker, "your": "you"}.get(m.group(1), m.group(1)[:-2])
            what = m.group(2)
            for o, w, tg in self.told_tag:
                if w == what and o == owner:
                    out.append(f"  It is {self.TAG_SAY[tg]}. I never saw it: the security system has it.")
                    return None
        if self.ask_luna(text, out) or self.ask_body(text, out) or self.ask_misc(text, out):
            return None
        if re.match(r"^What did you dream\??$", text):
            d = self.heart.get("dreams") or []
            out.append("  Something about " + ", ".join(d[:3]) + ". Luna remembers it, not me." if d
                       else "  I do not remember a dream.")
            return None
        if re.match(r"^How are you\?$", text):
            self.how_are_you(out)
            return None
        if re.match(r"^What are you (?:pondering|thinking about)\?$", text):
            items = self.pondering()
            out.append("  " + "; ".join(items) if items else "  Nothing. I am not holding anything")
            return None
        if re.match(r"^(?:Review|Let us review)\.?$", text):
            lines = self.review()
            out += lines or ["  review: nothing to let go"]
            return None
        m = re.match(r"^I wonder (where|why|how many|what) (.+?)\.?$", text)
        if m:
            q = {"where": "Where is {}?", "why": "Why {}?", "how many": "How many {}?",
                 "what": "What {}?"}[m.group(1)]
            rest = re.sub(r" is$", "", m.group(2)) if m.group(1) == "where" else m.group(2)
            out.append(f"  wonder: {m.group(1)} {m.group(2)}")
            return self.read_sentence(q.format(rest), out) if m.group(1) != "where" or rest else None
        m = re.match(r"^Is (?:the |a |an )?([a-z]+) (on|in|under|at) (?:the |a |an )?([a-z]+) or "
                     r"(on|in|under|at) (?:the |a |an )?([a-z]+)\?$", text)
        if m:
            x = self.stem(m.group(1))
            if x in self.held_loc:
                self.held_loc[x]["asked"] = True
            out.append(f"  ask the {x}: {m.group(2)} the {m.group(3)} or {m.group(4)} the {m.group(5)}")
            return None
        if self.ask_count(text, out) or self.ask_rules(text, out):
            return None
        is_rule = self.read_rule(text, out)
        self.read_change(text, out)
        self.read_count(text, out)
        self.read_misc(text, out)
        if self.ask_time(text, out) or self.ask_why(text, out) or self.ask_mind(text, out):
            return None
        mind = self.read_mind(text, out)
        m = re.match(r"What (" + "|".join(PROPS) + r") is (?:the |a |an |my |your )?([a-z]+)\?$", text)
        if m:
            kind, x = m.group(1), self.stem(m.group(2))
            mine = sorted(k for k, v in self.instances.items() if v["thing"] == x)
            if mine:
                got = []
                for k in [x] + mine:
                    dd = self.props.get(k, {}).get(kind)
                    got.append(f"the {k if k != x else 'first ' + x} is "
                               f"{dd['value'] if dd and dd['value'] else 'not known'}")
                out.append("  which " + x + "? " + "; ".join(got))
                return None
            d = self.props.get(x, {}).get(kind)
            if d and d["value"]:
                out.append(f"  {x} is {d['value']}" + self.stale(f"prop|{x}|{kind}"))
            elif d:
                out.append(f"  I do not know yet: " + " or ".join(d["cands"]))
            else:
                out.append(self.vague_answer(x) or f"  I do not know the {kind} of the {x}")
            return None
        m = re.match(r"Is (?:the |a |an |my |your )?([a-z]+) (" + self.ADJ + r")(?: or (" + self.ADJ + r"))?\?$", text)
        if m:
            x, v, v2 = self.stem(m.group(1)), m.group(2), m.group(3)
            d = self.props.get(x, {}).get(VALUE_OF[v])
            if v2:                       # asked in the talk: do not ask again
                if d:
                    d["asked"] = True
                out.append(f"  ask the {x}: {v} or {v2}")
            elif d and d["value"] == v:
                out.append(f"  yes: the {x} is {v}")
            elif d and d["value"]:
                out.append(f"  no: the {x} is {d['value']}")
            elif d and v in d["cands"]:
                out.append(f"  maybe: " + " or ".join(d["cands"]))
            else:
                out.append(f"  I do not know if the {x} is {v}")
            return None
        m = re.match(r"Is (?:the |a |an )?([A-Za-z]+) (" + self.PREP_RE + r") (?:the |a |an )?([A-Za-z]+)\?$", text)
        if m:
            x, prep, y = self.stem(m.group(1).lower()), m.group(2), self.stem(m.group(3).lower())
            if [x, prep, y] in self.relations:
                out.append(f"  yes: {x} {prep} {y}")
            else:
                chain = self.derive(x, prep, y)
                if chain:
                    out.append(f"  yes: {x} {prep} " + f" {prep} ".join(chain[1:]))
                else:
                    now = [r for r in self.relations if r[0] == x and r[1] in self.EXCL]
                    if now and prep in self.EXCL and y not in [r[2] for r in now]:
                        _, p0, b0 = now[0]
                        where = [r for r in self.relations if r[0] == b0 and r[1] in self.EXCL]
                        tail = f" ({b0} {where[0][1]} {where[0][2]})" if where else ""
                        out.append(f"  no: {x} is {p0} {b0}{tail}")
                    else:
                        out.append(f"  I do not know if {x} is {prep} {y}")
            return None

        # By the way, about shogi. -> bring it back from the dictionary
        m = re.match(r"By the way, about ([a-z]+)", text)
        if m:
            word = m.group(1)
            entry = self.dictionary.get(word)
            if entry:
                entry["weight"] = 1.0
                self.seen_today.add(word)
                self.put(word, 0.8)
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
            known = self.dictionary.get(m.group(1))
            if self.speaker != "Folly" and known:
                meaning = known["meaning"]
                art = "an" if meaning[0] in "aeiou" else "a"
                out.append(f"  {m.group(1)} is {art} {meaning}")
            else:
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
        m = re.match(r"([A-Z][a-z]+) is an? ([a-z]+(?: [a-z]+)*)", text)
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
                # A meaning is a tag on a bundle of scenes, not the thing.
                # game -> board game says it more exactly. board game ->
                # video game is another branch: keep both, ask again.
                if self.words_end_with(self.kind_of(old["meaning"]),
                                       self.kind_of(meaning)):
                    self.seen_today.add(word)
                    old["weight"] = 1.0
                    out.append(f"  I know it: {word} is a {old['meaning']}")
                    return None
                if not self.words_end_with(self.kind_of(meaning),
                                           self.kind_of(old["meaning"])):
                    self.open_mismatch(word, [old["meaning"]], meaning, out)
                    return None
                note = f", more exact than: {old['meaning']}"
            n = self.learn(word, meaning, source=text)
            nest = re.match(r"^.+? in ([a-z]+)$", meaning)
            if nest and [word, "in", nest.group(1)] not in self.relations:
                self.relations.append([word, "in", nest.group(1)])
                for nm in (word, nest.group(1)):
                    if nm not in self.placenames:
                        self.placenames.append(nm)
            self.scene.append(text)
            if word not in self.scene_words:
                self.scene_words.append(word)
            self.link([word, self.head(meaning)])
            out.append(f"  learn {word} {meaning} (I can read {n} old lines now{note})")
            return None

        # Shogi is not a game. -> not so. If it clashes with what I know, ask.
        m = re.match(r"([A-Z][a-z]+) is not an? ([a-z]+(?: [a-z]+)*)", text)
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
            if old and not self.words_end_with(old["meaning"], meaning):
                # board game, and not a video game: no clash. Keep the denial.
                den = self.denied.setdefault(word, [])
                if meaning not in den:
                    den.append(meaning)
                self.seen_today.add(word)
                out.append(f"  not so: {word} is not a {meaning}")
                return None
            if not old:
                # I do not know it yet. Keep what it is not, for later.
                den = self.denied.setdefault(word, [])
                if meaning not in den:
                    den.append(meaning)
                out.append(f"  not so: {word} is not a {meaning}")
            # then it is read as a normal sentence: see the word, keep the claim

        # Forget shogi. / Please forget shogi.
        m = re.match(r"(?:Please )?forget (?:about )?(?:(?:the|a|an|my) )?([a-z]+)", text, re.I)
        if m:
            if m.group(1).lower() in ("it", "that", "this", "them"):
                self.ask_forget(m.group(1).lower(), out)     # gone is for good: ask first
                return None
            ok = self.forget(m.group(1).lower())
            out.append(f"  forget {m.group(1).lower()}: "
                       f"{'gone' if ok else 'I do not know it'}")
            return None

        # Good night. -> sleep
        if re.match(r"Good night", text):
            for l in self.review():
                out.append(l)
            faded, slipped = self.sleep(1)
            self.heart["stamina"] = min(1.0, self.heart["stamina"] + 0.7)
            out.append("  sleep")
            for w in faded:
                out.append(f"  {w} faded out of my head. Ask me and it comes back.")
            for w in slipped:
                out.append(f"  {w} slipped out of the margin. Nobody came back to it.")
            for f in self.forgot:
                out.append(f"  forgot: {f}. Nobody said it for {FORGET_DAYS} days.")
            return None

        # A normal sentence: see the unknown words
        for w in unknown:
            r = self.see(w, text)
            if r == "know":
                out.append(f"  see {w}: I know it")
            else:
                out.append(f"  see {w}: I do not know it yet ({self.margin[w]})")
        self.scene.append(text)
        self.wonder_about(text, unknown, out)
        self.order_in(text, out)
        self.cause_in(text, out)
        for w in unknown:
            if w not in self.scene_words:
                self.scene_words.append(w)
        self.link(unknown + [w for w in words
                             if w in FEELING or w in self.dictionary
                             or w in self.things])
        claim = None if (mind or is_rule or changed) else self.claim_of(text)   # a change is not kept again as "not"
        if claim:
            self.scene_claims.append(claim)
            out += self.say_claim(claim)
        if not is_rule:
            self.run_rules(text, out)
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
        else:                       # A, so B: A is why B; only B can be "not" here
            m = re.match(r"(.+?)(?:, so | so (?=(?:I|i|you|he|she|it|we|they|the|my)\b))(.+)$", main)
            if m and len(m.group(1).split()) >= 2 and len(m.group(2).split()) >= 2:
                cause, main = m.group(1), m.group(2)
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

    def room(self):
        """The room as a picture: Folly in the middle. Near things around her,
        far things at the edge, the margin dashed. Mermaid, to look at."""
        lines = ["graph TD", "  Folly((Folly))"]
        for x, kinds in sorted(self.props.items()):
            vals = [d["value"] for d in kinds.values() if d["value"]]
            if vals:
                lines.append(f'  {x}["{" ".join(vals)} {x}"]')
        shown = set()
        for x, prep, y in self.relations:
            lines.append(f"  {x} -->|{prep}| {y}")
            shown.update((x, y))
        for w in sorted(self.place):
            if w in shown or w == "Folly" or w == self.frame_kind:
                continue
            r = self._radius(w)
            if w in self.margin:
                lines.append(f"  {w} -.->|margin| Folly")
            elif r is not None and r > 2.0:
                lines.append(f"  {w} -->|far from| Folly")
            else:
                lines.append(f"  {w} -->|near| Folly")
        kind = self.frame_kind
        if kind:
            lines.append(f"  Folly -.->|in a {kind}| {kind}")
            have = set(self.place) | set(self.things)
            for item in KINDS[kind]:
                if item not in have:
                    lines.append(f"  {item}[/{item}?/] -.->|expect| {kind}")
        else:
            for kd, w in sorted(self.frame_guess.items(), key=lambda kv: -kv[1]):
                lines.append(f"  Folly -.->|maybe {w:.1f}| {kd}")
        for t in self.unplaced():
            lines.append(f"  {t} -.->|where?| Folly")
        return "\n".join(lines)

    def build_from_mermaid(self, text):
        """The other way: a diagram becomes places. A -->|on| B,
        A -- on --> B. The same as saying it in a sentence."""
        n = 0
        for line in text.splitlines():
            m = (re.match(r"\s*([A-Za-z]+)\s*-+>\|([a-z ]+)\|\s*([A-Za-z]+)\s*$", line)
                 or re.match(r"\s*([A-Za-z]+)\s*--\s*([a-z ]+?)\s*-->\s*([A-Za-z]+)\s*$", line))
            if not m:
                continue
            x, prep, y = m.groups()
            if prep not in self.DIRS and prep not in ("far from", "near"):
                continue
            if x != "Folly":
                x = x.lower() if x[0].islower() else x
            if y != "Folly":
                y = y.lower() if y[0].islower() else y
            if [x, prep, y] not in self.relations:
                self.relations.append([x, prep, y])
            self.things.add(x)
            self.place_relation(x, prep, y)
            n += 1
        return n

    def space(self):
        """Folly's room. Coordinates are kept places, not a picture
        recomputed from links: near is in her scene, far is faded,
        margin waits at the edge, air hangs over the scene with
        no place at all. People who speak are in the room."""
        words = set()
        for k in self.links:
            words.update(k.split("|"))
        words.update(self.dictionary)
        air = sorted(w for w in words if w not in self.things
                     and w not in self.dictionary)
        lines = ["space", "  Folly 0.0 0.0 0.0"]
        for w in sorted(self.place):
            if w in air:
                continue
            x, y, z = self.place[w]
            tag = " margin" if w in self.margin else ""
            if self.is_known(w):
                lines.append(f"  {w} {x:.1f} {y:.1f} {z:.1f}{tag}")
            else:           # how far is kept, which way is not known
                r = self._radius(w) or 0.0
                lines.append(f"  {w} ? {'near' if r < 2.0 else 'far'}{tag}")
        for x, prep, y in self.relations:
            lines.append(f"  {x} {prep} {y}")
        if air:
            lines.append("air: " + ", ".join(air))
        return "\n".join(lines)

    def run(self, text):
        out = []
        for raw in text.lstrip("\ufeff").splitlines():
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
                self.start_talk()
                continue
            if line in ("Later.", "Later"):
                self.pending_forget = None
                self._talk = None
                out.append("Later.")
                out.append("  scene end. I keep the scene, not only the end.")
                feeling = sorted(set(self.scene_feeling))
                if feeling:
                    out.append("  keep feeling: " + ", ".join(feeling))
                    for w in self.scene_words:
                        self.bump(w, SCENE_KEEP)
                        self.come_near(w, factor=0.8)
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
                self.last_event = None
                continue
            # [forget: shogi] is the hard way: no question, even while she sleeps.
            # Only a whole line counts, so the words inside a sentence cannot do it.
            k = re.match(r"(?:[A-Z][a-z]+: )?\[forget: *([^\]]*)\]$", line, re.I)
            if k:
                self.force_forget(k.group(1), out)
                continue
            m = re.match(r"([A-Z][a-z]+): (.+)$", line)
            if not m:
                safe = tag_secrets(line)[0]
                for w, t in self.TAG_SAY.items():
                    safe = safe.replace(w, t)
                out.append(f"I cannot read this line: {safe}")
                continue
            n = len(out)
            self.read_line(m.group(1), m.group(2), out)
            for i in range(n + 1, len(out)):      # after the echo of the line
                out[i] = self.pretty(out[i])
        # She has a speaking budget: one question per break. The rest wait,
        # and nothing is marked as asked until it is really said.
        asks = []
        for w in self.ask():
            asks.append(lambda w=w: f"What is {w}?" + (
                f" Maybe {self.wonders[w]['text']}." if w in self.wonders else ""))
        for w, d in self.mismatch.items():
            if not d["asked"]:
                def q(w=w, d=d):
                    d["asked"] = True
                    qq = self.question_for(w, d["cands"])
                    return FILLERS["hesitate"] + " " + qq[0].lower() + qq[1:]
                asks.append(q)
        for x, kinds in self.props.items():
            for kind, d in kinds.items():
                if len(d["cands"]) > 1 and not d["asked"]:
                    def q(x=x, kind=kind, d=d):
                        d["asked"] = True
                        return self.prop_question(x, kind, d["cands"])
                    asks.append(q)
        for r in self.arrows:
            if r["means"] is None and not r["asked"]:
                def q(r=r):
                    r["asked"] = True
                    return FILLERS["hesitate"] + f" does the arrow from the {r['a']} to the {r['b']} join, move, or look?"
                asks.append(q)
        for x, h in self.held_loc.items():
            if not h["asked"]:
                def q(x=x, h=h):
                    h["asked"] = True
                    return FILLERS["hesitate"] + f" is the {x} " + " or ".join(f"{p} the {b}" for p, b in h["cands"]) + "?"
                asks.append(q)
        for kind, w in sorted(self.frame_guess.items(), key=lambda kv: -kv[1]):
            if w >= GUESS_ASK and kind not in self.frame_asked and not self.frame_kind:
                def q(kind=kind):
                    self.frame_asked.append(kind)
                    return f"Is this a {kind}?"
                asks.append(q)
        for p_ in sorted({w[2] for w in self.facing_wait}):
            def q(p_=p_):
                return (f"Where is {p_}?" if p_ in self.heading and not self.is_known(p_)
                        else f"Which way does {p_} face?")
            asks.append(q)
        if not self.here:
            for n, c in sorted(self.name_seen.items(), key=lambda kv: -kv[1]):
                if c >= 2 and n not in self.here_asked and n in self.placenames:
                    def q(n=n):
                        self.here_asked.append(n)
                        return f"Is this {n.capitalize()}?"
                    asks.append(q)
                    break
        for t in self.unplaced():
            def q(t=t):
                self.where_asked.append(t)
                return f"Where is the {t}?"
            asks.append(q)
        budget = self.speaking_budget(out)
        for q in asks[:budget]:
            out.append("Folly: " + self.pretty(q()))
        if budget:
            self.talk_first(out)
        if len(asks) > budget:
            n = len(asks) - budget
            out.append(f"  ({n} more question{'s wait' if n > 1 else ' waits'} for the next break)")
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
                out.append(f"  {self.pretty(k.replace('|', ' - '))} {w:.1f}")
        if self.margin:
            out.append("In the margin:")
            for w, n in self.margin.most_common():
                out.append(self.pretty(f"  {w} ({n})"))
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
    if path == "--train":                 # read texts; keep only counts
        files = [a for a in argv[2:] if not a.startswith("--") and a != (argv[argv.index("--state") + 1] if "--state" in argv else None)]
        f = Foliage(argv[argv.index("--state") + 1] if "--state" in argv else None)
        for fn in files:
            with open(fn, encoding="utf-8") as fh:
                n, k, u = f.train(fh.read())
            print(f"read a text: {n} sentences, {k} known words, {u} not known")
        print("Often seen, not known (maybe basic words):")
        print("\n".join(f.candidates()) or "  none yet")
        f.save()
        return 0
    if path == "--skcx":                  # a shared board in: scene read, candidates kept apart
        import zipfile
        with zipfile.ZipFile(argv[2]) as z:
            names = z.namelist()
            if "mimetype" not in names or not z.read("mimetype").decode("utf-8").strip().startswith("application/vnd.skcx"):
                print("this is not a .skcx board")
                return 1
            scene = z.read("scene.txt").decode("utf-8") if "scene.txt" in names else ""
            cands = z.read("candidates.txt").decode("utf-8") if "candidates.txt" in names else ""
            marks = z.read("annotations/marks.txt").decode("utf-8") if "annotations/marks.txt" in names else ""
            board = z.read("annotations/board.mmd").decode("utf-8") if "annotations/board.mmd" in names else ""
        # marks drawn by a person: circle X / arrow A -> B, each read as a sentence
        add = []
        for line in marks.splitlines():
            mm = re.match(r"^circle (\w+)$", line.strip())
            if mm:
                add.append(f"Human: I circle the {mm.group(1)}.")
            mm = re.match(r"^arrow (\w+) -> (\w+)$", line.strip())
            if mm:
                add.append(f"Human: I draw an arrow from the {mm.group(1)} to the {mm.group(2)}.")
        # fixed shapes, not hand lines: a Mermaid board. ((x)) = circled thing,
        # A --> B = arrow (open), A -->|move| B = arrow already said to mean move.
        for line in board.splitlines():
            for mm in re.finditer(r"\b(\w+)\(\((\w+)\)\)", line):
                if mm.group(2) != "Folly":
                    add.append(f"Human: I circle the {mm.group(2)}.")
            mm = re.search(r"(\w+)(?:\(\(\w+\)\))?\s*(?:-->|-\.->|---)\s*(?:\|(\w+)\|\s*)?(\w+)", line)
            if mm and mm.group(2) in (None, "join", "move", "look"):
                add.append(f"Human: I draw an arrow from the {mm.group(1)} to the {mm.group(3)}.")
                if mm.group(2):
                    add.append(f"Human: The arrow means {mm.group(2)}.")
        if add:
            scene = scene.rstrip("\n")
            scene = scene[:-len("Later.")].rstrip("\n") if scene.endswith("Later.") else scene
            scene += "\n" + "\n".join(add) + "\nLater.\n"
        f = Foliage(argv[argv.index("--state") + 1] if "--state" in argv else None)
        scene_in = scene
        print(f.run(scene))
        print("Candidates on the board (not settled, kept side by side):")
        for line in cands.splitlines():
            if line.strip() and not line.startswith("#"):
                t = line.strip()
                print("  " + (t[:-len("(maybe)")].rstrip() + " (maybe) [undecided]" if t.endswith("(maybe)") else t))
        f.save()
        if "--write" in argv:             # the board back: scene as it was, her view as shapes
            import zipfile
            outp = argv[argv.index("--write") + 1]
            base = re.sub(r"\n(?:Human: .*\n)+(?=Later\.)", "\n", scene_in.rstrip("\n") + "\n")
            held = "\n".join(f.pondering()) or "# nothing held"
            with zipfile.ZipFile(outp, "w") as z:
                z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.skcx+zip", compress_type=zipfile.ZIP_STORED)
                z.writestr("scene.txt", scene.split("\nHuman: ")[0].rstrip("\n") + ("\nLater.\n" if "Later." in scene else "\n"))
                z.writestr("candidates.txt", "# Candidates, not settled. Why each is held is in [ ].\n" + held + "\n")
                z.writestr("annotations/board.mmd", f.board_mermaid())
            print(f"wrote the board: {outp}")
        return 0
    if path == "--from-drawio":           # a floor plan in, a home.txt out
        rooms, joins, outside = parse_drawio(argv[2])
        print("# The house she and Luna live in. Made from a draw.io floor plan:")
        print("#   python3 foliage.py --from-drawio plan.drawio.xml > home.txt")
        print("# room: name | x y width height   door: a - b   usual: room | things   start: room")
        for k, (x, y, w, h) in rooms.items():
            print(f"room: {k} | {x:g} {y:g} {w:g} {h:g}")
        for a, b in joins:
            print(f"door: {a} - {b}")
        print(f"outside: {outside}")
        return 0
    if path == "--chew":                  # a raw page in, its meaning out
        with open(argv[2], encoding="utf-8") as fh:
            raw = fh.read()
        f = Foliage(argv[argv.index("--state") + 1] if "--state" in argv else None)
        r = f.chew(raw)
        print(f"page: {r['sentences']} sentences, {r['words']} words")
        print("kept: " + ", ".join(f"{v} {k}" for k, v in r["kept"].items() if v > 0))
        print(f"not understood, left in the margin: {r['margin']} words")
        if f.relations:
            print("places and relations:")
            for a, p_, b in f.relations[:20]:
                print(f"  {a} {p_} {b}")
        if f.minds:
            print("who thinks what: " + str(len(f.minds)))
        if f.causes:
            print("reasons: " + str(len(f.causes)))
        f.save()
        return 0
    if path == "--from-mermaid":          # a diagram in, the room out
        f = Foliage(None)
        with open(argv[2], encoding="utf-8") as fh:
            print(f"built {f.build_from_mermaid(fh.read())} places from the diagram")
        print(f.space())
        return 0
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
    if "--room" in argv:
        print()
        print(f.room())
    if "--mermaid" in argv:
        print()
        print(f.mermaid())
    return 0


def cli(argv):
    """main, but a wrong name or a broken file is said in one line."""
    needs = ("--state", "--skcx", "--chew", "--from-mermaid", "--from-drawio", "--write")
    for i, a in enumerate(argv):
        if a in needs and (i + 1 >= len(argv) or argv[i + 1].startswith("--")):
            print(f"{a} needs a file name", file=sys.stderr)
            return 1
    try:
        return main(argv)
    except json.JSONDecodeError as e:
        print(f"the state file is broken: {e}", file=sys.stderr)
    except UnicodeDecodeError:
        print("cannot read the file: it is not UTF-8 text", file=sys.stderr)
    except OSError as e:
        print(f"cannot open the file: {e.filename}: {e.strerror}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(cli(sys.argv))
