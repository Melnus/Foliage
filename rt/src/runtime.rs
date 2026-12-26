// The part that is ported so far: the shell of a run.
//   blank and # lines go by, "Hi Folly." opens a scene, "Later." closes it,
//   "Name: sentence" is echoed. Reading the sentence is not ported yet.
use crate::irregular::IRREGULAR;
use crate::tables::{expand_short, same_words, Tables};
use regex::Regex;
use std::collections::{BTreeMap, BTreeSet};

#[derive(Clone)]
pub struct SceneRec {
    words: Vec<String>,
    lines: Vec<String>,
    claims: Vec<Claim>,
    day: u32,
    feeling: Vec<String>,
    feeling_weight: f32,
    lines_weight: f32,
}

#[derive(Clone)]
pub struct Entry {
    keep: f64,
    source: String,
    was: Vec<String>,
    meaning: String,
    weight: f32,
}

#[derive(Clone)]
pub struct PropD {
    value: Option<String>,
    cands: Vec<String>,
    asked: bool,
}

#[derive(Clone)]
pub struct Pending {
    word: String,
    cands: Vec<String>,
    asked: bool,
}

#[derive(Clone)]
pub struct Talk {
    links: Vec<(String, f32)>,
    here: Option<String>,
    frame_kind: Option<String>,
    causes: Vec<(String, String)>,
    minds: Vec<(String, Vec<(String, String, bool)>)>,
    last_person: String,
    here_asked: Vec<String>,
    names: Vec<String>,
    placenames: Vec<String>,
    name_seen: Vec<(String, u32)>,
    counts: Vec<(String, Vec<(String, i64)>)>,
    last_count: Option<(String, String)>,
    focus: Vec<String>,
    props: Vec<(String, Vec<(String, PropD)>)>,
    relations: Vec<[String; 3]>,
    persons: Vec<String>,
    wonders: Vec<(String, String, u32)>,
    timeline: Vec<(String, i64)>,
    before: Vec<(String, String)>,
    last_event: Option<String>,
    scene_words: Vec<String>,
    scene: Vec<String>,
    scene_feeling: Vec<String>,
    why_wait: Option<String>,
    x_rules: Vec<Rule>,
    x_acts: Vec<(String, String)>,
    x_told: BTreeMap<String, (u32, String)>,
    x_told_tag: Vec<(String, String, String)>,
    x_vague: Vec<(String, String, Option<String>)>,
    x_more: Vec<[String; 3]>,
    x_friends: Vec<[String; 2]>,
    x_weather: Option<(String, u32)>,
    x_temp: Option<(String, u32)>,
    x_own: Vec<[String; 3]>,
    x_poss: Vec<[String; 3]>,
    x_facing_wait: Vec<[String; 3]>,
    x_known: Vec<String>,
    x_heading: BTreeMap<String, String>,
    x_held_loc: Vec<(String, Vec<[String; 2]>, bool)>,
    x_meant: Vec<(String, Vec<String>)>,
    x_instances: Vec<(String, String, usize)>,
    x_ones: BTreeMap<String, usize>,
    x_arrows: Vec<(String, String, Option<String>, bool)>,
    x_circled: Vec<String>,
    x_doubts: Vec<Doubt>,
    x_pending_doubt: Option<Doubt>,
    x_luna: Option<Box<Foliage>>,
    x_luna_life: LunaLife,
}

#[derive(Clone, Default)]
pub struct Heart {
    liking: f64,
    ease: f64,
    tired: u32,
    topics: Vec<String>,
}

#[derive(Clone)]
pub struct NestedE {
    who: String,
    kind: String,
    text: String,
    of: String,
    kind2: String,
    neg2: bool,
    text2: String,
}

#[derive(Clone)]
pub struct Rule {
    when: String,
    kind: String,
    arg: String,
    w: f32,
    state: bool,
    seen: Vec<String>,
}

#[derive(Clone, Default)]
pub struct Home {
    rooms: Vec<String>,
    doors: Vec<(String, String)>,
    usual: BTreeMap<String, String>,
    start: Option<String>,
    outside: Option<String>,
    say: Vec<(String, String)>,
    sleep: Option<String>,
    owner: Vec<(String, String)>,
}

impl Home {
    fn load() -> Home {
        let mut h = Home::default();
        for l in std::fs::read_to_string("../lang/home.txt").unwrap_or_default().lines() {
            let l = l.split('#').next().unwrap().trim();
            let Some((k, v)) = l.split_once(':') else { continue };
            let (k, v) = (k.trim(), v.trim());
            match k {
                "room" => h.rooms.push(v.split('|').next().unwrap().trim().to_string()),
                "door" => if let Some((a, b)) = v.split_once('-') { h.doors.push((a.trim().into(), b.trim().into())) },
                "usual" => if let Some((r, ts)) = v.split_once('|') { for t in ts.split_whitespace() { h.usual.insert(t.to_string(), r.trim().to_string()); } },
                "say" => if let Some((r, how)) = v.split_once('|') { h.say.push((r.trim().into(), how.trim().into())) },
                "sleep" => h.sleep = Some(v.to_string()),
                "owner" => if let Some((r, w)) = v.split_once('|') { h.owner.push((r.trim().into(), w.trim().into())) },
                "start" => h.start = Some(v.to_string()),
                "outside" => h.outside = Some(v.to_string()),
                _ => {}
            }
        }
        h
    }
    fn rname(&self, room: &str) -> String {
        self.say.iter().find(|x| x.0 == room).map(|x| x.1.clone()).unwrap_or_else(|| format!("the {room}"))
    }
}

#[derive(Clone)]
pub struct LunaAct {
    kind: String,
    say: String,
    prep: String,
    things: Vec<String>,
}

#[derive(Clone)]
pub struct LunaLife {
    energy: f64,
    ticks: u32,
    doing: Option<String>,
    seen: Vec<String>,
    heard: Vec<String>,
    room: String,
    path: Vec<String>,
    pending: Option<(usize, Option<String>, String)>,
}

#[derive(Clone, PartialEq)]
struct Doubt {
    kind: String,
    value: Vec<String>,
    yes: String,
    not_: String,
    about: Vec<String>,
    ask: String,
    old: bool,
}

#[derive(Clone)]
pub struct Foliage {
    last_talker: String,
    told_tag: Vec<(String, String, String)>,
    rules: Vec<Rule>,
    acts: Vec<(String, String)>,
    undo: Option<Box<(Foliage, String, String, String)>>,
    nested: Vec<NestedE>,
    more: Vec<[String; 3]>,
    friends: Vec<[String; 2]>,
    weather: Option<(String, u32)>,
    temp: Option<(String, u32)>,
    weather_not: Option<(String, u32)>,
    place: BTreeMap<String, [f64; 3]>,
    known: Vec<String>,
    heading: BTreeMap<String, String>,
    facing_wait: Vec<[String; 3]>,
    own: Vec<[String; 3]>,
    poss: Vec<[String; 3]>,
    seen_today: BTreeSet<String>,
    margin_weight: BTreeMap<String, f64>,
    margin_keep: BTreeMap<String, f64>,
    line_unknown: Vec<String>,
    instances: Vec<(String, String, usize)>,
    ones: BTreeMap<String, usize>,
    meant: Vec<(String, Vec<String>)>,
    scene_claims: Vec<Claim>,
    told: BTreeMap<String, (u32, String)>,
    stamina: f64,
    people_heart: Vec<(String, Heart)>,
    talkers: Vec<String>,
    talk: Option<Talk>,
    talk_forgot: Vec<String>,
    tb: Tables,
    dictionary: BTreeMap<String, Entry>,
    mismatch: Vec<Pending>,
    links: Vec<(String, f32)>,
    margin: Vec<(String, u32)>,
    here: Option<String>,
    frame_kind: Option<String>,
    causes: Vec<(String, String)>,
    last_why: Option<String>,
    why_wait: Option<String>,
    minds: Vec<(String, Vec<(String, String, bool)>)>,
    last_person: String,
    here_asked: Vec<String>,
    names: Vec<String>,
    placenames: Vec<String>,
    name_seen: Vec<(String, u32)>,
    counts: Vec<(String, Vec<(String, i64)>)>,
    last_count: Option<(String, String)>,
    arrows: Vec<(String, String, Option<String>, bool)>,
    circled: Vec<String>,
    src: BTreeMap<String, (String, u32)>,
    usual: Vec<[String; 3]>,
    doubts: Vec<Doubt>,
    pending_doubt: Option<Doubt>,
    home: Home,
    vague: Vec<(String, String, Option<String>)>,
    last_named: Vec<String>,
    named_ago: u32,
    compounds: Vec<(String, Option<bool>)>,
    pairs: BTreeMap<String, u32>,
    pending_compound: Option<String>,
    held_loc: Vec<(String, Vec<[String; 2]>, bool)>,
    luna: Option<Box<Foliage>>,
    is_luna: bool,
    luna_life: LunaLife,
    luna_acts: Vec<LunaAct>,
    clock: Option<i32>,
    asleep: bool,
    dreams: Vec<String>,
    heart_room: String,
    rh: (i32, i32, i32),
    raw_sentence: bool,
    dict_order: Vec<String>,
    told_seq: BTreeMap<String, u64>,
    seq_n: u64,
    focus: Vec<String>,
    pending_forget: Option<(String, Vec<String>)>,
    props: Vec<(String, Vec<(String, PropD)>)>,
    kinds: Vec<(String, Vec<String>)>,
    frame_guess: Vec<(String, f32)>,
    frame_asked: Vec<String>,
    where_asked: Vec<String>,
    relations: Vec<[String; 3]>,
    transitive: BTreeSet<String>,
    seed: BTreeSet<String>,
    margin_lines: BTreeMap<String, usize>,
    speaker: String,
    things: BTreeSet<String>,
    persons: Vec<String>,
    not_thing: BTreeSet<String>,
    frames: Vec<(String, String)>,
    wonders: Vec<(String, String, u32)>,
    timeline: Vec<(String, i64)>,
    before: Vec<(String, String)>,
    last_event: Option<String>,
    denied: BTreeMap<String, Vec<String>>,
    scene_words: Vec<String>,
    scene: Vec<String>,
    scene_feeling: Vec<String>,
    scenes: Vec<SceneRec>,
    day: u32,
}

impl Foliage {
    pub fn new() -> Self {
        let tb = Tables::load("../lang");
        let mut things = tb.section("things");
        things.extend(tb.section("people"));
        let mut not_thing = BTreeSet::new();
        for n in ["be and do", "small words", "time", "feeling", "how it is", "go and move", "place", "calendar",
                  "more words", "adverbs and old words", "verbs"] {
            not_thing.extend(tb.section(n));
        }
        let mut frames: Vec<(String, String)> = std::fs::read_to_string("../lang/frames.txt")
            .unwrap_or_default()
            .lines()
            .filter_map(|l| {
                let l = l.split('#').next().unwrap_or("").trim().to_string();
                l.split_once(':').map(|(k, v)| (k.trim().to_string(), v.trim().to_string()))
            })
            .collect();
        frames.sort_by_key(|f| std::cmp::Reverse(f.0.len()));
        let seed = things.clone();
        Foliage { told_seq: BTreeMap::new(), seq_n: 0, dict_order: vec![], luna: None, is_luna: false, luna_life: LunaLife { energy: 1.0, ticks: 0, doing: None, seen: vec![], heard: vec![], room: Home::load().start.unwrap_or_default(), path: vec![], pending: None }, luna_acts: Self::load_luna(), clock: None, asleep: false, dreams: vec![], heart_room: Home::load().start.unwrap_or_default(), rh: Self::load_rhythm(), raw_sentence: false, held_loc: vec![], compounds: vec![], pairs: BTreeMap::new(), pending_compound: None, last_named: vec![], named_ago: 0, home: Home::load(), vague: vec![], doubts: vec![], pending_doubt: None, src: BTreeMap::new(), usual: vec![], arrows: vec![], circled: vec![], last_talker: String::new(), told_tag: vec![], rules: vec![], acts: vec![], undo: None, nested: vec![], more: vec![], friends: vec![], weather: None, temp: None, weather_not: None, place: BTreeMap::new(), known: vec![], heading: BTreeMap::new(), facing_wait: vec![], own: vec![], poss: vec![], seen_today: BTreeSet::new(), margin_weight: BTreeMap::new(), margin_keep: BTreeMap::new(), line_unknown: vec![], instances: vec![], ones: BTreeMap::new(), meant: vec![], scene_claims: vec![], told: BTreeMap::new(), stamina: 1.0, people_heart: vec![], talkers: vec![], talk: None, talk_forgot: vec![], seed, things, persons: vec![], not_thing, frames, wonders: vec![], timeline: vec![], before: vec![], last_event: None, tb, dictionary: BTreeMap::new(), mismatch: vec![], links: vec![], margin: vec![], here: None, frame_kind: None, causes: vec![], last_why: None, why_wait: None, minds: vec![], last_person: String::new(), here_asked: vec![], names: vec![], placenames: vec![], name_seen: vec![], counts: vec![], last_count: None, focus: vec![], pending_forget: None, props: vec![], kinds: Self::load_kinds(), frame_guess: vec![], frame_asked: vec![], where_asked: vec![], relations: vec![], transitive: Self::load_transitive(),  margin_lines: BTreeMap::new(), speaker: String::new(), denied: BTreeMap::new(), scene_words: vec![], scene: vec![], scene_feeling: vec![], scenes: vec![], day: 1 }
    }

    pub fn run(&mut self, text: &str) -> String {
        let mut out: Vec<String> = vec![];
        for raw in text.trim_start_matches('\u{feff}').lines() {
            let line = raw.trim();
            if line.is_empty() || line.starts_with('#') {
                continue;
            }
            if line == "Hi Folly." || line == "Hi Folly" {
                out.push("Hi Folly.".into());
                out.push("  scene start".into());
                self.scene.clear();
                self.scene_claims.clear();
                self.scene_feeling.clear();
                self.scene_words.clear();
                self.start_talk();
                continue;
            }
            if line == "Later." || line == "Later" {
                out.push("Later.".into());
                self.pending_forget = None;
                self.talk = None;
                out.push("  scene end. I keep the scene, not only the end.".into());
                let mut fl = self.scene_feeling.clone();
                fl.sort();
                fl.dedup();
                if !fl.is_empty() {
                    out.push(format!("  keep feeling: {}", fl.join(", ")));
                    for w in self.scene_words.clone() {
                        self.bump(&w, 0.4);
                        self.come_near_f(&w, 0.8, 0.5);
                    }
                }
                if !self.scene.is_empty() {
                    let mut f = self.scene_feeling.clone();
                    f.sort();
                    f.dedup();
                    self.scenes.push(SceneRec {
                        words: self.scene_words.clone(),
                        lines: self.scene.clone(),
                        claims: self.scene_claims.clone(),
                        day: self.day,
                        feeling_weight: if f.is_empty() { 0.5 } else { 1.0 },
                        feeling: f,
                        lines_weight: 1.0,
                    });
                }
                self.scene.clear();
                self.scene_claims.clear();
                self.scene_feeling.clear();
                continue;
            }
            if let Some(k) = Regex::new(r"(?i)^(?:[A-Z][a-z]+: )?\[forget: *([^\]]*)\]$").unwrap().captures(line) {
                self.force_forget(&k[1], &mut out);
                continue;
            }
            match line.split_once(": ") {
                Some((name, rest)) if is_name(name) => {
                    let (tagged, kinds) = Self::tag_secrets(rest);
                    let mut shown = tagged.clone();
                    for (w, t) in Self::TAG_SAY {
                        shown = shown.replace(w, t);
                    }
                    out.push(format!("{name}: {shown}"));
                    if !kinds.is_empty() {
                        for c in Regex::new(r"\b(My|Your|His|Her|[A-Z][a-z]+'s) ([a-z]+(?: [a-z]+)?) is (tag[a-z]+)").unwrap().captures_iter(&tagged) {
                            let owner = match &c[1] {
                                "My" => name.to_string(),
                                "Your" => "you".to_string(),
                                "His" | "Her" => c[1].replace("'s", "").to_lowercase(),
                                o => o[..o.len() - 2].to_string(),
                            };
                            self.told_tag.retain(|t| !(t.0 == owner && t.1 == c[2]));
                            self.told_tag.push((owner, c[2].to_string(), c[3].to_string()));
                        }
                        let mut says: Vec<String> = vec![];
                        for k in &kinds {
                            let say = Self::tag_rules().into_iter().find(|r| &r.0 == k).unwrap().1;
                            if !says.contains(&say) {
                                says.push(say);
                            }
                        }
                        out.push(format!("  tagged: {} (kept out of sight)", says.join(", ")));
                    }
                    self.read_line(name, &tagged, &mut out);
                }
                _ => out.push(format!("I cannot read this line: {line}")),
            }
        }
        // She asks one question at a break. The rest wait.
        enum Ask { Held(usize), Text(String), Mismatch(usize), Frame(String), Where(String), Prop(String, String), Here(String), Arrow(usize) }
        let mut asks: Vec<Ask> = vec![];
        for (w, n) in self.margin.iter() {
            if *n >= 3 {
                match self.wonders.iter().find(|x| &x.0 == w) {
                    Some(x) => asks.push(Ask::Text(format!("What is {w}? Maybe {}.", x.1))),
                    None => asks.push(Ask::Text(format!("What is {w}?"))),
                }
            }
        }
        for (i, p) in self.mismatch.iter().enumerate() {
            if !p.asked {
                asks.push(Ask::Mismatch(i));
            }
        }
        for (x, ks) in &self.props {
            for (k, d) in ks {
                if d.cands.len() > 1 && !d.asked {
                    asks.push(Ask::Prop(x.clone(), k.clone()));
                }
            }
        }
        for (i, h) in self.held_loc.iter().enumerate() {
            if !h.2 {
                asks.push(Ask::Held(i));
            }
        }
        for (i, r) in self.arrows.iter().enumerate() {
            if r.2.is_none() && !r.3 {
                asks.push(Ask::Arrow(i));
            }
        }
        let mut strong: Vec<(String, f32)> = self.frame_guess.iter().filter(|g| g.1 >= 0.6 && !self.frame_asked.contains(&g.0) && self.frame_kind.is_none()).cloned().collect();
        strong.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
        for (k, _) in strong {
            asks.push(Ask::Frame(k));
        }
        let mut fw: Vec<String> = self.facing_wait.iter().map(|w| w[2].clone()).collect();
        fw.sort();
        fw.dedup();
        for p in fw {
            asks.push(Ask::Text(if self.heading.contains_key(&p) && !self.is_known(&p) { format!("Where is {p}?") } else { format!("Which way does {p} face?") }));
        }
        let mut ns = self.name_seen.clone();
        ns.sort_by(|a, b| b.1.cmp(&a.1));
        if self.here.is_none() {
          if let Some((n, _)) = ns.iter().find(|(n, c)| *c >= 2 && !self.here_asked.contains(n) && self.placenames.contains(n)) {
            asks.push(Ask::Here(n.clone()));
        }
        }
        for y in self.unplaced() {
            asks.push(Ask::Where(y));
        }
        let total = asks.len();
        let budget = self.speaking_budget(&mut out);
        if let Some(first) = asks.into_iter().take(budget).next() {
            let line = match first {
                Ask::Text(t) => t,
                Ask::Mismatch(i) => {
                    let p = &mut self.mismatch[i];
                    p.asked = true;
                    let q = if p.cands.len() == 2 && (format!("not {}", p.cands[0]) == p.cands[1] || format!("not {}", p.cands[1]) == p.cands[0]) {
                        let yes = if !p.cands[0].starts_with("not ") { &p.cands[0] } else { &p.cands[1] };
                        format!("Is {} a {}?", p.word, yes)
                    } else {
                        let mut shown = p.cands.clone();
                        shown.sort_by_key(|c| c.starts_with("not "));
                        format!("Is {} {}?", p.word, shown.iter().map(|c| said_kind(c)).collect::<Vec<_>>().join(" or "))
                    };
                    let mut cs = q.chars();
                    format!("Hmm, {}", cs.next().unwrap().to_lowercase().collect::<String>() + cs.as_str())
                }
                Ask::Prop(x, k) => {
                    let d = self.prop_slot(&x, &k).unwrap();
                    d.asked = true;
                    format!("Is the {x} {}?", d.cands.join(" or "))
                }
                Ask::Held(i) => {
                    self.held_loc[i].2 = true;
                    let h = &self.held_loc[i];
                    format!("Hmm, is the {} {}?", h.0, h.1.iter().map(|c| format!("{} the {}", c[0], c[1])).collect::<Vec<_>>().join(" or "))
                }
                Ask::Arrow(i) => {
                    self.arrows[i].3 = true;
                    format!("Hmm, does the arrow from the {} to the {} join, move, or look?", self.arrows[i].0, self.arrows[i].1)
                }
                Ask::Here(n) => {
                    self.here_asked.push(n.clone());
                    let mut c = n.chars();
                    format!("Is this {}?", c.next().unwrap().to_uppercase().collect::<String>() + c.as_str())
                }
                Ask::Frame(k) => {
                    self.frame_asked.push(k.clone());
                    format!("Is this a {k}?")
                }
                Ask::Where(y) => {
                    self.where_asked.push(y.clone());
                    format!("Where is the {y}?")
                }
            };
            out.push(format!("Folly: {line}"));
        }
        if budget > 0 {
            self.talk_first(&mut out);
        }
        if total > budget {
            let n = total - budget;
            out.push(format!("  ({n} more question{} for the next break)", if n > 1 { "s wait" } else { " waits" }));
        }
        out.push("In my head:".into());
        let head_: Vec<_> = self.dictionary.iter().filter(|(_, e)| e.weight >= 0.3).collect();
        if head_.is_empty() {
            out.push("  nothing yet".into());
        }
        for (w, e) in head_ {
            out.push(format!("  {w} {} weight {:.2}", e.meaning, e.weight));
        }

        if !self.links.is_empty() {
            out.push("Links:".into());
            let mut l = self.links.clone();
            l.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
            for (k, w) in l.iter().take(8) {
                out.push(format!("  {} {:.1}", k.replace('|', " - "), w));
            }
        }
        if !self.margin.is_empty() {
            out.push("In the margin:".into());
            let mut m = self.margin.clone();
            m.sort_by(|a, b| b.1.cmp(&a.1));
            for (w, n) in m {
                out.push(format!("  {w} ({n})"));
            }
        }
        if !self.scenes.is_empty() {
            out.push("Scenes:".into());
            for sc in &self.scenes {
                let feel = if sc.feeling.is_empty() { "none".to_string() } else { sc.feeling.join(", ") };
                out.push(format!("  day {} feeling {} {:.2} lines {:.2}", sc.day, feel, sc.feeling_weight, sc.lines_weight));
            }
        }
        let out: Vec<String> = out.iter().map(|l| {
            let mut l = self.pretty_inst(l);
            for (w, t) in Self::TAG_SAY {
                l = l.replace(w, t);
            }
            l
        }).collect();
        let mut s = out.join("\n");
        s.push('\n');
        s
    }
}

fn words_of(s: &str) -> Vec<String> {
    s.split(|c: char| !c.is_ascii_lowercase()).filter(|w| !w.is_empty()).map(String::from).collect()
}

/// What a sentence says, and how sure: not, want, may, if, because.
/// A claim is not a fact. It is kept with the scene, as it was said.
#[derive(Clone)]
pub struct Claim {
    text: String,
    tags: Vec<&'static str>,
    cond: Option<String>,
    because: Option<String>,
}

const SO_NEXT: [&str; 9] = ["I", "i", "you", "he", "she", "it", "we", "they", "the"];

fn find_so(main: &str) -> Option<(String, String)> {
    // "A, so B" or "A so B" (B starts with a plain subject word): A is why B
    let mut from = 0;
    while let Some(pos) = main[from..].find(" so ").map(|p| p + from).or(None) {
        let comma = pos > 0 && main.as_bytes()[pos - 1] == b',';
        let (a, rest) = if comma { (&main[..pos - 1], &main[pos + 4..]) } else { (&main[..pos], &main[pos + 4..]) };
        let first = rest.split(|c: char| !c.is_alphanumeric() && c != '_').next().unwrap_or("");
        if comma || SO_NEXT.contains(&first) || first == "my" {
            return Some((a.to_string(), rest.to_string()));
        }
        from = pos + 1;
    }
    None
}

pub fn claim_of(text: &str) -> Option<Claim> {
    if text.ends_with('?') {
        return None;
    }
    let mut main = text.trim().trim_end_matches(|c| c == '.' || c == '!').to_string();
    let (mut cond, mut cause) = (None, None);
    if let Some(rest) = main.strip_prefix("If ") {
        if let Some((c, m)) = rest.split_once(", ") {
            cond = Some(c.to_string());
            main = m.to_string();
        }
    }
    if let Some(pos) = main.find(" because ") {
        let a = main[..pos].trim_end_matches(',').to_string();
        cause = Some(main[pos + 9..].to_string());
        main = a;
    } else if let Some((a, b)) = find_so(&main) {
        if a.split_whitespace().count() >= 2 && b.split_whitespace().count() >= 2 {
            cause = Some(a);
            main = b;
        }
    }
    let ws = words_of(&main.to_lowercase());
    let mut tags: Vec<&'static str> = ["not", "want", "may"].into_iter().filter(|t| ws.iter().any(|w| w == t)).collect();
    if tags.contains(&"may") {
        tags.retain(|t| *t != "not"); // "may not go" is a maybe, not a plain no
    }
    if tags.is_empty() && cond.is_none() && cause.is_none() {
        return None;
    }
    Some(Claim { text: main, tags, cond, because: cause })
}

pub fn say_claim(c: &Claim) -> Vec<String> {
    let mut o = vec![];
    if c.tags.contains(&"not") {
        o.push(format!("  not: \"{}\" is not so", c.text));
    }
    if c.tags.contains(&"want") {
        o.push(format!("  want: \"{}\" is a wish, not yet", c.text));
    }
    if c.tags.contains(&"may") {
        o.push(format!("  may: \"{}\" maybe. keep both ways", c.text));
    }
    if let Some(i) = &c.cond {
        o.push(format!("  if: \"{}\" then \"{}\" (one way, not yet true)", i, c.text));
    }
    if let Some(b) = &c.because {
        o.push(format!("  because: \"{}\" is why \"{}\"", b, c.text));
    }
    o
}

const FEELING: [&str; 5] = ["happy", "bad", "good", "love", "sad"];

/// One line can hold many sentences. Read them one by one.
fn split_sentences(text: &str) -> Vec<String> {
    let mut v = vec![];
    let mut cur = String::new();
    let cs: Vec<char> = text.chars().collect();
    for (i, c) in cs.iter().enumerate() {
        cur.push(*c);
        if matches!(c, '.' | '!' | '?') && cs.get(i + 1).map_or(true, |n| n.is_whitespace()) {
            v.push(cur.trim().to_string());
            cur.clear();
        }
    }
    if !cur.trim().is_empty() {
        v.push(cur.trim().to_string());
    }
    v
}

const STOP: [&str; 20] = ["that", "which", "who", "where", "and", "but", "because", "if", "when", "so", "we", "i",
    "you", "it", "the", "with", "in", "on", "at", "to"];
const PREPS: [&str; 9] = ["of", "for", "in", "with", "by", "on", "at", "to", "from"];

fn meaning_of(phrase: &str) -> String {
    let mut o: Vec<&str> = vec![];
    for w in phrase.split_whitespace() {
        if STOP.contains(&w) {
            break;
        }
        o.push(w);
    }
    while o.last().map_or(false, |w| PREPS.contains(w)) {
        o.pop();
    }
    o.join(" ")
}

fn kind_of(meaning: &str) -> String {
    meaning.split_whitespace().take_while(|w| !PREPS.contains(w)).collect::<Vec<_>>().join(" ")
}

fn head(meaning: &str) -> String {
    meaning.split_whitespace().take_while(|w| !PREPS.contains(w)).last().map(String::from).unwrap_or(meaning.to_string())
}

fn words_end_with(meaning: &str, tail: &str) -> bool {
    let (m, t): (Vec<&str>, Vec<&str>) = (meaning.split_whitespace().collect(), tail.split_whitespace().collect());
    t.len() <= m.len() && m[m.len() - t.len()..] == t[..]
}

fn said_kind(k: &str) -> String {
    match k.strip_prefix("not ") {
        Some(r) => format!("not a {r}"),
        None => format!("a {k}"),
    }
}

impl Foliage {
    fn link(&mut self, words: &[String]) {
        let mut ws: Vec<String> = words.to_vec();
        ws.sort();
        ws.dedup();
        for i in 0..ws.len() {
            for j in i + 1..ws.len() {
                let k = format!("{}|{}", ws[i], ws[j]);
                match self.links.iter_mut().find(|l| l.0 == k) {
                    Some(l) => l.1 = (((l.1 + 0.3).min(1.0)) * 1000.0).round() / 1000.0,
                    None => self.links.push((k, 0.3)),
                }
            }
        }
    }

    /// rains/rained/raining are rain.
    fn stem(&self, word: &str) -> String {
        if let Some((_, v)) = IRREGULAR.iter().find(|(k, _)| *k == word) {
            return v.to_string();
        }
        let mut c: Vec<String> = vec![];
        let n = word.len();
        if word.ends_with("ies") && n > 4 {
            c.push(format!("{}y", &word[..n - 3]));
        }
        if word.ends_with("es") {
            c.push(word[..n - 2].into());
        }
        if word.ends_with('s') && !word.ends_with("ss") {
            c.push(word[..n - 1].into());
        }
        if word.ends_with("ed") {
            c.push(word[..n - 2].into());
            c.push(word[..n - 1].into());
            if n >= 3 { c.push(word[..n - 3].into()); }
        }
        if word.ends_with("ing") {
            c.push(word[..n - 3].into());
            c.push(format!("{}e", &word[..n - 3]));
            if n >= 4 { c.push(word[..n - 4].into()); }
        }
        for x in c {
            if self.tb.basic.contains(&x) || self.dictionary.contains_key(&x) || self.things.contains(&x) {
                return x;
            }
        }
        word.to_string()
    }

    /// See a word in a line. Unknown words go to the margin.
    fn bump(&mut self, word: &str, amount: f64) {
        if let Some(e) = self.dictionary.get_mut(word) {
            e.keep = ((e.keep + amount).min(1.0) * 1000.0).round() / 1000.0;
        } else if self.margin.iter().any(|m| m.0 == word) {
            let k = self.margin_keep.entry(word.to_string()).or_insert(0.0);
            *k = ((*k + amount).min(1.0) * 1000.0).round() / 1000.0;
        }
    }

    fn pace(days: f64, keep: f64) -> f64 {
        0.7f64.powf(days * (1.0 - 0.8 * keep))
    }

    fn see(&mut self, word: &str) -> bool {
        self.seen_today.insert(word.to_string());
        self.come_near(word);
        if self.dictionary.get(word).map_or(false, |e| e.weight >= 0.3) {
            let e = self.dictionary.get_mut(word).unwrap();
            e.weight = (e.weight + 0.1).min(1.0);
            self.bump(word, 0.1);
            return true;
        }
        match self.margin.iter_mut().find(|m| m.0 == word) {
            Some(m) => m.1 += 1,
            None => self.margin.push((word.to_string(), 1)),
        }
        *self.margin_lines.entry(word.to_string()).or_insert(0) += 1;
        let w = self.margin_weight.entry(word.to_string()).or_insert(0.0);
        *w = (*w + 0.5).min(1.0);
        self.bump(word, 0.1);
        false
    }

    fn note_order(&mut self, w: &str) {
        if !self.dictionary.contains_key(w) {
            self.dict_order.retain(|x| x != w);
            self.dict_order.push(w.to_string());
        }
    }

    fn sleep_words(&mut self) -> (Vec<String>, Vec<String>) {
        let mut faded = vec![];
        let mut slipped = vec![];
        let mut words: Vec<String> = self.dict_order.iter().filter(|w| self.dictionary.contains_key(*w)).cloned().collect();
        for k in self.dictionary.keys() {
            if !words.contains(k) {
                words.push(k.clone());
            }
        }
        for w in words {
            if self.seen_today.contains(&w) {
                continue;
            }
            let e = self.dictionary.get_mut(&w).unwrap();
            let was = e.weight;
            e.weight = (((was as f64) * Self::pace(1.0, e.keep) * 1000.0).round() / 1000.0) as f32;
            let kp = e.keep;
            if was >= 0.3 && e.weight < 0.3 {
                faded.push(w.clone());
            }
            self.drift_far(&w, Self::pace(1.0, kp));
        }
        let ms: Vec<(String, u32)> = self.margin.clone();
        for (w, n) in ms {
            if self.seen_today.contains(&w) || n >= 3 {
                continue;
            }
            let keep = self.margin_keep.get(&w).copied().unwrap_or(0.0);
            let wt = self.margin_weight.get(&w).copied().unwrap_or(1.0) * Self::pace(1.0, keep);
            if wt < 0.1 {
                self.margin.retain(|m| m.0 != w);
                self.margin_lines.remove(&w);
                self.margin_weight.remove(&w);
                self.margin_keep.remove(&w);
                self.place.remove(&w);
                slipped.push(w);
            } else {
                self.drift_far(&w, Self::pace(1.0, keep));
                self.margin_weight.insert(w, (wt * 1000.0).round() / 1000.0);
            }
        }
        let ws: Vec<String> = self.place.keys().cloned().collect();
        for w in ws {
            if !self.seen_today.contains(&w) && !self.dictionary.contains_key(&w) && !self.margin.iter().any(|m| m.0 == w)
                && w.chars().next().map_or(false, |c| c.is_lowercase()) {
                self.drift_far(&w, Self::pace(1.0, 0.0));
            }
        }
        self.seen_today.clear();
        (faded, slipped)
    }

    fn settle(&mut self, word: &str, answer: &str, text: &str, out: &mut Vec<String>) {
        let idx = self.mismatch.iter().position(|p| p.word == word).unwrap();
        let pend = self.mismatch.remove(idx);
        let was: Vec<String> = pend.cands.iter().filter(|c| c.as_str() != answer).map(|c| {
            if c.starts_with("not ") { said_kind(c) } else { said_kind(c)[2..].to_string() }
        }).collect();
        self.scene.push(text.to_string());
        if !self.scene_words.contains(&word.to_string()) {
            self.scene_words.push(word.to_string());
        }
        if let Some(meaning) = answer.strip_prefix("not ") {
            let den = self.denied.entry(word.to_string()).or_default();
            if !den.contains(&meaning.to_string()) {
                den.push(meaning.to_string());
            }
            if self.dictionary.remove(word).is_some() {
                if !self.margin.iter().any(|m| m.0 == word) {
                    self.margin.push((word.to_string(), 3));
                } else {
                    self.margin.iter_mut().find(|m| m.0 == word).unwrap().1 = self.margin.iter().find(|m| m.0 == word).unwrap().1.max(3);
                }
                out.push(format!("  settled {word} is not a {meaning}. I do not know what it is now."));
            } else {
                out.push(format!("  settled {word} is not a {meaning}"));
            }
            return;
        }
        let n = 0;
        let _ = n;
        let keep = self.margin_keep.remove(word).unwrap_or(0.0).max(self.dictionary.get(word).map_or(0.0, |e| e.keep));
        self.seen_today.insert(word.to_string());
        self.margin_weight.remove(word);
        self.note_order(word);
        self.dictionary.insert(word.to_string(), Entry { keep, meaning: answer.to_string(), weight: 1.0, source: text.to_string(), was: was.clone() });
        self.seen_today.insert(word.to_string());
        self.come_near_f(word, 0.5, 0.4);
        self.margin.retain(|m| m.0 != word);
        self.link(&[word.to_string(), head(answer)]);
        let label = if was.iter().any(|w| w.starts_with("not ")) { "before" } else { "not" };
        out.push(format!("  settled {word} {answer} ({label}: {})", was.join(", ")));
    }

    fn open_mismatch(&mut self, word: &str, base: &[String], new: &str, out: &mut Vec<String>) {
        if !self.mismatch.iter().any(|p| p.word == word) {
            self.mismatch.push(Pending { word: word.into(), cands: vec![], asked: false });
        }
        let p = self.mismatch.iter_mut().find(|p| p.word == word).unwrap();
        for c in base.iter().cloned().chain(std::iter::once(new.to_string())) {
            if !p.cands.contains(&c) {
                p.cands.push(c);
            }
        }
        p.asked = false;
        let mut shown = p.cands.clone();
        shown.sort_by_key(|c| c.starts_with("not "));
        out.push(format!("  wait. {word} is {}?", shown.iter().map(|c| said_kind(c)).collect::<Vec<_>>().join(" or ")));
    }

    /// "Shogi is a game." -> learn; another meaning -> keep both and ask.
    fn learn_branch(&mut self, sent: &str, out: &mut Vec<String>) -> bool {
        let nre = Regex::new(r"^([A-Z][a-z]+) is not an? ([a-z]+(?: [a-z]+)*)").unwrap();
        if let Some(m) = nre.captures(sent) {
            let word = m[1].to_lowercase();
            if !self.tb.basic.contains(&word) {
                let meaning = meaning_of(&m[2]);
                let pend = self.mismatch.iter().find(|p| p.word == word).map(|p| (p.asked, p.cands.clone()));
                let notm = format!("not {meaning}");
                if let Some((asked, cands)) = &pend {
                    if *asked && cands.contains(&notm) {
                        self.settle(&word, &notm, sent, out);
                    } else {
                        self.open_mismatch(&word, &[], &notm, out);
                    }
                    return true;
                }
                let old = self.dictionary.get(&word).map(|e| e.meaning.clone());
                if let Some(om) = old {
                    if words_end_with(&om, &meaning) {
                        self.open_mismatch(&word, &[om], &notm, out);
                    } else {
                        let den = self.denied.entry(word.clone()).or_default();
                        if !den.contains(&meaning) {
                            den.push(meaning.clone());
                        }
                        out.push(format!("  not so: {word} is not a {meaning}"));
                    }
                    return true;
                }
                let den = self.denied.entry(word.clone()).or_default();
                if !den.contains(&meaning) {
                    den.push(meaning.clone());
                }
                out.push(format!("  not so: {word} is not a {meaning}"));
                return false; // then it is read as a normal sentence
            }
        }
        let re = Regex::new(r"^([A-Z][a-z]+) is an? ([a-z]+(?: [a-z]+)*)").unwrap();
        let Some(m) = re.captures(sent) else { return false };
        let word = m[1].to_lowercase();
        if self.tb.basic.contains(&word) {
            return false;
        }
        let meaning = meaning_of(&m[2]);
        if let Some(pend) = self.mismatch.iter().find(|p| p.word == word) {
            if pend.asked && pend.cands.contains(&meaning) {
                self.settle(&word, &meaning, sent, out);
                return true;
            }
            self.open_mismatch(&word, &[], &meaning, out);
            return true;
        }
        if !self.dictionary.contains_key(&word) {
            let clash = self.denied.get(&word).and_then(|d| d.iter().find(|x| words_end_with(&meaning, x)).cloned());
            if let Some(c) = clash {
                self.open_mismatch(&word, &[format!("not {c}")], &meaning, out);
                return true;
            }
        }
        let mut note = String::new();
        if let Some(old) = self.dictionary.get(&word) {
            if old.meaning != meaning {
                let om = old.meaning.clone();
                if words_end_with(&kind_of(&om), &kind_of(&meaning)) {
                    out.push(format!("  I know it: {word} is a {om}"));
                    self.dictionary.get_mut(&word).unwrap().weight = 1.0;
                    self.seen_today.insert(word.clone());
                    return true;
                }
                if !words_end_with(&kind_of(&meaning), &kind_of(&om)) {
                    self.open_mismatch(&word, &[om], &meaning, out);
                    return true;
                }
                note = format!(", more exact than: {om}");
            }
        }
        let keep = self.margin_keep.remove(&word).unwrap_or(0.0).max(self.dictionary.get(&word).map_or(0.0, |e| e.keep));
        self.seen_today.insert(word.clone());
        self.margin_weight.remove(&word);
        self.note_order(&word);
        self.dictionary.insert(word.clone(), Entry { keep, meaning: meaning.clone(), weight: 1.0, source: sent.to_string(), was: vec![] });
        self.seen_today.insert(word.clone());
        self.come_near_f(&word, 0.5, 0.4);
        let n_old = self.margin_lines.remove(&word).unwrap_or(0);
        self.margin.retain(|m| m.0 != word);
        self.scene.push(sent.to_string());
        if !self.scene_words.contains(&word) {
            self.scene_words.push(word.clone());
        }
        self.link(&[word.clone(), head(&meaning)]);
        out.push(format!("  learn {word} {meaning} (I can read {n_old} old lines now{note})"));
        true
    }

    fn load_kinds() -> Vec<(String, Vec<String>)> {
        let mut v = vec![];
        for l in std::fs::read_to_string("../lang/places.txt").unwrap_or_default().lines() {
            let l = l.split('#').next().unwrap_or("").trim();
            if let Some((k, r)) = l.split_once(':') {
                v.push((k.trim().to_string(), r.split_whitespace().map(String::from).collect()));
            }
        }
        v
    }

    /// A kitchen and a table: probably a house. Not decided, only weighed.
    fn guess_place(&mut self, text: &str) {
        let words: BTreeSet<String> = words_of(&text.to_lowercase()).iter().map(|w| self.stem(w)).collect();
        if self.frame_kind.is_some() {
            return;
        }
        for (kind, items) in self.kinds.clone() {
            if self.frame_asked.contains(&kind) {
                continue;
            }
            let n = items.iter().filter(|i| words.contains(*i)).count();
            if n > 0 {
                match self.frame_guess.iter_mut().find(|g| g.0 == kind) {
                    Some(g) => g.1 = (((g.1 + 0.3 * n as f32).min(1.0)) * 1000.0).round() / 1000.0,
                    None => self.frame_guess.push((kind, ((0.3 * n as f32).min(1.0) * 1000.0).round() / 1000.0)),
                }
            }
        }
    }

    fn unplaced(&self) -> Vec<String> {
        let mut out: Vec<String> = vec![];
        if self.frame_kind.is_none() && !self.frame_guess.iter().any(|g| g.1 >= 0.6) {
            return out;
        }
        let told: BTreeSet<&String> = self.relations.iter().map(|r| &r[0]).collect();
        for r in &self.relations {
            let y = &r[2];
            if y != "Folly" && y.chars().next().map_or(false, |c| c.is_lowercase()) && !told.contains(y)
                && !out.contains(y) && !self.where_asked.contains(y) && self.things.contains(y) {
                out.push(y.clone());
            }
        }
        out
    }

    fn value_of(&self, v: &str) -> Option<String> {
        self.tb.props.iter().find(|(_, vs)| vs.iter().any(|x| x == v)).map(|(k, _)| k.clone())
    }

    fn adj_re(&self) -> String {
        let mut vs: Vec<String> = self.tb.props.iter().flat_map(|(_, v)| v.iter().cloned()).collect();
        vs.sort_by_key(|v| std::cmp::Reverse(v.len()));
        vs.join("|")
    }

    /// [thing, kind, value, not] from "The cup is red." and "the big red cup".
    fn props_in(&self, text: &str) -> Vec<(String, String, String, bool)> {
        let adj = self.adj_re();
        let low = text.to_lowercase();
        let low = Regex::new(r"\b([a-z]+) (?:in|at|on|near|by|under) (?:the |a |an )?[a-z]+ (is|are) ").unwrap().replace_all(&low, "$1 $2 ").into_owned();
        let mut out = vec![];
        let ok = |x: &str, me: &Foliage| !me.not_thing.contains(x) && me.value_of(x).is_none() && x != "it";
        for c in Regex::new(&format!(r"(?:the |a |an |my |your )?([a-z]+) (?:is|are) (not )?({adj})\b")).unwrap().captures_iter(&low) {
            let (x, v) = (c[1].to_string(), c[3].to_string());
            if ok(&x, self) && !self.tb.basic.is_empty() && !self.tb.section("things").is_empty() {
                out.push((self.stem(&x), self.value_of(&v).unwrap(), v, c.get(2).is_some()));
            }
        }
        for c in Regex::new(&format!(r"(?:the |a |an |my |your )?([a-z]+) (?:is|are) (?:{adj})((?: or (?:{adj}))+)\b")).unwrap().captures_iter(&low) {
            let x = c[1].to_string();
            if ok(&x, self) {
                for v in Regex::new(&format!(r"or ({adj})")).unwrap().captures_iter(&c[2]) {
                    out.push((self.stem(&x), self.value_of(&v[1]).unwrap(), v[1].to_string(), false));
                }
            }
        }
        for c in Regex::new(&format!(r"(?:the|a|an|my|your) ((?:(?:{adj}) )+)([a-z]+)")).unwrap().captures_iter(&low) {
            let x = c[2].to_string();
            if self.not_thing.contains(&x) || self.value_of(&x).is_some() {
                continue;
            }
            for v in c[1].split_whitespace() {
                out.push((self.stem(&x), self.value_of(v).unwrap(), v.to_string(), false));
            }
        }
        out
    }

    fn prop_slot(&mut self, x: &str, kind: &str) -> Option<&mut PropD> {
        self.props.iter_mut().find(|p| p.0 == x).and_then(|p| p.1.iter_mut().find(|k| k.0 == kind)).map(|k| &mut k.1)
    }

    fn set_prop(&mut self, x: &str, kind: &str, v: &str, neg: bool, out: &mut Vec<String>) {
        if !self.props.iter().any(|p| p.0 == x) {
            self.props.push((x.to_string(), vec![]));
        }
        let exists = self.prop_slot(x, kind).is_some();
        if neg {
            out.push(format!("  not so: the {x} is not {v}"));
            if let Some(d) = self.prop_slot(x, kind) {
                if d.cands.contains(&v.to_string()) {
                    d.cands.retain(|c| c != v);
                    d.value = if d.cands.len() == 1 { Some(d.cands[0].clone()) } else { None };
                    d.asked = false;
                    if d.cands.is_empty() {
                        let pi = self.props.iter().position(|p| p.0 == x).unwrap();
                        self.props[pi].1.retain(|k| k.0 != kind);
                    }
                }
            }
            return;
        }
        if !exists {
            let pi = self.props.iter().position(|p| p.0 == x).unwrap();
            self.props[pi].1.push((kind.to_string(), PropD { value: Some(v.to_string()), cands: vec![v.to_string()], asked: false }));
            out.push(format!("  the {x} is {v}"));
            return;
        }
        let d = self.prop_slot(x, kind).unwrap();
        if d.cands.contains(&v.to_string()) {
            if d.asked && d.cands.len() > 1 {
                d.cands = vec![v.to_string()];
                d.value = Some(v.to_string());
                out.push(format!("  settled the {x} is {v}"));
            }
            d.asked = d.asked && d.cands.len() > 1;
        } else {
            d.cands.push(v.to_string());
            d.value = None;
            d.asked = false;
            out.push(format!("  wait. the {x} is {}?", d.cands.join(" or ")));
        }
    }

    fn ask_prop(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        let t = text.trim();
        let kinds: Vec<String> = self.tb.props.iter().map(|p| p.0.clone()).collect();
        if let Some(c) = Regex::new(&format!(r"^What ({}) is (?:the |a |an |my |your )?([a-z]+)\?$", kinds.join("|"))).unwrap().captures(t) {
            let (kind, x) = (c[1].to_string(), self.stem(&c[2]));
            let mut mine: Vec<String> = self.instances.iter().filter(|i| i.1 == x).map(|i| i.0.clone()).collect();
            if !mine.is_empty() {
                mine.sort();
                let mut got = vec![];
                let mut ks = vec![x.clone()];
                ks.extend(mine);
                for k in ks {
                    let v = self.prop_slot(&k, &kind).and_then(|d| d.value.clone()).unwrap_or("not known".into());
                    got.push(format!("the {} is {v}", if k != x { k.clone() } else { format!("first {x}") }));
                }
                out.push(format!("  which {x}? {}", got.join("; ")));
                return true;
            }
            match self.prop_slot(&x, &kind).map(|d| (d.value.clone(), d.cands.clone())) {
                Some((Some(v), _)) => out.push(format!("  {x} is {v}")),
                Some((None, cs)) => out.push(format!("  I do not know yet: {}", cs.join(" or "))),
                None => out.push(self.vague_answer(&x).unwrap_or(format!("  I do not know the {kind} of the {x}"))),
            }
            return true;
        }
        let adj = self.adj_re();
        if let Some(c) = Regex::new(&format!(r"^Is (?:the |a |an |my |your )?([a-z]+) ({adj})(?: or ({adj}))?\?$")).unwrap().captures(t) {
            let (x, v) = (self.stem(&c[1]), c[2].to_string());
            let kind = self.value_of(&v).unwrap();
            let d = self.prop_slot(&x, &kind);
            if let Some(v2) = c.get(3) {
                if let Some(d) = d {
                    d.asked = true;
                }
                out.push(format!("  ask the {x}: {v} or {}", v2.as_str()));
            } else {
                match d.map(|d| (d.value.clone(), d.cands.clone())) {
                    Some((Some(val), _)) if val == v => out.push(format!("  yes: the {x} is {v}")),
                    Some((Some(val), _)) => out.push(format!("  no: the {x} is {val}")),
                    Some((None, cs)) if cs.contains(&v) => out.push(format!("  maybe: {}", cs.join(" or "))),
                    _ => out.push(format!("  I do not know if the {x} is {v}")),
                }
            }
            return true;
        }
        false
    }

    fn update_focus(&mut self, world: &str) {
        let mut found: Vec<String> = vec![];
        for sent in split_sentences(world) {
            if sent.ends_with('?') {
                continue;
            }
            let mut ents: Vec<String> = self.props_in(&sent).into_iter().map(|p| p.0).collect();
            let rels = self.relations_in(&sent, "");
            ents.extend(rels.iter().map(|r| r[0].clone()));
            ents.extend(rels.iter().filter(|r| r[2] != "Folly" && r[2].chars().next().map_or(false, |c| c.is_lowercase())).map(|r| r[2].clone()));
            ents.extend(self.things_in(&sent).into_iter().filter(|w| !self.persons.contains(w)));
            let mut seen: Vec<String> = vec![];
            for e in ents {
                if e.chars().next().map_or(false, |c| c.is_lowercase()) && !self.not_thing.contains(&e) && !seen.contains(&e) {
                    seen.push(e);
                }
            }
            if !seen.is_empty() {
                found = seen;
            }
        }
        if !found.is_empty() {
            found.truncate(4);
            self.focus = found;
        }
    }

    fn kind_of_verb(v: &str) -> &'static str {
        match v {
            "want" | "wants" => "want",
            "think" | "thinks" | "believe" | "believes" => "think",
            "know" | "knows" => "know",
            _ => "say",
        }
    }

    fn ask_mind(&self, text: &str, out: &mut Vec<String>) -> bool {
        let t = text.trim();
        let who_of = |w: &str| -> String {
            match w { "I" => self.speaker.clone(), "You" => "Folly".into(), "He" | "She" => self.last_person.clone(), x => x.to_string() }
        };
        if let Some(m) = Regex::new(r"^Where does ([A-Z][a-z]+) (?:think|believe) ([A-Z][a-z]+) thinks? (?:the |a |an )?([a-z]+) is\?$").unwrap().captures(t) {
            let (who, of, x) = (m[1].to_string(), m[2].to_string(), self.stem(&m[3]));
            for e in self.nested.iter().filter(|e| e.who == who && e.of == of && e.kind2 == "think" && !e.neg2) {
                for r in self.relations_in(&e.text2, "") {
                    if r[0] == x {
                        out.push(format!("  {who} thinks {of} thinks the {x} is {} {} (their idea of {of}, not mine)", r[1], r[2]));
                        return true;
                    }
                }
            }
            out.push(format!("  I do not know where {who} thinks {of} thinks the {x} is"));
            return true;
        }
        let kind_of = |w: &str| match w { "thinks" | "believes" => "think", "knows" => "know", _ => "want" };
        if let Some(m) = Regex::new(r"^What does ([A-Z][a-z]+) (think|know|believe) ([A-Z][a-z]+) (thinks|knows|wants|believes)\?$").unwrap().captures(t) {
            let (who, of, k2) = (m[1].to_string(), m[3].to_string(), kind_of(&m[4]));
            let got: Vec<String> = self.nested.iter().filter(|e| e.who == who && e.of == of && e.kind2 == k2).map(|e| e.text2.clone()).collect();
            out.push(if got.is_empty() { format!("  I do not know what {who} thinks {of} {}", &m[4]) } else { format!("  {who} thinks {of} {}: {} (their idea of {of})", &m[4], got.join("; ")) });
            return true;
        }
        if let Some(m) = Regex::new(r"^Does ([A-Z][a-z]+) (know|think) what ([A-Z][a-z]+) (wants|thinks|knows)\?$").unwrap().captures(t) {
            let (who, of, k2) = (m[1].to_string(), m[3].to_string(), kind_of(&m[4]));
            let got: Vec<String> = self.nested.iter().filter(|e| e.who == who && e.of == of && e.kind2 == k2).map(|e| e.text2.clone()).collect();
            out.push(if got.is_empty() { format!("  I do not know if {who} {}s. I was not told", &m[2]) } else { format!("  yes: {who} {}s {of} {} {}", &m[2], &m[4], got.join("; ")) });
            return true;
        }
        if let Some(c) = Regex::new(r"^What (?:does|did|do) ([A-Za-z]+) (want|think|know|say)\?$").unwrap().captures(t) {
            let mut who = who_of(&c[1]);
            if who.is_empty() { who = c[1].to_string(); }
            let k = &c[2];
            let got: Vec<String> = self.minds.iter().filter(|m| m.0 == who).flat_map(|m| m.1.iter())
                .filter(|e| e.0 == k && !e.2).map(|e| e.1.clone()).collect();
            let verb = match k { "want" => "wants", "think" => "thinks", "know" => "knows", _ => "said" };
            out.push(if got.is_empty() {
                format!("  I do not know what {who} {}", if k == "say" { "said".to_string() } else { format!("{k}s") })
            } else { format!("  {who} {verb}: {}", got.join("; ")) });
            return true;
        }
        if let Some(c) = Regex::new(r"^Where does ([A-Z][a-z]+) (?:think|believe) (?:the |a |an )?([a-z]+) is\?$").unwrap().captures(t) {
            let (who, x) = (c[1].to_string(), self.stem(&c[2]));
            if let Some(m) = self.minds.iter().find(|m| m.0 == who) {
                for e in &m.1 {
                    if e.0 == "think" && !e.2 {
                        for r in self.relations_in(&e.1, &self.speaker) {
                            if r[0] == x {
                                out.push(format!("  {who} thinks the {x} is {} {} (hers, not mine)", r[1], r[2]));
                                return true;
                            }
                        }
                    }
                }
            }
            out.push(format!("  I do not know where {who} thinks the {x} is"));
            return true;
        }
        if let Some(c) = Regex::new(r"^Does ([A-Z][a-z]+) (know|think|want) (?:that )?(.+)\?$").unwrap().captures(t) {
            let (who, k) = (c[1].to_string(), c[2].to_string());
            let want = self.content(&c[3]);
            if let Some(m) = self.minds.iter().find(|m| m.0 == who) {
                for e in m.1.iter().filter(|e| e.0 == k) {
                    if !want.is_empty() && want.is_subset(&self.content(&e.1)) {
                        out.push(if e.2 { format!("  no: {who} does not {k} {}", e.1) } else { format!("  yes: {who} {k}s {}", e.1) });
                        return true;
                    }
                }
            }
            out.push(format!("  I do not know if {who} {k}s that. I was not told"));
            return true;
        }
        if let Some(c) = Regex::new(r"^Who (wants|thinks|knows) (.+)\?$").unwrap().captures(t) {
            let k = Self::kind_of_verb(&c[1]);
            let want = self.content(&c[2]);
            let mut got: Vec<String> = vec![];
            for (w, es) in &self.minds {
                for e in es {
                    if e.0 == k && !e.2 && want.is_subset(&self.content(&e.1)) && !got.contains(w) {
                        got.push(w.clone());
                    }
                }
            }
            got.sort();
            out.push(if got.is_empty() { "  I do not know who".into() } else { format!("  {}", got.join(", ")) });
            return true;
        }
        false
    }

    fn body() -> Vec<(String, String, String)> {
        let mut v = vec![];
        for l in std::fs::read_to_string("../lang/body.txt").unwrap_or_default().lines() {
            if l.trim().is_empty() || l.starts_with('#') {
                continue;
            }
            let p: Vec<&str> = l.split('|').map(|x| x.trim()).collect();
            if p.len() == 4 {
                v.push((p[0].to_string(), p[2].to_string(), p[3].to_string()));
            }
        }
        v
    }

    fn ask_body(&self, text: &str, out: &mut Vec<String>) -> bool {
        let t = text.trim();
        let body = Self::body();
        let sense = |w: &str| match w { "see" => "eyes", "hear" => "ears", "smell" => "nose", "taste" => "mouth", _ => "skin" };
        if let Some(m) = Regex::new(r"^Do you have (?:a |an |two |your )?([a-z ]+?)\?$").unwrap().captures(t) {
            let w = m[1].trim().to_string();
            let known = body.iter().any(|b| b.0 == w);
            let one = if w.ends_with('s') && !known { w[..w.len() - 1].to_string() } else { w.clone() };
            let hits: Vec<&(String, String, String)> = body.iter().filter(|b| b.0 == w || b.0 == one || b.0.ends_with(&format!(" {one}"))).collect();
            if hits.is_empty() {
                return false;
            }
            let mut line = format!("  Yes: {}", hits.iter().map(|h| format!("my {}", h.0)).collect::<Vec<_>>().join(" and "));
            if hits[0].1 == "none" {
                line += &format!(". It is asleep: no sensor. It would {}", hits[0].2);
            }
            out.push(line);
            return true;
        }
        if let Some(m) = Regex::new(r"^Can you (see|hear|smell|taste|feel|touch)(?: .*)?\?$").unwrap().captures(t) {
            let part = sense(&m[1]);
            let b = body.iter().find(|b| b.0 == part).unwrap();
            out.push(if b.1 != "none" {
                format!("  Yes, in a way: my {part} are the {}. I read, I do not see colour. What I know of colour was told", b.1)
            } else {
                format!("  No. My {part} is asleep: it has no sensor")
            });
            return true;
        }
        if let Some(m) = Regex::new(r"^What do you (see|hear|smell|taste|feel|touch) with\?$").unwrap().captures(t) {
            let part = sense(&m[1]);
            let b = body.iter().find(|b| b.0 == part).unwrap();
            out.push(if b.1 != "none" { format!("  My {part}: the {}", b.1) } else { format!("  My {part}, but it is asleep: no sensor yet") });
            return true;
        }
        if let Some(m) = Regex::new(r"^What do you do with your (hands|feet|head|eyes|mouth|nose|ears|neck|skin)\?$").unwrap().captures(t) {
            let w = m[1].to_string();
            let w1 = if w == "feet" { "foot".to_string() } else if w.ends_with('s') { w[..w.len() - 1].to_string() } else { w.clone() };
            let k = body.iter().find(|b| b.0 == w1 || b.0.ends_with(&format!(" {w1}")) || b.0 == w);
            out.push(format!("  {}", k.map_or("I do not know".to_string(), |b| b.2.clone())));
            return true;
        }
        if Regex::new(r"^Which (?:parts|of your parts) are asleep\?$").unwrap().is_match(t) {
            out.push(format!("  {}", body.iter().filter(|b| b.1 == "none").map(|b| b.0.clone()).collect::<Vec<_>>().join(", ")));
            return true;
        }
        if let Some(m) = Regex::new(r"^What colou?r does (?:the |a )?([a-z]+) look like\?$").unwrap().captures(t) {
            let x = self.stem(&m[1]);
            let v = self.props.iter().find(|p| p.0 == x).and_then(|p| p.1.iter().find(|k| k.0 == "color")).and_then(|k| k.1.value.clone());
            out.push(match v {
                Some(v) => format!("  I did not see the {x}. It was told {v}"),
                None => format!("  I did not see the {x}. I was not told its colour"),
            });
            return true;
        }
        false
    }

    fn ask_where(&self, text: &str, out: &mut Vec<String>) -> bool {
        let t = text.trim();
        if let Some(c) = Regex::new(r"^(Who|What) is (in|on|at|under|by|behind|near|next to) (?:the |a |an )?([A-Za-z]+)\?$").unwrap().captures(t) {
            let (kw, prep, y) = (c[1].to_string(), c[2].to_string(), self.stem(&c[3].to_lowercase()));
            let mut got: Vec<String> = self.relations.iter()
                .filter(|r| r[2] == y && r[1] == prep && (!self.persons.contains(&r[0].to_lowercase())) == (kw == "What"))
                .map(|r| if kw == "Who" { let mut c = r[0].chars(); c.next().unwrap().to_uppercase().collect::<String>() + c.as_str() } else { r[0].clone() })
                .collect();
            got.sort();
            got.dedup();
            out.push(if got.is_empty() { format!("  I do not know {} is {prep} the {y}", kw.to_lowercase()) } else { format!("  {}", got.join(", ")) });
            return true;
        }
        if t == "Where are we?" {
            match &self.here {
                Some(h) => out.push(format!("  in {}", self.up_chain(h).join(", in "))),
                None => out.push("  I do not know where we are".into()),
            }
            return true;
        }
        if let Some(c) = Regex::new(r"^Are we in ([A-Z][a-z]+)\?$").unwrap().captures(t) {
            let n = c[1].to_lowercase();
            match &self.here {
                None => out.push(format!("  I do not know if we are in {n}. I do not know where we are")),
                Some(h) => {
                    let up = self.up_chain(h);
                    if let Some(i) = up.iter().position(|u| *u == n) {
                        out.push(format!("  yes: we are in {}", up[..=i].join(" in ")));
                    } else {
                        out.push(format!("  I do not know if we are in {n}. We are in {h}"));
                    }
                }
            }
            return true;
        }
        if let Some(c) = Regex::new(r"^Where is (?:the |a |an )?([A-Za-z]+)\?$").unwrap().captures(t) {
            let x = self.stem(&c[1].to_lowercase());
            if self.placenames.contains(&x) {
                let up = self.up_chain(&x);
                out.push(if up.len() > 1 { format!("  {}", up.join(" in ")) } else { format!("  I do not know where {x} is") });
                return true;
            }
            let mut got: Vec<String> = self.relations.iter().filter(|r| r[0].to_lowercase() == x).map(|r| format!("{} {} {}{}", r[0], r[1], r[2], self.stale(&format!("rel|{}|{}|{}", r[0], r[1], r[2])))).collect();
            let mut seen = vec![x.clone()];
            let mut frontier: Vec<String> = self.relations.iter().filter(|r| r[0].to_lowercase() == x).map(|r| r[2].clone()).collect();
            while !frontier.is_empty() {
                let b = frontier.remove(0);
                if seen.contains(&b) {
                    continue;
                }
                seen.push(b.clone());
                for r in &self.relations {
                    if r[0] == b {
                        got.push(format!("{} {} {}", r[0], r[1], r[2]));
                        frontier.push(r[2].clone());
                    }
                }
            }
            out.push(if got.is_empty() { format!("  I do not know where the {x} is") } else { format!("  {}", Regex::new(r"\b(in|at|on|to) living\b").unwrap().replace_all(&got.join("; "), "$1 the living room")) });
            return true;
        }
        false
    }

    const STAMINA_COST: f64 = 0.09;
    const QUIET_BELOW: f64 = 0.25;

    fn person_heart(&mut self, name: &str) -> &mut Heart {
        if !self.people_heart.iter().any(|p| p.0 == name) {
            self.people_heart.push((name.to_string(), Heart::default()));
        }
        &mut self.people_heart.iter_mut().find(|p| p.0 == name).unwrap().1
    }

    fn feel_line(&mut self, name: &str, text: &str) {
        let ease = self.person_heart(name).ease;
        self.stamina = (self.stamina - Self::STAMINA_COST * (1.0 - 0.7 * ease)).max(0.0);
        let fun = Regex::new(r"(?i)\b(?:fun|great|nice|love|loved|like|likes|laugh|laughed|happy|good|funny|wonderful)\b").unwrap().is_match(text);
        let drain = Regex::new(r"(?i)\b(?:tired|boring|bad|hate|angry|noisy|loud|awful|terrible)\b").unwrap().is_match(text);
        let mut topics = vec![];
        let low = text.to_lowercase();
        for c in Regex::new(r"\b(?:the|a|an|my) ([a-z]+)").unwrap().captures_iter(&low) {
            let t = self.stem(&c[1]);
            if self.things.contains(&t) {
                topics.push(t);
            }
        }
        if fun {
            self.stamina = (self.stamina + 0.04).min(1.0);
        }
        let h = self.person_heart(name);
        h.ease = (h.ease + 0.04).min(1.0);
        if fun {
            h.liking = ((h.liking + 0.12) * 1000.0).round() / 1000.0;
        }
        if drain {
            h.tired += 1;
        }
        for t in topics {
            if !h.topics.contains(&t) {
                h.topics.push(t);
                let n = h.topics.len();
                if n > 4 {
                    h.topics.drain(..n - 4);
                }
            }
        }
    }

    fn speaking_budget(&self, out: &mut Vec<String>) -> usize {
        if self.stamina < Self::QUIET_BELOW {
            out.push("  (quiet. I am tired, not unhappy with anyone)".into());
            return 0;
        }
        if let Some(who) = self.talkers.last() {
            if let Some((_, h)) = self.people_heart.iter().find(|p| &p.0 == who) {
                if h.tired >= 3 && h.liking < 0.1 * h.tired as f64 && h.ease < 0.6 {
                    out.push(format!("  (quiet with {who} for now)"));
                    return 0;
                }
            }
        }
        1
    }

    fn talk_first(&self, out: &mut Vec<String>) {
        if self.stamina < 0.5 {
            return;
        }
        let mut best: Option<&(String, Heart)> = None;
        for p in &self.people_heart {
            if best.map_or(true, |b| p.1.liking > b.1.liking) {
                best = Some(p);
            }
        }
        if let Some((n, h)) = best {
            if h.liking >= 0.3 && !h.topics.is_empty() {
                out.push(format!("Folly: {n}, tell me more about the {}.", h.topics.last().unwrap()));
            }
        }
    }

    fn how_are_you(&self, out: &mut Vec<String>) {
        let st = self.stamina;
        out.push(if st >= 0.6 { "  I am fine." } else if st >= Self::QUIET_BELOW { "  I am a little tired." } else { "  I am tired. I want to sleep." }.into());
        if let Some(t) = self.clock {
            if self.rh.0 - self.rh.2 <= t && t < self.rh.0 {
                out.push("  I am sleepy. Bedtime is near.".into());
            }
        }
        let mut best: Option<&(String, Heart)> = None;
        for p in &self.people_heart {
            if best.map_or(true, |b| p.1.liking > b.1.liking) {
                best = Some(p);
            }
        }
        if let Some((n, h)) = best {
            if h.liking >= 0.3 && st >= Self::QUIET_BELOW {
                out.push(format!("  I like talking to {n}."));
            }
        }
    }

    fn start_talk(&mut self) {
        self.talk = Some(Talk {
            links: self.links.clone(), here: self.here.clone(), frame_kind: self.frame_kind.clone(),
            causes: self.causes.clone(), minds: self.minds.clone(), last_person: self.last_person.clone(),
            here_asked: self.here_asked.clone(), names: self.names.clone(), placenames: self.placenames.clone(),
            name_seen: self.name_seen.clone(), counts: self.counts.clone(), last_count: self.last_count.clone(),
            focus: self.focus.clone(), props: self.props.clone(), relations: self.relations.clone(),
            persons: self.persons.clone(), wonders: self.wonders.clone(), timeline: self.timeline.clone(),
            before: self.before.clone(), last_event: self.last_event.clone(), scene_words: self.scene_words.clone(),
            scene: self.scene.clone(), scene_feeling: self.scene_feeling.clone(), why_wait: self.why_wait.clone(),
            x_rules: self.rules.clone(),
            x_acts: self.acts.clone(),
            x_told: self.told.clone(),
            x_told_tag: self.told_tag.clone(),
            x_vague: self.vague.clone(),
            x_more: self.more.clone(),
            x_friends: self.friends.clone(),
            x_weather: self.weather.clone(),
            x_temp: self.temp.clone(),
            x_own: self.own.clone(),
            x_poss: self.poss.clone(),
            x_facing_wait: self.facing_wait.clone(),
            x_known: self.known.clone(),
            x_heading: self.heading.clone(),
            x_held_loc: self.held_loc.clone(),
            x_meant: self.meant.clone(),
            x_instances: self.instances.clone(),
            x_ones: self.ones.clone(),
            x_arrows: self.arrows.clone(),
            x_circled: self.circled.clone(),
            x_doubts: self.doubts.clone(),
            x_pending_doubt: self.pending_doubt.clone(),
            x_luna: self.luna.clone(),
            x_luna_life: self.luna_life.clone(),
        });
        self.talk_forgot.clear();
        self.pending_forget = None;
    }

    fn forget_talk(&mut self) {
        let said: Vec<String> = self.scene.clone();
        let words = self.talk_forgot.clone();
        let t = self.talk.clone().unwrap();
        self.links = t.links; self.here = t.here; self.causes = t.causes;
        self.minds = t.minds; self.last_person = t.last_person; self.here_asked = t.here_asked;
        self.names = t.names; self.placenames = t.placenames; self.name_seen = t.name_seen;
        self.counts = t.counts; self.last_count = t.last_count; self.focus = t.focus; self.props = t.props;
        self.relations = t.relations; self.persons = t.persons; self.wonders = t.wonders;
        self.timeline = t.timeline; self.before = t.before; self.last_event = t.last_event;
        self.scene_words = t.scene_words; self.scene = t.scene; self.scene_feeling = t.scene_feeling;
        self.why_wait = t.why_wait;
        self.rules = t.x_rules;
        self.acts = t.x_acts;
        self.told = t.x_told;
        self.told_tag = t.x_told_tag;
        self.vague = t.x_vague;
        self.more = t.x_more;
        self.friends = t.x_friends;
        self.weather = t.x_weather;
        self.temp = t.x_temp;
        self.own = t.x_own;
        self.poss = t.x_poss;
        self.facing_wait = t.x_facing_wait;
        self.known = t.x_known;
        self.heading = t.x_heading;
        self.held_loc = t.x_held_loc;
        self.meant = t.x_meant;
        self.instances = t.x_instances;
        self.ones = t.x_ones;
        self.arrows = t.x_arrows;
        self.circled = t.x_circled;
        self.doubts = t.x_doubts;
        self.pending_doubt = t.x_pending_doubt;
        self.luna = t.x_luna;
        self.luna_life = t.x_luna_life;
        let _ = said;
        for w in words {
            self.forget(&w);
        }
        self.start_talk();
    }

    fn forget(&mut self, word: &str) -> bool {
        if self.talk.is_some() && !self.talk_forgot.iter().any(|w| w == word) {
            self.talk_forgot.push(word.to_string());
        }
        let mut known = self.dictionary.remove(word).is_some();
        if !self.is_luna {
            let mut l = self.luna_mut();
            l.forget(word);
            self.luna = Some(l);
            self.luna_life.heard.retain(|w| w != word);
            self.luna_life.seen.retain(|w| w != word);
        }
        if let Some(p) = self.compounds.iter().position(|c| c.0 == word) {
            self.compounds.remove(p);
            self.pairs.remove(word);
            known |= self.forget(&word.replace(' ', ""));
        }
        self.links.retain(|l| !l.0.split('|').any(|w| w == word));
        if word.contains(' ') {
            let mut own: Vec<String> = word.split(' ').map(String::from).collect();
            own.push(format!("tag{}", word.split(' ').next().unwrap()));
            self.links.retain(|l| !l.0.split('|').all(|w| own.iter().any(|o| o == w)));
        }
        self.props.retain(|p| p.0 != word);
        self.counts.retain(|c| c.0 != word);
        for c in self.counts.iter_mut() {
            c.1.retain(|k| k.0 != word);
        }
        self.things.remove(word);
        self.mismatch.retain(|p| p.word != word);
        self.denied.remove(word);
        if self.margin.iter().any(|m| m.0 == word) {
            known = true;
            self.margin.retain(|m| m.0 != word);
            self.margin_lines.remove(word);
        }
        let n = self.relations.len();
        self.relations.retain(|r| r[0].to_lowercase() != word && r[2].to_lowercase() != word);
        known |= n != self.relations.len();
        let fn0 = self.focus.len() + self.where_asked.len() + self.here_asked.len();
        self.focus.retain(|f| f != word);
        self.here_asked.retain(|f| f != word);
        known |= fn0 != self.focus.len() + self.where_asked.len() + self.here_asked.len();
        self.arrows.retain(|r| r.0 != word && r.1 != word);
        self.circled.retain(|f| f != word);
        self.scene_words.retain(|w| w != word);
        let wn = self.wonders.len();
        self.wonders.retain(|w| w.0 != word);
        known |= wn != self.wonders.len();
        let wa = self.where_asked.len();
        self.where_asked.retain(|w| w != word);
        known |= wa != self.where_asked.len();
        let re = Regex::new(&format!(r"(?:^|[^a-z]){}(?:[^a-z]|$)", regex::escape(word))).unwrap();
        let sn = self.scene.len();
        self.scene.retain(|l| !re.is_match(&l.to_lowercase()));
        known |= sn != self.scene.len();
        let said = |t: &str| re.is_match(&t.to_lowercase());
        let n0 = self.more.len() + self.friends.len() + self.persons.len() + self.names.len() + self.placenames.len() + self.talkers.len() + self.known.len() + self.minds.len() + self.rules.len() + self.timeline.len() + self.causes.len() + self.instances.len() + self.told_tag.len() + self.own.len() + self.poss.len() + self.facing_wait.len();
        self.more.retain(|r| !r.iter().any(|x| said(x)));
        self.friends.retain(|r| !r.iter().any(|x| said(x)));
        self.persons.retain(|x| !said(x));
        self.names.retain(|x| !said(x));
        self.placenames.retain(|x| !said(x));
        self.talkers.retain(|x| !said(x));
        self.known.retain(|x| !said(x));
        self.own.retain(|r| !r.iter().any(|x| said(x)));
        self.poss.retain(|r| !r.iter().any(|x| said(x)));
        self.facing_wait.retain(|r| !r.iter().any(|x| said(x)));
        self.told_tag.retain(|t| !(said(&t.0) || said(&t.1)));
        self.rules.retain(|r| !said(&r.when) && !said(&r.arg));
        self.acts.retain(|a| !said(&a.0) && !said(&a.1));
        self.timeline.retain(|e| !said(&e.0));
        self.causes.retain(|c| !said(&c.0) && !said(&c.1));
        self.instances.retain(|i| !said(&i.0));
        for m in self.minds.iter_mut() {
            m.1.retain(|e| !said(&e.1));
        }
        self.minds.retain(|m| !m.1.is_empty());
        let m0 = self.last_named.len() + self.usual.len() + self.vague.len() + self.doubts.len() + self.held_loc.len() + self.meant.len() + self.src.len() + self.arrows.len() + self.circled.len();
        self.last_named.retain(|x| !said(x));
        self.usual.retain(|r| !r.iter().any(|x| said(x)));
        self.vague.retain(|v| !said(&v.0) && !said(&v.1) && !v.2.as_ref().map_or(false, |p| said(p)));
        self.doubts.retain(|d| !(said(&d.kind) || d.value.iter().any(|x| said(x)) || said(&d.yes) || said(&d.not_) || d.about.iter().any(|x| said(x)) || said(&d.ask)));
        if self.pending_doubt.as_ref().map_or(false, |d| said(&d.yes) || said(&d.not_) || d.value.iter().any(|x| said(x))) {
            self.pending_doubt = None;
        }
        self.held_loc.retain(|h| !said(&h.0.replace('|', " ")));
        self.meant.retain(|m| !said(&m.0.replace('|', " ")));
        self.src.retain(|k, _| !said(&k.replace('|', " ")));
        self.arrows.retain(|r| !said(&r.0) && !said(&r.1));
        self.circled.retain(|x| !said(x));
        let m1 = self.last_named.len() + self.usual.len() + self.vague.len() + self.doubts.len() + self.held_loc.len() + self.meant.len() + self.src.len() + self.arrows.len() + self.circled.len();
        known |= m0 != m1;
        known |= self.place.remove(word).is_some();
        known |= self.heading.remove(word).is_some();
        known |= self.ones.remove(word).is_some();
        self.seen_today.remove(word);
        for sc in self.scenes.iter_mut() {
            sc.words.retain(|w| w != word);
            sc.lines.retain(|l| !said(l));
        }
        let n1 = self.more.len() + self.friends.len() + self.persons.len() + self.names.len() + self.placenames.len() + self.talkers.len() + self.known.len() + self.minds.len() + self.rules.len() + self.timeline.len() + self.causes.len() + self.instances.len() + self.told_tag.len() + self.own.len() + self.poss.len() + self.facing_wait.len();
        known |= n0 != n1;
        known
    }

    fn force_forget(&mut self, inside: &str, out: &mut Vec<String>) {
        self.pending_forget = None;
        let words: Vec<String> = inside.split(',').map(|w| w.trim().to_lowercase()).collect();
        let ok = Regex::new(r"^[a-z]+(?: [a-z]+)*$").unwrap();
        if !words.iter().all(|w| ok.is_match(w)) || words.iter().any(|w| ["it", "this", "them"].contains(&w.as_str())) {
            out.push("  [forget: ...] needs words, like [forget: shogi]".into());
            return;
        }
        for w in words {
            if w != "that" {
                out.push(format!("[forget: {w}]"));
                let gone = self.forget(&w);
                out.push(if gone { "  gone".into() } else { "  I do not know it".into() });
            } else if self.talk.is_none() || self.scene.is_empty() {
                out.push("[forget: that]".into());
                out.push("  I cannot tell which talk that is".into());
            } else {
                self.forget_talk();
                out.push("[forget: that]".into());
                out.push("  that talk is gone (words stay)".into());
            }
        }
    }

    fn forget_line(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        let t = text.trim();
        if self.ask_rules(t, out) {
            return true;
        }
        if let Some(c) = Regex::new(r"(?i)^(?:do not|don't) forget (?:about )?(?:(?:the|a|an|my) )?([a-z]+)\.?$|^please (?:do not|don't) forget (?:about )?(?:(?:the|a|an|my) )?([a-z]+)\.?$").unwrap().captures(t) {
            let w = self.stem(&c.get(1).or(c.get(2)).unwrap().as_str().to_lowercase());
            self.seen_today.insert(w.clone());
            self.bump(&w, 0.5);
            out.push(format!("  I keep {w} in mind"));
            return true;
        }
        let Some(c) = Regex::new(r"(?i)^(?:Please )?forget (?:about )?(?:(?:the|a|an|my) )?([a-z]+)").unwrap().captures(t) else { return false };
        let w = c[1].to_lowercase();
        if ["it", "that", "this", "them"].contains(&w.as_str()) {
            if w == "that" {
                if self.talk.is_none() || self.scene.is_empty() {
                    out.push("  I cannot tell which talk that is".into());
                    return true;
                }
                self.pending_forget = Some((self.speaker.clone(), vec!["\u{1}talk".into()]));
                out.push("Folly: Forget what we just talked about?".into());
                return true;
            }
            let places: BTreeSet<String> = self.relations.iter().filter(|r| self.focus.contains(&r[0])).map(|r| r[2].clone()).collect();
            let mut cands: Vec<String> = self.focus.iter().filter(|f| !places.contains(*f)).cloned().collect();
            if cands.is_empty() {
                cands = self.focus.clone();
            }
            if cands.is_empty() {
                out.push("  which word should I forget?".into());
                return true;
            }
            self.pending_forget = Some((self.speaker.clone(), cands.clone()));
            if cands.len() == 1 {
                out.push(format!("Folly: Forget the {}?", cands[0]));
            } else {
                out.push(format!("Folly: The {}?", cands.join(" or the ")));
            }
            return true;
        }
        self.update_focus(text);
        let ok = self.forget(&w);
        out.push(format!("  forget {w}: {}", if ok { "gone" } else { "I do not know it" }));
        true
    }

    fn answer_forget(&mut self, name: &str, text: &str, out: &mut Vec<String>) -> bool {
        let (by, cands) = self.pending_forget.take().unwrap();
        let t = text.trim().trim_end_matches(|c| c == '.' || c == '!').to_lowercase();
        if name != by && (t == "yes" || t == "no") {
            out.push(format!("  I asked {by}. Nothing is forgotten"));
            return true;
        }
        if name != by {
            return false;
        }
        if t == "no" {
            out.push("  I keep it".into());
            return true;
        }
        if cands.len() == 1 && cands[0] == "\u{1}talk" {
            if t == "yes" {
                self.forget_talk();
                out.push("  forget that talk: gone (words stay)".into());
                return true;
            }
            return false;
        }
        let word = if t == "yes" && cands.len() == 1 {
            Some(cands[0].clone())
        } else {
            let picked = Regex::new(r"^(?:yes, )?(?:the )?").unwrap().replace(&t, "").into_owned();
            if cands.contains(&picked) { Some(picked) } else { None }
        };
        let Some(w) = word else { return false };
        self.forget(&w);
        out.push(format!("  forget {w}: gone"));
        true
    }

    fn num_of(w: &str) -> i64 {
        const N: [&str; 11] = ["zero","one","two","three","four","five","six","seven","eight","nine","ten"];
        let w = w.to_lowercase();
        if w == "a" || w == "an" {
            return 1;
        }
        N.iter().position(|x| *x == w).map(|i| i as i64).unwrap_or_else(|| w.parse().unwrap_or(0))
    }

    fn num_say(n: i64) -> String {
        const N: [&str; 11] = ["zero","one","two","three","four","five","six","seven","eight","nine","ten"];
        if (0..=10).contains(&n) { N[n as usize].to_string() } else { n.to_string() }
    }

    const NUMW: &'static str = r"(?i:three|seven|eight|zero|four|five|nine|one|two|six|ten|an|a|\d+)";
    const NUMS_ONLY: [&'static str; 13] = ["zero","one","two","three","four","five","six","seven","eight","nine","ten","a","an"];

    fn thing_word(&self, w: &str) -> String {
        let w = w.to_lowercase();
        let st = self.stem(&w);
        if st != w { st } else if w.ends_with('s') && w.len() > 3 { w[..w.len() - 1].to_string() } else { w }
    }

    fn place_word(&self, w: &str) -> String {
        self.pname(&self.stem(&w.to_lowercase()))
    }

    fn count_set(&mut self, thing: &str, where_: &str, n: i64) {
        if !self.counts.iter().any(|c| c.0 == thing) {
            self.counts.push((thing.to_string(), vec![]));
        }
        let d = &mut self.counts.iter_mut().find(|c| c.0 == thing).unwrap().1;
        match d.iter_mut().find(|k| k.0 == where_) {
            Some(k) => k.1 = n,
            None => d.push((where_.to_string(), n)),
        }
        self.last_count = Some((thing.to_string(), where_.to_string()));
    }

    fn count_get(&self, thing: &str, where_: &str) -> Option<i64> {
        self.counts.iter().find(|c| c.0 == thing).and_then(|c| c.1.iter().find(|k| k.0 == where_)).map(|k| k.1)
    }

    fn read_count(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        let n = Self::NUMW;
        let t = text.trim().trim_end_matches('.').to_string();
        if let Some(c) = Regex::new(&format!(r"^(.+?) and ({n}) (?:is|are) (on|in|at|under|by) (.+)$")).unwrap().captures(&t) {
            if Regex::new(&format!(r"(?i)^(?:There (?:is|are) )?({n}) ([a-z]+) (?:is|are) ")).unwrap().is_match(&c[1]) {
                let first = self.read_count(&c[1], out);
                if first {
                    if let Some((thing, _)) = self.last_count.clone() {
                        return self.read_count(&format!("{} {} are {} {}", &c[2], thing, &c[3], &c[4]), out);
                    }
                }
                return first;
            }
        }
        let nums_only = |w: &str| Self::NUMS_ONLY.contains(&w.to_lowercase().as_str());
        if let Some(c) = Regex::new(&format!(r"(?i)^(?:There (?:is|are) )?({n}) ([a-z]+)(?: (?:is|are) (?:here|there))?$")).unwrap().captures(&t) {
            let w2 = c[2].to_lowercase();
            if !nums_only(&w2) && w2 != "here" && w2 != "there" {
                let (num, thing) = (Self::num_of(&c[1]), self.thing_word(&c[2]));
                self.count_set(&thing, "here", num);
                out.push(format!("  count: {thing} = {} (not told where)", Self::num_say(num)));
                return true;
            }
        }
        if let Some(c) = Regex::new(&format!(r"(?i)^(?:There (?:is|are) )?({n}) ([a-z]+) (?:(?:is|are) )?(on|in|at|under|by) (?:the |a |an )?([a-z]+)$")).unwrap().captures(&t) {
            if !nums_only(&c[2]) {
                let (num, thing, wh) = (Self::num_of(&c[1]), self.thing_word(&c[2]), self.place_word(&c[4]));
                self.count_set(&thing, &wh, num);
                out.push(format!("  count: {thing} {} {wh} = {}", &c[3].to_lowercase(), Self::num_say(num)));
                return true;
            }
        }
        if let Some(c) = Regex::new(&format!(r"^(I|[A-Z][a-z]+) (?:have|has) ({n}) ([a-z]+)$")).unwrap().captures(&t) {
            if !nums_only(&c[3]) {
                let owner = if &c[1] == "I" { self.speaker.clone() } else { c[1].to_string() };
                let (num, thing) = (Self::num_of(&c[2]), self.thing_word(&c[3]));
                self.count_set(&thing, &owner, num);
                out.push(format!("  count: {owner} has {} {thing}", Self::num_say(num)));
                return true;
            }
        }
        if let Some(c) = Regex::new(&format!(r"^(I|[A-Z][a-z]+) (?:put|puts|add|adds) ({n}) (?:more )?([a-z]+) (?:on|in|at|under|by) (?:the |a |an )?([a-z]+)$")).unwrap().captures(&t) {
            if !nums_only(&c[3]) {
                let (num, thing, wh) = (Self::num_of(&c[2]), self.thing_word(&c[3]), self.place_word(&c[4]));
                let was = self.count_get(&thing, &wh).unwrap_or(0);
                self.count_set(&thing, &wh, was + num);
                out.push(format!("  put: {thing} on {wh}: {} + {} = {}", Self::num_say(was), Self::num_say(num), Self::num_say(was + num)));
                return true;
            }
        }
        if let Some(c) = Regex::new(r"^(?:I|[A-Z][a-z]+) (?:take|takes|took|remove|removes)(?: (.*))?$").unwrap().captures(&t) {
            if let Some(rest) = c.get(1) {
                let mut rest = rest.as_str().to_string();
                let mut wh: Option<String> = None;
                if let Some(f) = Regex::new(r" ?from (?:the |a |an )?([a-z]+)$").unwrap().captures(&rest.clone()) {
                    wh = Some(self.place_word(&f[1]));
                    rest.truncate(f.get(0).unwrap().start());
                }
                let mut toks: Vec<&str> = rest.split_whitespace().collect();
                let mut num = 1;
                if let Some(f) = toks.first() {
                    if Regex::new(&format!(r"^(?i:{}|the)$", &n[4..n.len() - 1])).unwrap().is_match(f) {
                        num = if f.to_lowercase() == "the" { 1 } else { Self::num_of(f) };
                        toks.remove(0);
                    }
                }
                let mut thing = toks.first().map(|w| self.thing_word(w));
                if (thing.is_none() || wh.is_none()) && self.last_count.is_some() {
                    let lc = self.last_count.clone().unwrap();
                    thing = thing.or(Some(lc.0));
                    wh = wh.or(Some(lc.1));
                }
                let (Some(thing), Some(wh)) = (thing, wh) else {
                    out.push("  I do not know what to take from where".into());
                    return true;
                };
                let was = self.count_get(&thing, &wh).unwrap_or(0);
                if num > was {
                    out.push(format!("  cannot take {}: only {} {} there", Self::num_say(num), Self::num_say(was), if was == 1 { thing.clone() } else { format!("{thing}s") }));
                    return true;
                }
                self.count_set(&thing, &wh, was - num);
                out.push(format!("  take: {thing} on {wh}: {} - {} = {}", Self::num_say(was), Self::num_say(num), Self::num_say(was - num)));
                return true;
            }
        }
        if let Some(c) = Regex::new(&format!(r"(?i)^({n}) (and|plus|minus) ({n}) is ({n})$")).unwrap().captures(&t) {
            let (a, op, b, cc) = (Self::num_of(&c[1]), c[2].to_lowercase(), Self::num_of(&c[3]), Self::num_of(&c[4]));
            let r = if op == "minus" { a - b } else { a + b };
            out.push(if r == cc { format!("  yes: {} {op} {} is {}", Self::num_say(a), Self::num_say(b), Self::num_say(r)) }
                     else { format!("  no: {} {op} {} is {}, not {}", Self::num_say(a), Self::num_say(b), Self::num_say(r), Self::num_say(cc)) });
            return true;
        }
        false
    }

    fn ask_count(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        let n = Self::NUMW;
        let t = text.trim();
        if let Some(c) = Regex::new(&format!(r"(?i)^How many is ({n}) (and|plus|minus) ({n})\?$")).unwrap().captures(t) {
            let (a, op, b) = (Self::num_of(&c[1]), c[2].to_lowercase(), Self::num_of(&c[3]));
            out.push(format!("  {}", Self::num_say(if op == "minus" { a - b } else { a + b })));
            return true;
        }
        if let Some(c) = Regex::new(r"^How many ([a-z]+) are(?: there)?(?: (?:on|in|at|under|by) (?:the |a |an )?([a-z]+))?\?$").unwrap().captures(t) {
            let thing = self.thing_word(&c[1]);
            let wh = c.get(2).map(|m| self.place_word(m.as_str()));
            let d: Vec<(String, i64)> = self.counts.iter().find(|x| x.0 == thing).map(|x| x.1.clone()).unwrap_or_default();
            if let Some(wh) = wh {
                match d.iter().find(|k| k.0 == wh) {
                    Some(k) => out.push(format!("  {}", Self::num_say(k.1))),
                    None => out.push(format!("  I do not know how many {thing} are on the {wh}")),
                }
            } else if !d.is_empty() {
                let mut line = format!("  {}", Self::num_say(d.iter().map(|k| k.1).sum()));
                if d.len() > 1 {
                    let mut ds = d.clone();
                    ds.sort();
                    line += &format!(" ({})", ds.iter().map(|k| format!("{} {}", Self::num_say(k.1), k.0)).collect::<Vec<_>>().join(", "));
                }
                out.push(line);
            } else {
                match self.vague.iter().filter(|v| v.0 == thing && v.2.is_none()).last() {
                    Some(v) => out.push(format!("  {} (I do not know exactly)", v.1)),
                    None => out.push(format!("  I do not know how many {thing}s")),
                }
            }
            return true;
        }
        if let Some(c) = Regex::new(r"^How many ([a-z]+) does ([A-Z][a-z]+|[a-z]+) have\?$").unwrap().captures(t) {
            let thing = self.thing_word(&c[1]);
            let who = match &c[2] { "I" => self.speaker.clone(), "You" => "Folly".to_string(), w => w.to_string() };
            match self.count_get(&thing, &who) {
                Some(v) => out.push(format!("  {}", Self::num_say(v))),
                None => out.push(format!("  I do not know how many {thing} {who} has")),
            }
            return true;
        }
        false
    }

    fn not_name(&self, w: &str) -> bool {
        self.tb.section("not a name").contains(w) || self.tb.section("not a place").contains(w)
    }

    fn register_people(&mut self, text: &str) {
        let re = Regex::new(r"\b([A-Z][a-z]+) (?:said|asked|replied|answered|cried|shouted|whispered|thought|laughed|smiled|nodded|growled|snarled|called)\b").unwrap();
        for c in re.captures_iter(text) {
            let g = c.get(1).unwrap();
            let w = g.as_str().to_lowercase();
            if Regex::new(r"\b(?:the|a|an|The|A|An) $").unwrap().is_match(&text[..g.start()]) {
                continue;
            }
            if self.tb.basic.contains(&w) || self.not_name(&w) || w == "folly" || self.persons.contains(&w) || self.placenames.contains(&w) || w.ends_with('s') {
                continue;
            }
            self.persons.push(w);
        }
    }

    fn register_names(&mut self, text: &str) {
        const AT_PEOPLE: [&str; 62] = ["look","looked","looks","looking","stare","stared","gaze","gazed","glance","glanced","smile","smiled","laugh","laughed","shout","shouted","point","pointed","aim","aimed","wave","waved","bark","barked","snap","snapped","growl","growled","yell","yelled","glare","glared","frown","frowned","grin","grinned","nod","nodded","wink","winked","sprang","spring","leapt","leaped","rushed","dash","hissed","snarled","surprised","angry","annoyed","amazed","astonished","puzzled","set","told","talking","talk","spoke","speak","said","say"];
        const AT_MORE: [&str; 15] = ["says","gave","give","given","handed","hand","sent","send","wrote","write","belonged","belong","belongs","thanks","thanked"];
        const PLACE_TAILS: [&str; 26] = ["city","town","village","station","prefecture","county","province","island","islands","bay","river","lake","mountain","mountains","park","street","road","school","university","airport","castle","state","country","district","ward","beach"];
        let mv = "went|go|goes|going|gone|come|came|comes|coming|walk|walked|walks|run|ran|runs|travel|travelled|traveled|fly|flew|flies|move|moved|moves|return|returned|returns|head|headed|drive|drove|sail|sailed|visit|visited|visits|arrive|arrived|arrives|back";
        let pats = [
            r"\b([A-Z][a-z]+) is (?:in|at|near|inside) ([A-Z][a-z]+)".to_string(),
            r"\b(?:in|at|near|inside) ([A-Z][a-z]+)".to_string(),
            format!(r"\b(?:{mv}) (?:in)?to ([A-Z][a-z]+)"),
            r"\b(?:came|come|comes|moved|returned|flew|travelled|traveled|left) from ([A-Z][a-z]+)".to_string(),
            r"(?:^|[.!?] )(?:This is|We are in|I am in|Here is) ([A-Z][a-z]+)".to_string(),
        ];
        let wre = Regex::new(r"[A-Za-z]+").unwrap();
        for (pi, pat) in pats.iter().enumerate() {
            for c in Regex::new(pat).unwrap().captures_iter(text) {
                let m = c.get(0).unwrap();
                if pi == 4 {
                    let after = &text[m.end()..];
                    if !(after.is_empty() || after.starts_with(' ') || (after.len() >= 1 && ".!?".contains(&after[..1]) && (after.len() == 1 || after[1..].starts_with(' ')))) {
                        continue;
                    }
                }
                let groups: Vec<regex::Match> = c.iter().skip(1).flatten().collect();
                let last = groups.last().unwrap().start();
                for g in &groups {
                    let w = g.as_str().to_lowercase();
                    if self.persons.contains(&w) || self.tb.basic.contains(&w) || w == "folly" || self.not_name(&w) {
                        continue;
                    }
                    let after = &text[m.end()..];
                    if Regex::new(r"^[\u2019']s\b").unwrap().is_match(after) || Regex::new(r"^ (?:and|or) [A-Z][a-z]+[\u2019']s\b").unwrap().is_match(after) {
                        continue;
                    }
                    let before: Vec<String> = wre.find_iter(&text[..last]).map(|x| x.as_str().to_lowercase()).collect();
                    let tail4: Vec<&String> = before.iter().rev().take(4).collect::<Vec<_>>().into_iter().rev().collect();
                    let at_p = |x: &str| AT_PEOPLE.contains(&x) || AT_MORE.contains(&x);
                    let n = tail4.len();
                    if (n >= 3 && tail4[n - 3..n - 1].iter().any(|x| at_p(x))) || (n == 2 && at_p(tail4[0])) || (n >= 1 && at_p(tail4[n - 1])) {
                        continue;
                    }
                    let vb: Vec<String> = wre.find_iter(&text[..last]).map(|x| x.as_str().to_string()).collect();
                    let vb3: Vec<&String> = vb.iter().rev().take(3).collect::<Vec<_>>().into_iter().rev().collect();
                    if Regex::new(r"^(?:came|come|comes|coming) to").unwrap().is_match(&m.as_str().to_lowercase())
                        && vb3.len() > 2 && vb3[..vb3.len() - 2].iter().any(|x| self.air_noun(&x.to_lowercase())) {
                        continue;
                    }
                    let cw: Vec<&str> = wre.find_iter(&text[..last]).map(|x| x.as_str()).collect();
                    if cw.len() > 1 && cw[cw.len() - 2].chars().next().unwrap().is_uppercase() && !self.tb.basic.contains(&cw[cw.len() - 2].to_lowercase()) {
                        continue;
                    }
                    let nxt_c = text[m.end()..].chars().next();
                    if nxt_c.map_or(false, |c| c.is_alphabetic()) || ["formes","idae","inae","aves","ptera","oidea"].iter().any(|e| w.ends_with(e)) {
                        continue;
                    }
                    let nxt = Regex::new(r"^ ([A-Za-z]+)").unwrap().captures(&text[m.end()..]).map(|x| x[1].to_string());
                    if nxt.as_deref() == Some("of") {
                        continue;
                    }
                    if (w.len() > 5 && (w.ends_with("ism") || w.ends_with("ity"))) || nxt.as_ref().map_or(false, |x| {
                        x.chars().next().unwrap().is_uppercase() || (!PLACE_TAILS.contains(&x.to_lowercase().as_str()) && !self.not_thing.contains(x)
                            && !self.not_thing.contains(&self.stem(x)) && !x.ends_with("ed") && !x.ends_with("ly"))
                    }) {
                        continue;
                    }
                    if !self.placenames.contains(&w) {
                        self.placenames.push(w.clone());
                    }
                    match self.name_seen.iter_mut().find(|x| x.0 == w) {
                        Some(x) => x.1 += 1,
                        None => self.name_seen.push((w, 1)),
                    }
                }
            }
        }
    }

    fn mark_names(&mut self, text: &str) {
        let toks: Vec<String> = Regex::new(r"[A-Za-z]+|[.!?]").unwrap().find_iter(text).map(|m| m.as_str().to_string()).collect();
        let mut start = true;
        for (i, t) in toks.iter().enumerate() {
            if ".!?".contains(t.as_str()) {
                start = true;
                continue;
            }
            let low = t.to_lowercase();
            let nxt = toks.get(i + 1).map(|x| x.to_lowercase()).unwrap_or_default();
            if t.chars().next().unwrap().is_uppercase() && !self.tb.basic.contains(&low) && !self.names.contains(&low)
                && !self.persons.contains(&low) && !self.placenames.contains(&low) && low != "folly" && !self.not_name(&low) {
                if !start {
                    self.names.push(low);
                } else if !["is", "are", "was", "were", "", "a", "an"].contains(&nxt.as_str())
                    && (self.tb.basic.contains(&nxt) || self.tb.basic.contains(&self.stem(&nxt))) {
                    self.names.push(low);
                }
            }
            start = false;
        }
    }

    /// (who, not, kind, rest): "John wants to win", "Mary does not know where it is".
    fn is_mind(&self, sentence: &str) -> Option<(String, bool, &'static str, String)> {
        let t = sentence.trim().trim_end_matches(|c| c == '.' || c == '!');
        let c = Regex::new(r"^(I|You|He|She|[A-Z][a-z]+) (do not |does not |did not |don't |doesn't )?(want|wants|think|thinks|believe|believes|know|knows|said|say|says)\b ?(?:that )?(.*)$").unwrap().captures(t)?;
        let subj = c[1].to_string();
        if !["I", "You", "He", "She"].contains(&subj.as_str()) && self.tb.basic.contains(&subj.to_lowercase()) {
            return None;
        }
        let kind = match &c[3] {
            "want" | "wants" => "want",
            "think" | "thinks" | "believe" | "believes" => "think",
            "know" | "knows" => "know",
            _ => "say",
        };
        let rest = c[4].trim().to_string();
        if rest.is_empty() && kind != "say" {
            return None;
        }
        if subj != "I" && subj != "You" && subj.ends_with('s') && ["want", "think", "know", "say"].contains(&kind) {
            return None;
        }
        Some((subj, c.get(2).is_some(), kind, rest))
    }

    fn read_mind(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        let Some((subj, neg, kind, rest)) = self.is_mind(text) else { return false };
        let who = match subj.as_str() {
            "I" => self.speaker.clone(),
            "You" => "Folly".to_string(),
            "He" | "She" => self.last_person.clone(),
            w => w.to_string(),
        };
        if who.is_empty() {
            return false;
        }
        let mine = subj == "I" && kind == "want" && !neg;
        if !["I", "You", "He", "She"].contains(&subj.as_str()) {
            self.last_person = who.clone();
            if !self.persons.contains(&who.to_lowercase()) {
                self.persons.push(who.to_lowercase());
            }
        } else if who != "Folly" && subj == "I" {
            self.last_person = who.clone();
        }
        let raw_rest = rest.clone();
        let rest = Self::clause(&rest);
        let inner = if ["think", "know", "say"].contains(&kind) { self.is_mind(&raw_rest) } else { None };
        if !self.minds.iter().any(|m| m.0 == who) {
            self.minds.push((who.clone(), vec![]));
        }
        let known = &mut self.minds.iter_mut().find(|m| m.0 == who).unwrap().1;
        if known.iter().any(|m| m.0 == kind && m.1 == rest && m.2 == neg) {
            return !mine;
        }
        known.push((kind.to_string(), rest.clone(), neg));
        if let Some((isubj, ineg, ikind, irest)) = inner {
            let iwho = match isubj.as_str() {
                "I" => self.speaker.clone(),
                "You" => "Folly".to_string(),
                "He" | "She" => self.last_person.clone(),
                w => w.to_string(),
            };
            if !iwho.is_empty() && iwho != who {
                let text2 = Self::clause(&irest);
                self.nested.push(NestedE { who: who.clone(), kind: kind.to_string(), text: rest.clone(), of: iwho.clone(), kind2: ikind.to_string(), neg2: ineg, text2: text2.clone() });
                self.last_person = iwho.clone();
                let v2 = format!("{}{}", if ineg { "does not " } else { "" }, ikind);
                out.push(format!("  {who} {}: {iwho} {v2}{} {text2} (their idea of {iwho}, not mine)", if kind == "think" { "thinks".to_string() } else { format!("{kind}s") }, if ineg { "" } else { "s" }));
                let own: Vec<String> = self.minds.iter().filter(|m| m.0 == iwho).flat_map(|m| m.1.iter())
                    .filter(|e| e.0 == ikind && !e.2 && !self.nested.iter().any(|n| n.who == iwho && n.kind == e.0 && n.text == e.1)).map(|e| e.1.clone()).collect();
                if !own.is_empty() {
                    let same = own.iter().any(|t| self.content(t) == self.content(&text2));
                    out.push(format!("    {iwho}'s own: {}{}", own.join("; "), if same { "" } else { " (not the same)" }));
                } else {
                    out.push(format!("    I do not know what {iwho}'s own mind says"));
                }
                return !mine;
            }
        }
        if !mine {
            let v = if kind == "say" {
                (if neg { "did not say" } else { "said" }).to_string()
            } else if neg {
                format!("does not {kind}")
            } else {
                format!("{}s", kind)
            };
            out.push(if who != "Folly" { format!("  {who} {v}: {rest} (hers, not mine)") } else { format!("  {who} {v}: {rest}") });
        }
        !mine
    }

    fn find_event(&self, text: &str) -> Option<usize> {
        let key = Self::clause(text);
        if let Some(i) = self.timeline.iter().position(|e| e.0 == key) {
            return Some(i);
        }
        self.timeline.iter().position(|e| !key.is_empty() && (e.0.contains(&key) || key.contains(&e.0)))
    }

    fn before_chain(&self, a: usize, b: usize) -> bool {
        let (ea, eb) = (&self.timeline[a], &self.timeline[b]);
        if ea.1 != eb.1 {
            return ea.1 < eb.1;
        }
        let mut seen = vec![ea.0.clone()];
        let mut queue = vec![ea.0.clone()];
        while !queue.is_empty() {
            let cur = queue.remove(0);
            for (x, y) in &self.before {
                if *x == cur && !seen.contains(y) {
                    if *y == eb.0 {
                        return true;
                    }
                    seen.push(y.clone());
                    queue.push(y.clone());
                }
            }
        }
        false
    }

    fn ask_time(&self, text: &str, out: &mut Vec<String>) -> bool {
        let t = text.trim();
        if let Some(c) = Regex::new(r"^What happened (yesterday|today|tomorrow)\?$").unwrap().captures(t) {
            let d = self.day as i64 + match &c[1] { "yesterday" => -1, "today" => 0, _ => 1 };
            let got: Vec<&str> = self.timeline.iter().filter(|e| e.1 == d).map(|e| e.0.as_str()).collect();
            out.push(format!("  {}: {}", &c[1], if got.is_empty() { "I do not know".to_string() } else { got.join("; ") }));
            return true;
        }
        if let Some(c) = Regex::new(r"^What happened (after|before) (.+)\?$").unwrap().captures(t) {
            let Some(e) = self.find_event(&c[2]) else {
                out.push(format!("  I do not know {}", &c[2]));
                return true;
            };
            let mut got = vec![];
            for (i, o) in self.timeline.iter().enumerate() {
                if i == e {
                    continue;
                }
                let r = if &c[1] == "after" { self.before_chain(e, i) } else { self.before_chain(i, e) };
                if r {
                    got.push(o.0.clone());
                }
            }
            out.push(format!("  {} {}: {}", &c[1], self.timeline[e].0, if got.is_empty() { "I do not know".to_string() } else { got.join("; ") }));
            return true;
        }
        if let Some(c) = Regex::new(r"^Which was first, (.+) or (.+)\?$").unwrap().captures(t) {
            let (a, b) = (self.find_event(&c[1]), self.find_event(&c[2]));
            match (a, b) {
                (Some(a), Some(b)) => {
                    if self.before_chain(a, b) {
                        out.push(format!("  {} was first", self.timeline[a].0));
                    } else if self.before_chain(b, a) {
                        out.push(format!("  {} was first", self.timeline[b].0));
                    } else {
                        let first = if a < b { a } else { b };
                        out.push(format!("  maybe {}: I was told it first. Nobody said the order", self.timeline[first].0));
                    }
                }
                _ => out.push("  I do not know one of them".into()),
            }
            return true;
        }
        false
    }

    fn content(&self, text: &str) -> BTreeSet<String> {
        const AUX: [&str; 14] = ["do","does","did","the","a","an","why","is","am","are","was","were","to","it"];
        words_of(&text.to_lowercase()).iter().map(|w| self.stem(w))
            .filter(|w| !AUX.contains(&w.as_str()) && !["yesterday", "today", "tomorrow"].contains(&w.as_str())).collect()
    }

    fn cause_in(&mut self, text: &str, _out: &mut Vec<String>) {
        let t = text.trim().to_lowercase();
        let t = t.trim_end_matches(|c| ".!?".contains(c)).to_string();
        if let Some(w) = self.why_wait.clone() {
            if let Some(c) = Regex::new(r"^because (.+)$").unwrap().captures(&t) {
                if !t.contains(',') {
                    let cause = Self::clause(&c[1]);
                    if !cause.is_empty() {
                        self.causes.push((cause, w));
                        self.why_wait = None;
                        return;
                    }
                }
            }
        }
        if t.chars().any(|c| "\u{201c}\u{201d}\"\u{2018};:".contains(c)) || t.split_whitespace().count() > 40 {
            return;
        }
        const NOT_REASON: [&str; 17] = ["far","much","many","long","on","that","as","well","called","to","very","more","less","good","bad","big","small"];
        const SUBJ: [&str; 15] = ["i","you","he","she","it","we","they","the","my","this","that","there","people","some","many"];
        let first_word = |s: &str| s.split(|c: char| !c.is_alphanumeric() && c != '_').next().unwrap_or("").to_string();
        let wc = |s: &str| s.split_whitespace().count();
        // patterns in Python's order: (group1, group2, cause_is_group2, so)
        let mut cands: Vec<(String, String, bool, bool)> = vec![];
        if let Some(rest) = t.strip_prefix("because ") {
            if let Some(i) = rest.find(", ") {
                cands.push((rest[..i].into(), rest[i + 2..].into(), false, false));
            }
        }
        if let Some(i) = t.find(" because ") {
            let a = t[..i].trim_end_matches(',');
            if !a.is_empty() {
                cands.push((a.into(), t[i + 9..].into(), true, false));
            }
        }
        let mut from = 0;
        while let Some(i) = t[from..].find(", so ").map(|p| p + from) {
            let rest = &t[i + 5..];
            if !rest.is_empty() && !NOT_REASON.contains(&first_word(rest).as_str()) {
                cands.push((t[..i].into(), rest.into(), false, true));
                break;
            }
            from = i + 1;
        }
        let mut from = 0;
        while let Some(i) = t[from..].find(" so ").map(|p| p + from) {
            let rest = &t[i + 4..];
            if !rest.is_empty() && SUBJ.contains(&first_word(rest).as_str()) {
                cands.push((t[..i].into(), rest.into(), false, true));
                break;
            }
            from = i + 1;
        }
        let mut pair = None;
        for (g1, g2, swap, so) in cands {
            if wc(&g1) >= 2 && wc(&g2) >= 1 && !(!swap && so && wc(&g2) < 2) {
                pair = Some(if swap { (Self::clause(&g2), Self::clause(&g1)) } else { (Self::clause(&g1), Self::clause(&g2)) });
                break;
            }
        }
        let Some((cause, effect)) = pair else { return };
        if cause.is_empty() || effect.is_empty() {
            return;
        }
        let bad = Regex::new(r"^(?:that|of|as|for|than|which|who)\b").unwrap();
        if [&cause, &effect].iter().any(|c| bad.is_match(c) || wc(c) < 2) {
            return;
        }
        self.last_why = Some(effect.clone());
        if self.causes.iter().any(|c| c.0 == cause && c.1 == effect) {
            return;
        }
        self.causes.push((cause, effect));
    }

    fn reasons_text(&self, clause: &str, depth: u32, seen: &mut BTreeSet<String>, forward: bool) -> Vec<String> {
        let want = self.content(clause);
        let mut out = vec![];
        for (cause, effect) in self.causes.clone() {
            let (key, other) = if forward { (&cause, &effect) } else { (&effect, &cause) };
            let have = self.content(key);
            if !want.is_empty() && want.is_subset(&have) && !seen.contains(other) {
                seen.insert(other.clone());
                let sub = if depth < 3 { self.reasons_text(other, depth + 1, seen, forward) } else { vec![] };
                out.push(if sub.is_empty() { other.clone() } else { format!("{other} ({})", sub.join("; ")) });
            }
        }
        out
    }

    fn ask_why(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        let t = text.trim();
        if t == "Why?" {
            let got = match &self.last_why {
                Some(w) => self.reasons_text(&w.clone(), 0, &mut BTreeSet::new(), false),
                None => vec![],
            };
            out.push(if got.is_empty() { "  I was told no reason".to_string() } else { format!("  because {}", got.join("; ")) });
            return true;
        }
        if let Some(c) = Regex::new(r"^Why (.+)\?$").unwrap().captures(t) {
            let q = c[1].to_string();
            let fix = |from: &str, to: &str| Regex::new(&format!(r"\b{from}\b")).unwrap().replace_all(&q, to).into_owned();
            let mut got = self.reasons_text(&fix("you", "folly"), 0, &mut BTreeSet::new(), false);
            if got.is_empty() {
                got = self.reasons_text(&fix("you", "i"), 0, &mut BTreeSet::new(), false);
            }
            if got.is_empty() {
                out.push(format!("  I do not know the reason: {q}"));
                let q2 = Regex::new(r"^(?:do|does|did|is|are) ").unwrap().replace(&fix("you", "i"), "").into_owned();
                self.why_wait = Some(Self::clause(&q2));
            } else {
                out.push(format!("  because {}", got.join("; ")));
            }
            return true;
        }
        if let Some(c) = Regex::new(r"^What happened because (.+)\?$").unwrap().captures(t) {
            let got = self.reasons_text(&c[1], 0, &mut BTreeSet::new(), true);
            out.push(if got.is_empty() { format!("  I do not know what came of {}", &c[1]) } else { format!("  so {}", got.join("; ")) });
            return true;
        }
        false
    }

    fn up_chain(&self, name: &str) -> Vec<String> {
        let mut chain = vec![name.to_string()];
        while let Some(r) = self.relations.iter().find(|r| &r[0] == chain.last().unwrap() && r[1] == "in" && !chain.contains(&r[2])) {
            chain.push(r[2].clone());
        }
        chain
    }

    fn read_place_sentence(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        if let Some(q) = Regex::new(r"^Is this an? ([a-z]+)\?$").unwrap().captures(text) {
            let k = self.stem(&q[1]);
            if self.kinds.iter().any(|x| x.0 == k) && !self.frame_asked.contains(&k) {
                self.frame_asked.push(k.clone());
            }
            out.push(format!("  ask this: is it a {k}"));
            return true;
        }
        if let Some(q) = Regex::new(r"^Is this ([A-Z][a-z]+)\?$").unwrap().captures(text) {
            let n = q[1].to_lowercase();
            if !self.here_asked.contains(&n) {
                self.here_asked.push(n.clone());
            }
            out.push(format!("  ask this: is it {n}"));
            return true;
        }
        if let Some(m) = Regex::new(r"^(?:This is|We are in|I am in|Here is) (not )?([A-Z][a-z]+)\.?$").unwrap().captures(text) {
            let n = m[2].to_lowercase();
            if !self.tb.basic.contains(&n) && !self.persons.contains(&n) && &m[2] != "Folly" {
                if !self.placenames.contains(&n) {
                    self.placenames.push(n.clone());
                }
                if m.get(1).is_some() {
                    if !self.here_asked.contains(&n) {
                        self.here_asked.push(n.clone());
                    }
                    if self.here.as_deref() == Some(&n) {
                        self.here = None;
                    }
                    out.push(format!("  not here: this is not {n}"));
                } else {
                    self.here = Some(n.clone());
                    let up = self.up_chain(&n);
                    out.push(format!("  here: this is {n}{}", if up.len() > 1 { format!(", in {}", up[1..].join(", in ")) } else { String::new() }));
                }
                return true;
            }
        }
        let (neg, kind) = if let Some(m) = Regex::new(r"^(?:This|Here) is (not )?an? ([a-z]+)\.?$").unwrap().captures(text) {
            (m.get(1).is_some(), m[2].to_string())
        } else if let Some(m) = Regex::new(r"^(?:We|I) (?:am|are) (?:in|at) (?:the |a |an )?([a-z]+)\.?$").unwrap().captures(text) {
            (false, m[1].to_string())
        } else {
            return false;
        };
        let kind = self.stem(&kind);
        let Some(items) = self.kinds.iter().find(|x| x.0 == kind).map(|x| x.1.clone()) else { return false };
        if neg {
            self.frame_guess.retain(|g| g.0 != kind);
            if !self.frame_asked.contains(&kind) {
                self.frame_asked.push(kind.clone());
            }
            out.push(format!("  not here: this is not a {kind}"));
        } else {
            self.frame_guess.retain(|g| g.0 != kind);
            out.push(format!("  here: this is a {kind}. I can expect: {}", items.join(", ")));
            self.frame_kind = Some(kind);
        }
        true
    }

    fn load_transitive() -> BTreeSet<String> {
        let mut o = BTreeSet::new();
        for l in std::fs::read_to_string("../lang/relations.txt").unwrap_or_default().lines() {
            let l = l.split('#').next().unwrap_or("").trim();
            if let Some(r) = l.strip_prefix("transitive:") {
                o.extend(r.split(',').map(|x| x.trim().to_string()).filter(|x| !x.is_empty()));
            }
        }
        o
    }

    fn is_sign(w: &str) -> bool {
        ["the","a","an","this","that","these","those","my","your","his","her","its","our","their","some","many","several","all",
         "both","each","every","no","any","one","two","three","four","five","six","seven","eight","nine","ten"].contains(&w)
    }

    fn air_noun(&self, w: &str) -> bool {
        let st = self.stem(w);
        if self.seed.contains(w) || self.seed.contains(&st) {
            return false;
        }
        self.tb.air_nouns.contains(w) || self.tb.air_nouns.contains(&st)
            || (w.len() > 6 && ["tion", "sion", "ment", "ness", "ity", "ance", "ence", "ship", "ism", "ology", "hood", "ics"].iter().any(|e| w.ends_with(e)))
    }

    fn is_done_to(&self, w: &str) -> bool {
        const DONE: [&str; 35] = ["made","found","kept","held","seen","known","born","grown","written","taken","given","driven","thrown","built","sent","bent","spent","shown","drawn","chosen","broken","stolen","told","said","meant","brought","bought","caught","taught","thought","fed","led","read","rose","risen"];
        DONE.contains(&w) || (!self.seed.contains(w) && ((w.len() > 3 && (w.ends_with("ed") || w.ends_with("ing"))) || (w.len() > 4 && w.ends_with("ly"))))
    }

    fn is_modifier(&self, text: &str, end: usize, _y: &str) -> bool {
        let Some(c) = Regex::new(r"^ ([a-z]+)").unwrap().captures(&text[end..]) else { return false };
        let n = &c[1];
        if self.not_thing.contains(n) || self.not_thing.contains(&self.stem(n)) || Self::is_sign(n) {
            return false;
        }
        if n.len() > 3 && (n.ends_with("ed") || n.ends_with("ly")) {
            return false;
        }
        true
    }

    fn looks_like_thing(&self, low: &str, x: &str, start: usize, copula: bool) -> bool {
        const VERB_SIGNS: [&str; 33] = ["i","we","you","they","he","she","it","who","which","not","also","often","usually","still","always","never","can","could","will","would","may","might","must","shall","should","do","does","did","to","then","also","just","only"];
        const ADJ_ENDINGS: [&str; 12] = ["ic","ical","al","ous","ive","ful","less","able","ible","est","er","y"];
        const COMPARATIVES: [&str; 20] = ["better","best","worse","worst","more","most","less","least","common","similar","different","various","certain","clad","sudden","own","else","whereas","while","unlike"];
        let sx = self.stem(x);
        if self.not_thing.contains(x) || self.not_thing.contains(&sx) || Self::is_sign(x) || ["i","me","you","we","us","it"].contains(&x) {
            return false;
        }
        let tok = Regex::new(r"[a-z0-9']+").unwrap();
        let prev: Vec<&str> = tok.find_iter(&low[..start]).map(|m| m.as_str()).collect();
        let d1 = prev.last().copied().unwrap_or("");
        let d2 = if prev.len() > 1 { prev[prev.len() - 2] } else { "" };
        let adjs = self.tb.section("how it is");
        let known = self.seed.contains(x) || self.seed.contains(&sx) || self.things.contains(x) || self.persons.contains(&x.to_string());
        let adj = adjs.contains(d1) || (d1.len() > 3 && ADJ_ENDINGS.iter().any(|e| d1.ends_with(e)));
        let has_sign = Self::is_sign(d1) || (!d1.is_empty() && d1.chars().all(|c| c.is_ascii_digit())) || (Self::is_sign(d2) && adj);
        if VERB_SIGNS.contains(&d1) && !has_sign {
            return false;
        }
        if !(has_sign || known || copula) {
            return false;
        }
        if self.air_noun(x) {
            return false;
        }
        if !self.seed.contains(x) && x.len() > 5 && x.ends_with("est") {
            return false;
        }
        if x.len() < 2 || (!self.seed.contains(x) && x.len() > 4 && x.ends_with("ly")) {
            return false;
        }
        if adjs.contains(x) || COMPARATIVES.contains(&x) {
            return false;
        }
        true
    }

    fn pname(&self, w: &str) -> String {
        if self.persons.contains(&w.to_string()) {
            let mut c = w.chars();
            c.next().unwrap().to_uppercase().collect::<String>() + c.as_str()
        } else {
            w.to_string()
        }
    }

    fn derive(&self, x: &str, prep: &str, y: &str) -> Option<Vec<String>> {
        if !self.transitive.contains(prep) {
            return None;
        }
        let mut seen = vec![x.to_string()];
        let mut queue: Vec<Vec<String>> = vec![vec![x.to_string()]];
        while !queue.is_empty() {
            let path = queue.remove(0);
            for r in &self.relations {
                if &r[0] == path.last().unwrap() && r[1] == prep && !seen.contains(&r[2]) {
                    let mut np = path.clone();
                    np.push(r[2].clone());
                    if r[2] == y {
                        return Some(np);
                    }
                    seen.push(r[2].clone());
                    queue.push(np);
                }
            }
        }
        None
    }

    const PREP_RE: &'static str = "in front of|next to|to the left of|to the right of|left of|right of|behind|above|below|under|over|near|by|on|in|at";

    fn relations_in(&self, text: &str, speaker: &str) -> Vec<[String; 3]> {
        let low = text.to_lowercase();
        let re = Regex::new(&format!(r"(?:the |a |an |my |your )?([a-z]+) (?:(?:is|are|was|sits|stands|lies) )?({}) (?:the |a |an |my |your )?([a-z]+)", Self::PREP_RE)).unwrap();
        let not_place = self.tb.section("not a place");
        let mut not_name = self.tb.section("not a name");
        not_name.extend(not_place.iter().cloned());
        let adjs = self.tb.section("how it is");
        let mut out = vec![];
        for c in re.captures_iter(&low) {
            let (x, prep0, y) = (c.get(1).unwrap(), c.get(2).unwrap(), c.get(3).unwrap());
            let (xs, ys) = (x.as_str(), y.as_str());
            let prep = prep0.as_str().replace("to the ", "");
            let whole = c.get(0).unwrap();
            if Regex::new(r"^[a-z]*'s (?:left|right)").unwrap().is_match(&low[whole.end()..]) {
                continue;
            }
            if not_name.contains(xs) || not_place.contains(ys) {
                continue;
            }
            let copula = !low[x.end()..prep0.start()].trim().is_empty();
            if !self.looks_like_thing(&low, xs, x.start(), copula) {
                continue;
            }
            if self.is_done_to(xs) || self.is_done_to(ys) || ["the","a","an","this","that","these","those"].contains(&self.stem(xs).as_str())
                || ["the","a","an","this","that","these","those"].contains(&xs) || self.is_modifier(&low, whole.end(), ys) {
                continue;
            }
            let pron = ["i", "me", "you", "we", "us"].contains(&ys);
            if (self.not_thing.contains(ys) || self.not_thing.contains(&self.stem(ys))) && !pron {
                continue;
            }
            if !pron && ys != "folly" {
                if self.air_noun(ys) || adjs.contains(ys) || ["better","best","worse","worst","more","most","less","least","common","similar","different","various","certain","clad","sudden","own","else","whereas","while","unlike"].contains(&ys) {
                    continue;
                }
                let before = &low[..y.start()];
                let ysign = Regex::new(r"[a-z0-9']+").unwrap().find_iter(before).last().map(|m| m.as_str()).unwrap_or("");
                let yknown = self.seed.contains(ys) || self.seed.contains(&self.stem(ys)) || self.things.contains(ys) || self.persons.contains(&ys.to_string()) || self.placenames.contains(&ys.to_string()) || self.home.rooms.iter().any(|r| r == ys);
                if !(Self::is_sign(ysign) || yknown) {
                    continue;
                }
                if (prep == "by" || prep == "over") && !(self.seed.contains(ys) || self.seed.contains(&self.stem(ys)) || self.persons.contains(&ys.to_string())) {
                    continue;
                }
            }
            let anchor = if ["i", "me", "we", "us"].contains(&ys) {
                if speaker.is_empty() { None } else { Some(speaker.to_string()) }
            } else if ys == "folly" || ys == "you" {
                Some("Folly".to_string())
            } else {
                Some(self.pname(&self.stem(ys)))
            };
            if let Some(a) = anchor {
                out.push([self.pname(&self.stem(xs)), prep, a]);
            }
        }
        let here_re = Regex::new(r"(?:the |a |an )?([a-z]+) (?:is|are) (here|there)\b").unwrap();
        for c in here_re.captures_iter(&low) {
            let x = c.get(1).unwrap();
            if self.looks_like_thing(&low, x.as_str(), x.start(), true) {
                out.push([self.stem(x.as_str()), if &c[2] == "here" { "near".into() } else { "far from".into() }, "Folly".into()]);
            }
        }
        out
    }

    fn read_relations(&mut self, name: &str, text: &str, out: &mut Vec<String>) {
        let speaker = if name != "Folly" { name } else { "" };
        let low = text.to_lowercase();
        let mut rels = self.relations_in(text, speaker);
        let mut own_new: Vec<[String; 3]> = vec![];
        let mut poss_new: Vec<[String; 3]> = vec![];
        for r in &rels {
            if ["in front of", "behind", "left of", "right of"].contains(&r[1].as_str())
                && Regex::new(&format!(r"{} (?:me|you|us|we|i)\b", regex::escape(&r[1]))).unwrap().is_match(&low) {
                own_new.push(r.clone());
            }
        }
        let side_re = Regex::new(r"(?:the |a |an )?([a-z]+) (?:is |are |sits |stands |lies )?(?:on|to|at) (my|your|[a-z]+'s) (left|right)\b").unwrap();
        for c in side_re.captures_iter(&low) {
            let x = c.get(1).unwrap();
            if !self.looks_like_thing(&low, x.as_str(), x.start(), true) {
                continue;
            }
            let who = match &c[2] {
                "my" => if speaker.is_empty() { None } else { Some(speaker.to_string()) },
                "your" => Some("Folly".to_string()),
                o => {
                    let w = o[..o.len() - 2].to_string();
                    if !self.persons.contains(&w) {
                        self.persons.push(w.clone());
                    }
                    Some(self.pname(&w))
                }
            };
            if let Some(w) = who {
                let rel = [self.pname(&self.stem(x.as_str())), format!("{} of", &c[3]), w];
                rels.push(rel.clone());
                own_new.push(rel.clone());
                poss_new.push(rel);
            }
        }
        for [x, prep, y] in rels {
            self.seen_today.insert(x.clone());
            self.seen_today.insert(y.clone());
            self.things.insert(x.clone());
            if y != "Folly" {
                self.things.insert(y.clone());
            }
            let the = |w: &str, p: &Vec<String>| if p.contains(&w.to_string()) { w.to_string() } else { format!("the {w}") };
            let _ = &the;
            if self.transitive.contains(&prep) && (x == y || self.derive(&y, &prep, &x).is_some()) {
                let t = |w: &str| if self.persons.contains(&w.to_lowercase()) { w.to_string() } else { format!("the {w}") };
                out.push(format!("  mismatch: {} can not be {prep} {}{}", t(&x), t(&y),
                    if x == y { String::new() } else { format!(": I was told {} is {prep} {}", t(&y), t(&x)) }));
                out.push("Folly: Which is right?".into());
                continue;
            }
            let rel = [x.clone(), prep.clone(), y.clone()];
            if !self.relations.contains(&rel) || self.held_loc.iter().any(|h| h.0 == x && h.2) {
                let chain = if self.transitive.contains(&prep) { self.derive(&x, &prep, &y) } else { None };
                match chain {
                    Some(c) if c.len() > 2 => out.push(format!("  I know it: {x} {prep} {}", c[1..].join(&format!(" {prep} ")))),
                    _ => {
                        if !self.relations.contains(&rel) {
                            self.relations.push(rel);
                        }
                        self.check_held(&x, &prep, &y, text, out);
                    }
                }
            }
            let rel = [x.clone(), prep.clone(), y.clone()];
            if own_new.contains(&rel) && !self.own.contains(&rel) {
                self.own.push(rel.clone());
            }
            if poss_new.contains(&rel) && !self.poss.contains(&rel) {
                self.poss.push(rel.clone());
            }
            if name != "Folly" && self.relations.contains(&rel) {
                self.src.insert(format!("rel|{x}|{prep}|{y}"), (name.to_string(), self.day));
            }
            self.place_relation(&x, &prep, &y);
            if poss_new.contains(&rel) && self.is_known(&x) {
                let mine = self.side_of(&x, "Folly").unwrap_or("None");
                out.push(format!("  the {x} is {} of {y} (for me: {mine})", prep.replace(" of", "")));
            }
        }
    }

    const COMP: [(&'static str, &'static str); 13] = [("taller","tall"),("bigger","big"),("smaller","small"),("older","old"),("younger","young"),("faster","fast"),("slower","slow"),("heavier","heavy"),("lighter","light"),("longer","long"),("shorter","short"),("stronger","strong"),("weaker","weak")];
    const WEATHER: [&'static str; 10] = ["raining","snowing","sunny","cloudy","windy","foggy","cold","hot","warm","cool"];

    fn comp_re() -> String {
        Self::COMP.iter().map(|c| c.0).collect::<Vec<_>>().join("|")
    }

    fn comp_adj(w: &str) -> &'static str {
        Self::COMP.iter().find(|c| c.0 == w).map_or("", |c| c.1)
    }

    fn more_than(&self, a: &str, adj: &str, b: &str, seen: &mut Vec<String>) -> bool {
        for r in &self.more {
            if r[1] == adj && r[0] == a && !seen.contains(&r[2]) {
                if r[2] == b {
                    return true;
                }
                seen.push(r[2].clone());
                let y = r[2].clone();
                if self.more_than(&y, adj, b, seen) {
                    return true;
                }
            }
        }
        false
    }

    fn me_fix(&self, t: &str) -> String {
        let who = &self.speaker;
        if who.is_empty() || who == "Folly" || !t.contains(" than ") {
            return t.to_string();
        }
        let t = Regex::new(r"^I am ").unwrap().replace(t, format!("{who} is ").as_str()).into_owned();
        let t = Regex::new(r"^Am I ").unwrap().replace(&t, format!("Is {who} ").as_str()).into_owned();
        Regex::new(r"\bthan (?:me|I)\b").unwrap().replace_all(&t, format!("than {who}").as_str()).into_owned()
    }

    fn cname(&self, w: &str) -> String {
        if w.chars().next().unwrap().is_uppercase() { let mut c = w.chars(); c.next().unwrap().to_uppercase().collect::<String>() + c.as_str() } else { self.pname(&w.to_lowercase()) }
    }

    fn is_temp(w: &str) -> bool {
        ["cold", "hot", "warm", "cool"].contains(&w)
    }

    fn old_weather(&self, out: &mut Vec<String>, only_sky: bool) -> bool {
        let mut old: Vec<(String, u32)> = vec![];
        if let Some(w) = &self.weather { old.push(w.clone()); }
        if !only_sky { if let Some(t) = &self.temp { old.push(t.clone()); } }
        if old.is_empty() || old.iter().any(|o| o.1 >= self.day) {
            return false;
        }
        let n = self.day - old.iter().map(|o| o.1).max().unwrap();
        out.push(format!("  I do not know today. I was told it was {} {n} day{} ago", old.iter().map(|o| o.0.clone()).collect::<Vec<_>>().join(" and "), if n > 1 { "s" } else { "" }));
        true
    }

    fn doubt_notes(&self, text: &str, out: &mut Vec<String>) {
        if text.ends_with('?') {
            for d in &self.doubts {
                if d.about.iter().all(|w| Regex::new(&format!(r"(?i)\b{}\b", regex::escape(w))).unwrap().is_match(text)) {
                    out.push(format!("  (not settled: I was also told {})", d.not_));
                }
            }
        }
    }

    fn drop_fact(&mut self, f: &Doubt) {
        match f.kind.as_str() {
            "weather" => {
                let v = f.value[0].clone();
                if Self::is_temp(&v) { self.temp = None; } else { self.weather = None; }
                self.weather_not = Some((v, self.day));
            }
            "more" => self.more.retain(|r| r.to_vec() != f.value),
            "rel" => self.relations.retain(|r| r.to_vec() != f.value),
            _ => self.friends.retain(|r| r.to_vec() != f.value),
        }
        self.doubts.retain(|d| !(d.kind == f.kind && d.value == f.value));
    }

    fn answer_doubt(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        let fact = self.pending_doubt.take().unwrap();
        let t = text.trim().trim_end_matches(|c| c == '.' || c == '!').to_lowercase();
        if t == "yes" {
            self.doubts.retain(|d| *d != fact);
            out.push(format!("  settled: {}", fact.yes));
        } else if t == "no" || (t == "it stopped" && fact.kind == "weather") {
            self.drop_fact(&fact);
            out.push(format!("  settled: {}", fact.not_));
        } else {
            return false;
        }
        true
    }

    fn read_denial(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        if text.ends_with('?') || self.speaker == "Folly" {
            return false;
        }
        let mut t = self.me_fix(text.trim().trim_end_matches(|c| c == '.' || c == '!'));
        let changed = Regex::new(r"(?i) (?:any ?more|no longer|now)$| no longer ").unwrap().is_match(&t);
        t = Regex::new(r"(?i) (?:any ?more|now|today)$").unwrap().replace(&t, "").to_string();
        t = t.replace(" is no longer ", " is not ").replace(" are no longer ", " are not ");
        let low = t.to_lowercase();
        self.doubts.retain(|d| low != d.yes.to_lowercase());
        let mut fact: Option<Doubt> = None;
        if let Some(m) = Regex::new(r"^it is not ([a-z]+)$").unwrap().captures(&low) {
            let w = m[1].to_string();
            let sl = if Self::is_temp(&w) { &self.temp } else { &self.weather };
            if let Some((v, d)) = sl {
                if *v == w {
                    fact = Some(Doubt { kind: "weather".into(), value: vec![w.clone()], yes: format!("it is {w}"), not_: format!("it is not {w}"), about: vec![w.clone()], ask: format!("Is it {w}?"), old: *d != self.day });
                }
            }
        }
        if let Some(m) = Regex::new(&format!(r"^(?:the )?([a-z]+) is not ({}) (?:the |a |an )?([a-z]+)$", Self::PREP_RE)).unwrap().captures(&low) {
            let (x, prep, y) = (self.stem(&m[1]), m[2].to_string(), self.stem(&m[3]));
            for r in self.relations.clone() {
                if r[0].to_lowercase() == x && r[1] == prep && r[2].to_lowercase() == y {
                    let told = self.told.get(&format!("rel|{}|{}|{}", r[0], r[1], r[2]));
                    let name = if self.persons.contains(&x) { let mut c = x.chars(); c.next().unwrap().to_uppercase().collect::<String>() + c.as_str() } else { format!("the {x}") };
                    fact = Some(Doubt { kind: "rel".into(), value: r.to_vec(), yes: format!("{name} is {prep} the {y}"), not_: format!("{name} is not {prep} the {y}"), about: vec![x.clone()], ask: format!("Is {name} {prep} the {y}?"), old: told.map_or(false, |t| t.0 < self.day) });
                }
            }
        }
        if let Some(m) = Regex::new(r"^([a-z]+) and ([a-z]+) are not friends$").unwrap().captures(&low) {
            for f in self.friends.clone() {
                let mut a = vec![f[0].to_lowercase(), f[1].to_lowercase()];
                a.sort();
                let mut b = vec![m[1].to_string(), m[2].to_string()];
                b.sort();
                if a == b {
                    fact = Some(Doubt { kind: "friends".into(), value: f.to_vec(), yes: format!("{} and {} are friends", f[0], f[1]), not_: format!("{} and {} are not friends", f[0], f[1]), about: vec![f[0].clone(), f[1].clone()], ask: format!("Are {} and {} friends?", f[0], f[1]), old: false });
                }
            }
        }
        let cw = Self::comp_re();
        if let Some(m) = Regex::new(&format!(r"^(?:the )?([a-z]+) is not ({cw}) than (?:the )?([a-z]+)$")).unwrap().captures(&low) {
            let adj = Self::comp_adj(&m[2]);
            for r in self.more.clone() {
                if r[0].to_lowercase() == m[1] && r[1] == adj && r[2].to_lowercase() == m[3] {
                    fact = Some(Doubt { kind: "more".into(), value: r.to_vec(), yes: format!("{} is {} than {}", r[0], &m[2], r[2]), not_: format!("{} is not {} than {}", r[0], &m[2], r[2]), about: vec![r[0].clone(), r[2].clone()], ask: format!("Is {} {} than {}?", r[0], &m[2], r[2]), old: false });
                }
            }
        }
        let Some(fact) = fact else { return false };
        if changed || fact.old {
            self.drop_fact(&fact);
            out.push(format!("  changed: {} now", fact.not_));
            return true;
        }
        let mut f2 = fact.clone();
        f2.old = false;
        if !self.doubts.contains(&f2) {
            self.doubts.push(f2.clone());
        }
        out.push(format!("Folly: {}", f2.ask));
        self.pending_doubt = Some(f2);
        false
    }

    const QUANT: &'static str = "(half|some|many|most|a few|few|several|none|not all|a lot)";

    fn room_names_in(&self, text: &str) -> String {
        let mut text = text.to_string();
        for (room, say) in &self.home.say {
            if say.to_lowercase() != format!("the {room}") {
                text = Regex::new(&format!(r"(?i)\b{}\b", regex::escape(say))).unwrap().replace_all(&text, room.as_str()).to_string();
            }
        }
        text
    }

    fn vague_in(&mut self, text: &str, out: &mut Vec<String>) -> String {
        let q = Self::QUANT;
        let r1 = Regex::new(&format!(r"(?i)^{q} of the ([a-z]+) (?:is|are) ([a-z]+)\.?$")).unwrap();
        let r2 = Regex::new(&format!(r"(?i)^There (?:is|are) {q} ([a-z]+)\.?$")).unwrap();
        let r3 = Regex::new(r"(?i)^(?:The |A |An )?([a-z]+) (?:is|are) (kind of|sort of|a bit|a little|sorta) ([a-z]+)\.?$").unwrap();
        let mut keep: Vec<String> = vec![];
        for sent in split_keep_sp(text) {
            if let Some(m) = r1.captures(&sent) {
                let (amt, thing, prop) = (m[1].to_lowercase(), self.stem(&m[2].to_lowercase()), m[3].to_lowercase());
                self.vague.push((thing.clone(), format!("{amt} of the {thing}s"), Some(prop.clone())));
                out.push(format!("  {amt} of the {thing}s are {prop} (not every {thing})"));
                continue;
            }
            if let Some(m) = r2.captures(&sent) {
                let (amt, thing) = (m[1].to_lowercase(), self.stem(&m[2].to_lowercase()));
                self.vague.push((thing.clone(), amt.clone(), None));
                out.push(format!("  {amt} {thing}s (I do not know exactly how many)"));
                continue;
            }
            if let Some(m) = r3.captures(&sent) {
                let (thing, how, prop) = (self.stem(&m[1].to_lowercase()), m[2].to_lowercase(), m[3].to_lowercase());
                self.vague.push((thing.clone(), how.clone(), Some(prop.clone())));
                out.push(format!("  the {thing} is {how} {prop} (not exactly)"));
                continue;
            }
            keep.push(sent);
        }
        keep.join(" ")
    }

    fn vague_answer(&self, thing: &str) -> Option<String> {
        let v = self.vague.iter().filter(|v| v.0 == thing && v.2.is_some()).last()?;
        let prop = v.2.as_ref().unwrap();
        Some(if ["kind of", "sort of", "a bit", "a little", "sorta"].contains(&v.1.as_str()) {
            format!("  I do not know exactly: {} {prop}", v.1)
        } else {
            format!("  I do not know about this {thing}: {} are {prop}", v.1)
        })
    }

    fn compound_in(&mut self, text: &str, out: &mut Vec<String>) -> String {
        let low = text.to_lowercase();
        let re = fancy_regex::Regex::new(r"\b(?:a|an|the) ([a-z]+) (?=([a-z]+)(?: ([a-z]+))?)").unwrap();
        let mut found: Vec<(String, String, Option<String>)> = vec![];
        for c in re.captures_iter(&low).flatten() {
            found.push((c.get(1).unwrap().as_str().into(), c.get(2).unwrap().as_str().into(), c.get(3).map(|m| m.as_str().to_string())));
        }
        for (a, b, c) in found {
            let basic_not_seed = self.tb.basic.contains(&b) && !self.seed.contains(&b);
            if self.value_of(&a).is_none() || basic_not_seed || self.value_of(&b).is_some() {
                continue;
            }
            let pair = format!("{a} {b}");
            let n = { let e = self.pairs.entry(pair.clone()).or_insert(0); *e += 1; *e };
            let before_noun = c.as_ref().map_or(false, |c| self.seed.contains(c) || c == "stand" || c == "shop");
            let is_color = self.value_of(&a).as_deref() == Some("color");
            if !self.compounds.iter().any(|x| x.0 == pair) && (before_noun || (n >= 2 && !is_color)) {
                self.compounds.push((pair.clone(), None));
                self.pending_compound = Some(pair.clone());
                out.push(format!("Folly: Is {pair} one thing?"));
            }
        }
        let mut text = text.to_string();
        for (pair, one) in self.compounds.clone() {
            if one == Some(true) {
                text = Regex::new(&format!(r"(?i)\b{pair}\b")).unwrap().replace_all(&text, pair.replace(' ', "").as_str()).into_owned();
            }
        }
        let nre = Regex::new(r"\b(?:[Hh]is|[Hh]er|[Mm]y|[Tt]heir) ([a-z]+), ([A-Z][a-z]+(?: [A-Z][a-z]+)*)").unwrap();
        for c in nre.captures_iter(&text.clone()) {
            out.push(format!("  name: the {} is {}", &c[1], &c[2]));
            for w in c[2].to_lowercase().split(' ') {
                if !self.names.iter().any(|n| n == w) {
                    self.names.push(w.to_string());
                }
            }
        }
        text
    }

    fn check_held(&mut self, x: &str, prep: &str, y: &str, text: &str, out: &mut Vec<String>) {
        let low = text.to_lowercase();
        if Regex::new(r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|many|some|all|both|there are|are)\b|\d").unwrap().is_match(&low) {
            return;
        }
        if !["on", "in", "under", "at"].contains(&prep) || Regex::new(r"\b(?:move|moves|moved|put|puts|carry|carries|carried|take|takes|took)\b").unwrap().is_match(&low) {
            return;
        }
        let cur = [prep.to_string(), y.to_string()];
        let h = self.held_loc.iter().position(|h| h.0 == x);
        if let Some(hi) = h {
            if self.held_loc[hi].2 && self.held_loc[hi].1.contains(&cur) {
                let others: Vec<[String; 2]> = self.held_loc[hi].1.iter().filter(|c| **c != cur).cloned().collect();
                self.relations.retain(|r| !(r[0] == x && others.contains(&[r[1].clone(), r[2].clone()])));
                self.held_loc.remove(hi);
                out.push(format!("  settled: the {x} is {prep} the {y} (not: {})", others.iter().map(|c| format!("{} the {}", c[0], c[1])).collect::<Vec<_>>().join(", ")));
                return;
            }
        }
        let old: Vec<[String; 2]> = self.relations.clone().into_iter()
            .filter(|r| r[0] == x && ["on", "in", "under", "at"].contains(&r[1].as_str()) && [r[1].clone(), r[2].clone()] != cur && r[2] != y
                && self.derive(y, "in", &r[2]).is_none() && self.derive(&r[2], "in", y).is_none())
            .map(|r| [r[1].clone(), r[2].clone()]).collect();
        if !old.is_empty() {
            let (mut cands, asked, oldn) = match h { Some(hi) => (self.held_loc[hi].1.clone(), self.held_loc[hi].2, Some(self.held_loc[hi].1.len())), None => (vec![], false, None) };
            for c in old {
                if !cands.contains(&c) { cands.push(c); }
            }
            if !cands.contains(&cur) { cands.push(cur); }
            let n = cands.len();
            let line = format!("  ponder: the {x} is {}. I keep both", cands.iter().map(|c| format!("{} the {}", c[0], c[1])).collect::<Vec<_>>().join(" or "));
            match h { Some(hi) => self.held_loc[hi] = (x.to_string(), cands, asked), None => self.held_loc.push((x.to_string(), cands, asked)) }
            if oldn != Some(n) {
                out.push(line);
            }
        }
    }

    fn review(&mut self) -> Vec<String> {
        let mut lines = vec![];
        for w in self.wonders.clone() {
            if self.dictionary.contains_key(&w.0) {
                lines.push(format!("  review: let go of: {} is maybe {} ({} is known now)", w.0, w.1, w.0));
                self.wonders.retain(|x| x.0 != w.0);
            } else if !self.margin.iter().any(|m| m.0 == w.0) {
                self.wonders.retain(|x| x.0 != w.0);
            }
        }
        for h in self.held_loc.clone() {
            let here = h.1.iter().filter(|c| self.relations.contains(&[h.0.clone(), c[0].clone(), c[1].clone()])).count();
            if here < 2 {
                self.held_loc.retain(|x| x.0 != h.0);
                lines.push(format!("  review: let go of: the {} in two places (only one is left)", h.0));
            }
        }
        lines
    }

    fn load_luna() -> Vec<LunaAct> {
        let mut v = vec![];
        for l in std::fs::read_to_string("../lang/luna.txt").unwrap_or_default().lines() {
            let l = l.split('#').next().unwrap().trim();
            let Some((kind, rest)) = l.split_once(':') else { continue };
            let p: Vec<&str> = rest.split('|').map(|x| x.trim()).collect();
            if p.len() >= 3 {
                v.push(LunaAct { kind: kind.trim().into(), say: p[0].into(), prep: p[1].into(), things: p[2].split_whitespace().map(String::from).collect() });
            }
        }
        v
    }

    fn load_rhythm() -> (i32, i32, i32) {
        let (mut bed, mut wake, mut lead) = (20 * 60 + 30, 6 * 60 + 30, 90);
        for l in std::fs::read_to_string("../lang/rhythm.txt").unwrap_or_default().lines() {
            let l = l.split('#').next().unwrap().trim();
            let Some((k, v)) = l.split_once(':') else { continue };
            let (k, v) = (k.trim(), v.trim());
            if (k == "bedtime" || k == "wake") && v.contains(':') {
                let (h, m) = v.split_once(':').unwrap();
                let t = h.parse::<i32>().unwrap_or(0) * 60 + m.parse::<i32>().unwrap_or(0);
                if k == "bedtime" { bed = t } else { wake = t }
            } else if k == "sleepy" {
                lead = v.parse().unwrap_or(90);
            }
        }
        (bed, wake, lead)
    }

    fn home_path(&self, a: &str, b: &str) -> Option<Vec<String>> {
        if a == b {
            return Some(vec![]);
        }
        let mut seen: Vec<(String, Option<String>)> = vec![(a.to_string(), None)];
        let mut queue = vec![a.to_string()];
        while !queue.is_empty() {
            let cur = queue.remove(0);
            for (x, y) in &self.home.doors {
                let n = if *x == cur { Some(y) } else if *y == cur { Some(x) } else { None };
                if let Some(n) = n {
                    if !seen.iter().any(|s| s.0 == *n) {
                        seen.push((n.clone(), Some(cur.clone())));
                        queue.push(n.clone());
                    }
                }
            }
        }
        if !seen.iter().any(|s| s.0 == b) {
            return None;
        }
        let mut path = vec![];
        let mut cur = b.to_string();
        while cur != a {
            path.push(cur.clone());
            cur = seen.iter().find(|s| s.0 == cur).unwrap().1.clone().unwrap();
        }
        path.reverse();
        Some(path)
    }

    fn luna_mut(&mut self) -> Box<Foliage> {
        match self.luna.take() {
            Some(l) => l,
            None => {
                let mut l = Foliage::new();
                l.is_luna = true;
                Box::new(l)
            }
        }
    }

    fn note_told_tag(&mut self, name: &str, text: &str) {
        let (tagged, _) = Self::tag_secrets(text);
        for c in Regex::new(r"\b(My|Your|His|Her|[A-Z][a-z]+'s) ([a-z]+(?: [a-z]+)?) is (tag[a-z]+)").unwrap().captures_iter(&tagged) {
            let owner = match &c[1] {
                "My" => name.to_string(),
                "Your" => "you".to_string(),
                "His" | "Her" => c[1].replace("'s", "").to_lowercase(),
                o => o[..o.len() - 2].to_string(),
            };
            self.told_tag.retain(|t| !(t.0 == owner && t.1 == c[2]));
            self.told_tag.push((owner, c[2].to_string(), c[3].to_string()));
        }
    }

    fn luna_listens(&mut self, name: &str, text: &str) {
        if self.is_luna || Regex::new(r"^(?:Now )?[Ii]t is \d").unwrap().is_match(text.trim()) {
            return;
        }
        let mut l = self.luna_mut();
        l.note_told_tag(name, text);
        l.read_line(name, text, &mut vec![]);
        self.luna_noted(&l, text);
        self.luna = Some(l);
    }

    fn luna_noted(&mut self, l: &Foliage, text: &str) {
        for w in Regex::new(r"[a-z]+").unwrap().find_iter(&text.to_lowercase()) {
            let t = l.stem(w.as_str());
            if l.things.contains(&t) && t != "luna" && !self.luna_life.heard.contains(&t) {
                self.luna_life.heard.push(t);
            }
        }
    }

    fn luna_pick(&mut self) -> Option<(usize, Option<String>)> {
        self.luna_life.ticks += 1;
        let heard: BTreeSet<String> = self.luna_life.heard.iter().cloned().collect();
        let fresh: Vec<String> = heard.iter().filter(|t| !self.luna_life.seen.contains(t)).cloned().collect();
        let mut options: Vec<(usize, Vec<Option<String>>)> = vec![];
        for (ai, a) in self.luna_acts.iter().enumerate() {
            if a.things == ["@rooms"] {
                let rooms: Vec<Option<String>> = self.home.rooms.iter().filter(|r| Some(*r) != self.home.outside.as_ref() && **r != self.luna_life.room).map(|r| Some(r.clone())).collect();
                if !rooms.is_empty() {
                    options.push((ai, rooms));
                }
                continue;
            }
            let ts: Vec<Option<String>> = a.things.iter().filter(|t| heard.contains(*t)).map(|t| Some(t.clone())).collect();
            if !a.things.is_empty() && ts.is_empty() {
                continue;
            }
            options.push((ai, if ts.is_empty() { vec![None] } else { ts }));
        }
        if options.is_empty() {
            return None;
        }
        let tired = self.luna_life.energy < 0.35;
        let calm = |k: &str| k == "sleep" || k == "sit" || k == "wash";
        let mut pool: Vec<(usize, Option<String>)> = vec![];
        for (ai, ts) in &options {
            for t in ts {
                let k = self.luna_acts[*ai].kind.as_str();
                if calm(k) == tired || k == "wash" || k == "wander" {
                    pool.push((*ai, t.clone()));
                }
            }
        }
        if pool.is_empty() {
            for (ai, ts) in &options {
                for t in ts {
                    pool.push((*ai, t.clone()));
                }
            }
        }
        let plays: Vec<(usize, Option<String>)> = pool.iter().filter(|p| self.luna_acts[p.0].kind == "play").cloned().collect();
        pool.extend(plays.clone());
        pool.extend(plays);
        let newer: Vec<(usize, Option<String>)> = pool.iter().filter(|p| p.1.as_ref().map_or(false, |t| fresh.contains(t))).cloned().collect();
        let key = format!("{}|{}|{}", self.day, self.luna_life.ticks, self.luna_life.doing.clone().unwrap_or_else(|| "None".into()));
        let h = u128::from_be_bytes(md5::compute(key.as_bytes()).0);
        let usev = if !newer.is_empty() && h % 10 < 7 { &newer } else { &pool };
        let pick = usev[((h / 10) % usev.len() as u128) as usize].clone();
        let k = self.luna_acts[pick.0].kind.as_str();
        let e = self.luna_life.energy + if calm(k) { 0.3 } else { -0.22 };
        self.luna_life.energy = ((e.min(1.0)) * 1000.0).round() / 1000.0;
        self.luna_life.seen = heard.into_iter().collect();
        Some(pick)
    }

    fn thing_room(&self, t: &str, depth: u32) -> Option<String> {
        if self.home.rooms.iter().any(|r| r == t) {
            return Some(t.to_string());
        }
        for r in &self.relations {
            if r[0] == t && depth < 3 && r[2] != t {
                if let Some(x) = self.thing_room(&r[2], depth + 1) {
                    return Some(x);
                }
            }
        }
        self.home.usual.get(t).cloned()
    }

    fn luna_tick(&mut self) {
        if !self.luna_life.path.is_empty() {
            self.luna_life.room = self.luna_life.path.remove(0);
            if !self.luna_life.path.is_empty() {
                let dest = self.luna_life.pending.as_ref().unwrap().2.clone();
                self.luna_life.doing = Some(format!("walking to {}", self.home.rname(&dest)));
                self.luna_place(None, None);
                return;
            }
            let (a, t, _) = self.luna_life.pending.take().unwrap();
            self.luna_do(a, t);
            return;
        }
        let Some((a, t)) = self.luna_pick() else { return };
        let target = t.as_ref().and_then(|t| self.thing_room(t, 0)).unwrap_or_else(|| self.luna_life.room.clone());
        if target != self.luna_life.room {
            if let Some(p) = self.home_path(&self.luna_life.room.clone(), &target) {
                if !p.is_empty() {
                    self.luna_life.path = p;
                    self.luna_life.pending = Some((a, t, target));
                    self.luna_tick();
                    return;
                }
            }
        }
        self.luna_do(a, t);
    }

    fn luna_do(&mut self, ai: usize, t: Option<String>) {
        let a = self.luna_acts[ai].clone();
        if a.kind == "wander" {
            self.luna_life.doing = Some(a.say.replace("{t}", &self.home.rname(t.as_deref().unwrap_or(""))));
            self.luna_place(None, None);
            return;
        }
        self.luna_life.doing = Some(match &t { Some(t) => a.say.replace("{t}", t), None => a.say.clone() });
        self.luna_place(if t.is_some() { Some(a.prep.as_str()) } else { None }, t.as_deref());
        if a.kind == "play" {
            if let Some(t) = &t {
                self.relations.retain(|r| r[0] != *t);
                self.relations.push([t.clone(), "in".into(), self.luna_life.room.clone()]);
            }
        }
    }

    fn luna_place(&mut self, prep: Option<&str>, t: Option<&str>) {
        self.relations.retain(|r| r[0] != "luna");
        if let (Some(t), Some(p)) = (t, prep) {
            if p != "none" {
                self.relations.push(["luna".into(), p.into(), t.into()]);
            }
        }
        self.things.insert("luna".into());
    }

    fn luna_hears(&mut self, name: &str, text: &str, out: &mut Vec<String>) {
        let mut l = self.luna_mut();
        let mut o = vec![];
        l.note_told_tag(name, text);
        l.read_line(name, text, &mut o);
        self.luna_noted(&l, text);
        self.luna = Some(l);
        if text.trim().ends_with('?') {
            for line in o {
                if line.starts_with("  ") {
                    out.push(format!("Luna: {}", line.trim()));
                }
            }
        } else {
            out.push("Luna: Mew.".into());
        }
    }

    fn receive_dream(&mut self, out: &mut Vec<String>) {
        let l = self.luna_mut();
        let mut topics: Vec<String> = vec![];
        let mut conflicts: Vec<(String, String, String)> = vec![];
        for r in &l.relations {
            if !self.relations.contains(r) {
                self.relations.push(r.clone());
                topics.push(r[0].clone());
            }
        }
        for (x, kinds) in &l.props {
            for (kind, d) in kinds {
                let mine = self.props.iter().find(|p| p.0 == *x).and_then(|p| p.1.iter().find(|k| k.0 == *kind)).map(|k| k.1.clone());
                match mine {
                    None => {
                        match self.props.iter_mut().find(|p| p.0 == *x) {
                            Some(p) => p.1.push((kind.clone(), d.clone())),
                            None => self.props.push((x.clone(), vec![(kind.clone(), d.clone())])),
                        }
                        topics.push(x.clone());
                    }
                    Some(m) if m.value != d.value => {
                        let theirs = d.value.clone().unwrap_or_else(|| d.cands.join(" or "));
                        conflicts.push((x.clone(), theirs, m.value.clone().unwrap_or_else(|| "None".into())));
                    }
                    _ => {}
                }
            }
        }
        for (w, e) in &l.dictionary {
            if !self.dictionary.contains_key(w) {
                self.note_order(w);
                self.dictionary.insert(w.clone(), e.clone());
                topics.push(w.clone());
            }
        }
        for t in &l.things {
            self.things.insert(t.clone());
        }
        self.luna = Some(l);
        let mut uniq: Vec<String> = vec![];
        for t in topics {
            if !uniq.contains(&t) {
                uniq.push(t);
            }
        }
        self.dreams = uniq.clone();
        if !uniq.is_empty() || !conflicts.is_empty() {
            let tail = if uniq.is_empty() { ".".to_string() } else {
                format!(" of {}.", uniq.iter().take(3).map(|t| if self.dictionary.contains_key(t) { t.clone() } else { format!("the {t}") }).collect::<Vec<_>>().join(", "))
            };
            out.push(format!("  I had a dream. It was Luna's: he keeps it, I only have the feeling{tail}"));
        }
        for (x, theirs, mine) in conflicts {
            out.push(format!("  In the dream the {x} was {theirs}. I keep what I know: {mine}."));
        }
    }

    fn clock_in(&mut self, name: &str, text: &str, out: &mut Vec<String>) -> bool {
        let Some(m) = Regex::new(r"^(?:Now )?[Ii]t is (\d{1,2}):(\d{2}) ?(am|pm|a\.m\.|p\.m\.)?\.?$").unwrap().captures(text.trim()) else { return false };
        let mut h: i32 = m[1].parse().unwrap();
        let mi: i32 = m[2].parse().unwrap();
        let ap = m.get(3).map_or(String::new(), |x| x.as_str().replace('.', "").to_lowercase());
        if ap == "pm" && h < 12 { h += 12; }
        if ap == "am" && h == 12 { h = 0; }
        let t = h * 60 + mi;
        self.clock = Some(t);
        if !self.is_luna {
            self.luna_tick();
        }
        let (bed, wake, lead) = self.rh;
        let night = t >= bed || t < wake;
        if self.asleep && !night {
            self.asleep = false;
            out.push("  good morning. I slept.".into());
            if !self.is_luna {
                if let Some(st) = self.home.start.clone() {
                    if self.heart_room != st {
                        self.heart_room = st.clone();
                        out.push(format!("  I go to {}.", self.home.rname(&st)));
                    }
                }
                self.receive_dream(out);
            }
            return true;
        }
        if !self.asleep {
            if night {
                out.push("  I am sleepy. It is my time to sleep. Good night.".into());
                if let Some(sl) = self.home.sleep.clone() {
                    if self.heart_room != sl {
                        self.heart_room = sl.clone();
                        out.push(format!("  I go to {} to sleep.", self.home.rname(&sl)));
                    }
                }
                out.push("  Luna comes. He watches over the room.".into());
                self.raw_sentence = true;
                self.read_line_inner(name, "Good night.", out);
                self.raw_sentence = false;
                self.asleep = true;
            } else if bed - lead <= t && t < bed {
                let f = (t - (bed - lead)) as f64 / lead as f64;
                self.stamina = self.stamina.min(((1.0 - 0.8 * f) * 1000.0).round() / 1000.0);
                out.push(if f < 0.7 { "  I am getting sleepy." } else { "  I am very sleepy. Soon I sleep." }.into());
            }
        }
        true
    }

    fn ask_luna(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        if text == "What is Luna doing?" {
            if self.luna_life.doing.is_none() {
                self.luna_tick();
            }
            let d = self.luna_life.doing.clone();
            out.push(match d {
                Some(d) => {
                    let where_ = if !self.luna_life.room.is_empty() && self.luna_life.path.is_empty() && !d.starts_with("looking around") {
                        format!(" in {}", self.home.rname(&self.luna_life.room))
                    } else { String::new() };
                    format!("  Luna is {d}{where_}.")
                }
                None => "  I do not know. Luna is somewhere.".into(),
            });
            return true;
        }
        if text == "Where is Luna?" {
            if self.luna_life.doing.is_none() {
                self.luna_tick();
            }
            let rel = self.relations.iter().find(|r| r[0] == "luna").cloned();
            let room = self.luna_life.room.clone();
            out.push(if !self.luna_life.path.is_empty() {
                format!("  Luna is on his way, in {} now.", self.home.rname(&room))
            } else {
                match rel { Some(r) => format!("  Luna is in {}, {} the {}.", self.home.rname(&room), r[1], r[2]), None => format!("  Luna is in {}.", self.home.rname(&room)) }
            });
            return true;
        }
        if let Some(m) = Regex::new(r"^I (?:go|walk) to (?:the |your |my )?([a-z0-9 ]+?)\.?$").unwrap().captures(text) {
            if self.speaker == "Folly" {
                let mut room = m[1].trim().to_string();
                for (rid, say) in &self.home.say {
                    if room == say.replacen("the ", "", 1) || room == *rid {
                        room = rid.clone();
                    }
                }
                if self.home.rooms.contains(&room) && room != self.heart_room {
                    if let Some(path) = self.home_path(&self.heart_room, &room) {
                        if !path.is_empty() {
                            let mut all = vec![self.heart_room.clone()];
                            all.extend(path);
                            out.push(format!("  I walk: {}.", all.iter().map(|r| self.home.rname(r)).collect::<Vec<_>>().join(" to ")));
                            self.heart_room = room;
                            self.scene.push(text.to_string());
                            return true;
                        }
                    }
                } else if room == self.heart_room {
                    out.push(format!("  I am already in {}.", self.home.rname(&room)));
                    self.scene.push(text.to_string());
                    return true;
                }
            }
        }
        if Regex::new(r"^What did you dream\??$").unwrap().is_match(text) {
            out.push(if self.dreams.is_empty() { "  I do not remember a dream.".to_string() } else { format!("  Something about {}. Luna remembers it, not me.", self.dreams.iter().take(3).cloned().collect::<Vec<_>>().join(", ")) });
            return true;
        }
        if text == "Where are you?" {
            out.push(format!("  I am in {}.", self.home.rname(&self.heart_room)));
            return true;
        }
        if let Some(m) = Regex::new(r"^How (?:do I|does Luna|do you) (?:get|go) from (?:the )?([a-z0-9 ]+?) to (?:the )?([a-z0-9 ]+?)\?$").unwrap().captures(text) {
            let (a, b) = (m[1].to_string(), m[2].to_string());
            let path = if self.home.rooms.contains(&a) && self.home.rooms.contains(&b) { self.home_path(&a, &b) } else { None };
            out.push(match path {
                Some(p) if !p.is_empty() => {
                    let mut all = vec![a];
                    all.extend(p);
                    format!("  {}.", all.iter().map(|r| self.home.rname(r)).collect::<Vec<_>>().join(" to "))
                }
                Some(_) => "  You are already there.".into(),
                None => "  I do not know a way.".into(),
            });
            return true;
        }
        false
    }

    fn today_w(&self, w: &str) -> bool {
        let s = if Self::is_temp(w) { &self.temp } else { &self.weather };
        s.as_ref().map_or(false, |x| x.0 == w && x.1 == self.day)
    }

    fn usually(&mut self, w: &str, out: &mut Vec<String>) {
        for [c, r, who] in self.usual.clone() {
            if !(self.today_w(&c) && (w == c || w == r)) {
                continue;
            }
            let s = if Self::is_temp(&r) { &self.temp } else { &self.weather };
            let now = s.as_ref().filter(|x| x.1 == self.day).map(|x| x.0.clone());
            match now {
                None => out.push(format!("  [guessed] maybe it is {r} ({who} said it usually is)")),
                Some(n) if n != r => out.push(format!("  not the usual this time: {c} and {n}")),
                _ => {}
            }
        }
    }

    fn read_usual(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        let Some(u) = Regex::new(r"^When it is ([a-z]+), it is usually ([a-z]+)\.?$").unwrap().captures(text.trim()) else { return false };
        if !Self::WEATHER.contains(&&u[1]) || !Self::WEATHER.contains(&&u[2]) {
            return false;
        }
        let rule = [u[1].to_string(), u[2].to_string(), self.speaker.clone()];
        if !self.usual.contains(&rule) {
            self.usual.push(rule);
        }
        out.push(format!("  usually: {}, then {} (not always)", &u[1], &u[2]));
        true
    }

    fn told_by(&self, sentence: &str) -> Vec<(String, String)> {
        let t = self.me_fix(sentence.trim().trim_end_matches(|c| c == '.' || c == '?'));
        let low = t.to_lowercase();
        if let Some(m) = Regex::new(r"^it is ([a-z]+)$").unwrap().captures(&low) {
            let w = m[1].to_string();
            if Self::WEATHER.contains(&w.as_str()) {
                let s = if Self::is_temp(&w) { &self.temp } else { &self.weather };
                return if s.as_ref().map_or(false, |x| x.0 == w) { vec![(format!("it is {w}"), format!("weather|{w}"))] } else { vec![] };
            }
        }
        let cw = Self::comp_re();
        if let Some(m) = Regex::new(&format!(r"^(?:the )?([a-z]+) is ({cw}) than (?:the )?([a-z]+)$")).unwrap().captures(&low) {
            let (x, j, y) = (m[1].to_string(), Self::comp_adj(&m[2]), m[3].to_string());
            let mut queue: Vec<(String, Vec<(String, String)>)> = vec![(x.clone(), vec![])];
            let mut seen = vec![x];
            while !queue.is_empty() {
                let (cur, path) = queue.remove(0);
                for [a, adj, b] in &self.more {
                    if adj == j && a.to_lowercase() == cur && !seen.contains(&b.to_lowercase()) {
                        let mut link = path.clone();
                        link.push((format!("{a} is {} than {b}", &m[2]), format!("more|{a}|{adj}|{b}")));
                        if b.to_lowercase() == y {
                            return link;
                        }
                        seen.push(b.to_lowercase());
                        queue.push((b.to_lowercase(), link));
                    }
                }
            }
            return vec![];
        }
        if let Some(m) = Regex::new(&format!(r"^(?:the )?([a-z]+) is ({}) (?:the |a |an )?([a-z]+)$", Self::PREP_RE)).unwrap().captures(&low) {
            let (x, p, y) = (self.stem(&m[1]), m[2].to_string(), self.stem(&m[3]));
            let mut path = self.derive(&x, &p, &y).unwrap_or_default();
            if path.is_empty() {
                if let Some(r) = self.relations.iter().find(|r| r[0].to_lowercase() == x && r[1] == p && r[2].to_lowercase() == y) {
                    path = vec![r[0].clone(), r[2].clone()];
                }
            }
            return path.windows(2).map(|w| (format!("{} is {p} {}", w[0], w[1]), format!("rel|{}|{p}|{}", w[0], w[1]))).collect();
        }
        if let Some(m) = Regex::new(r"^(?:the )?([a-z]+) is ([a-z]+)$").unwrap().captures(&low) {
            let x = self.stem(&m[1]);
            for (e, ks) in &self.props {
                if *e == x {
                    for (kind, d) in ks {
                        if d.value.as_deref() == Some(&m[2]) {
                            return vec![(format!("{x} is {}", &m[2]), format!("prop|{x}|{kind}"))];
                        }
                    }
                }
            }
        }
        vec![]
    }

    fn ask_source(&self, text: &str, out: &mut Vec<String>) -> bool {
        let Some(m) = Regex::new(r"^(?:Who told you|How do you know)(?: that)? (.+)\?$").unwrap().captures(text.trim()) else { return false };
        let links = self.told_by(&m[1]);
        if links.is_empty() {
            out.push("  Nobody told me that".into());
        }
        for (said, key) in links {
            match self.src.get(&key) {
                Some((who, day)) => {
                    let ago = if *day == self.day { " today".to_string() } else { let n = self.day - day; format!(" {n} day{} ago", if n > 1 { "s" } else { "" }) };
                    out.push(format!("  {who} told me{ago}: {said}"));
                }
                None => out.push(format!("  I do not know who told me: {said}")),
            }
        }
        true
    }

    fn read_misc(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        let t0 = text.trim().trim_end_matches('.').to_string();
        let t = self.me_fix(&t0);
        let cw = Self::comp_re();
        if let Some(m) = Regex::new(&format!(r"(?i)^(?:the )?([A-Za-z]+) is ({cw}) than (?:the )?([A-Za-z]+)$")).unwrap().captures(&t) {
            for w in [&m[1], &m[3]] {
                let l = w.to_lowercase();
                if w.chars().next().unwrap().is_uppercase() && !self.persons.contains(&l) && !self.tb.basic.contains(&l) {
                    self.persons.push(l);
                }
            }
            let (a, adj, b) = (self.cname(&m[1]), Self::comp_adj(&m[2].to_lowercase()), self.cname(&m[3]));
            let cmp = m[2].to_lowercase();
            if a == b {
                out.push(format!("  mismatch: {a} can not be {cmp} than {b}"));
                out.push("Folly: Who do you mean?".into());
            } else if self.more_than(&b, adj, &a, &mut vec![]) {
                out.push(format!("  mismatch: I was told {b} is {cmp} than {a}"));
            } else {
                self.more.push([a.clone(), adj.to_string(), b.clone()]);
                self.src.insert(format!("more|{a}|{adj}|{b}"), (self.speaker.clone(), self.day));
                out.push(format!("  {a} is {cmp} than {b}"));
            }
            return true;
        }
        if let Some(m) = Regex::new(r"^([A-Z][a-z]+) and ([A-Z][a-z]+) are friends$").unwrap().captures(&t) {
            let (a, b) = (m[1].to_string(), m[2].to_string());
            for w in [&a, &b] {
                if !self.persons.contains(&w.to_lowercase()) {
                    self.persons.push(w.to_lowercase());
                }
            }
            if !self.friends.contains(&[a.clone(), b.clone()]) {
                self.friends.push([a.clone(), b.clone()]);
            }
            out.push(format!("  {a} and {b} are friends"));
            return true;
        }
        if let Some(m) = Regex::new(&format!(r"(?i)^It is ({})(?: today| now)?$", Self::WEATHER.join("|"))).unwrap().captures(&t) {
            let w = m[1].to_lowercase();
            if Self::is_temp(&w) { self.temp = Some((w.clone(), self.day)); } else { self.weather = Some((w.clone(), self.day)); }
            self.weather_not = None;
            self.src.insert(format!("weather|{w}"), (self.speaker.clone(), self.day));
            out.push(format!("  today it is {w}"));
            self.usually(&w, out);
            return true;
        }
        false
    }

    fn ask_home(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        if self.ask_luna(text, out) {
            return true;
        }
        if Regex::new(r"^Where do you sleep\?$").unwrap().is_match(text) {
            out.push(match &self.home.sleep { Some(r) => format!("  I sleep in {}.", self.home.rname(r)), None => "  I do not know.".into() });
            return true;
        }
        if Regex::new(r"^Where do I (?:work|keep my things)\?$").unwrap().is_match(text) {
            out.push(match self.home.owner.iter().find(|o| o.1 == "you") { Some(o) => format!("  You work in {}.", self.home.rname(&o.0)), None => "  I do not know.".into() });
            return true;
        }
        false
    }

    fn ask_misc(&self, text: &str, out: &mut Vec<String>) -> bool {
        let t = self.me_fix(text.trim());
        let cw = Self::comp_re();
        if let Some(m) = Regex::new(&format!(r"(?i)^Is (?:the )?([A-Za-z]+) ({cw}) than (?:the )?([A-Za-z]+)\?$")).unwrap().captures(&t) {
            let (a, adj, b) = (self.cname(&m[1]), Self::comp_adj(&m[2].to_lowercase()), self.cname(&m[3]));
            let cmp = m[2].to_lowercase();
            if self.more_than(&a, adj, &b, &mut vec![]) {
                out.push(format!("  yes: {a} is {cmp} than {b}"));
            } else if self.more_than(&b, adj, &a, &mut vec![]) {
                out.push(format!("  no: {b} is {cmp} than {a}"));
            } else {
                out.push(format!("  I do not know if {a} is {cmp} than {b}"));
            }
            return true;
        }
        if let Some(m) = Regex::new(&format!(r"(?i)^Who is ({cw}) than (?:the )?([A-Za-z]+)\?$")).unwrap().captures(&t) {
            let adj = Self::comp_adj(&m[1].to_lowercase());
            let b = self.cname(&m[2]);
            let mut who: Vec<String> = self.more.iter().filter(|r| r[1] == adj && self.more_than(&r[0], adj, &b, &mut vec![])).map(|r| r[0].clone()).collect();
            who.sort();
            who.dedup();
            out.push(if who.is_empty() { format!("  I do not know who is {} than {b}", m[1].to_lowercase()) } else { format!("  {}", who.join(", ")) });
            return true;
        }
        if let Some(m) = Regex::new(r"^Are ([A-Z][a-z]+) and ([A-Z][a-z]+) friends\?$").unwrap().captures(&t) {
            let (a, b) = (m[1].to_string(), m[2].to_string());
            out.push(if self.friends.contains(&[a.clone(), b.clone()]) || self.friends.contains(&[b.clone(), a.clone()]) { format!("  yes: {a} and {b} are friends") } else { format!("  I do not know if {a} and {b} are friends") });
            return true;
        }
        if let Some(m) = Regex::new(r"^Who is a friend of ([A-Z][a-z]+)\?$").unwrap().captures(&t) {
            let a = m[1].to_string();
            let mut fr: Vec<String> = self.friends.iter().filter(|f| f[0] == a || f[1] == a).map(|f| if f[0] == a { f[1].clone() } else { f[0].clone() }).collect();
            fr.sort();
            fr.dedup();
            out.push(if fr.is_empty() { format!("  I do not know a friend of {a}") } else { format!("  {}", fr.join(", ")) });
            return true;
        }
        if let Some(m) = Regex::new(&format!(r"(?i)^Is it ({})\?$", Self::WEATHER.join("|"))).unwrap().captures(&t) {
            let w = m[1].to_lowercase();
            let slot = if Self::is_temp(&w) { &self.temp } else { &self.weather };
            if let Some(s) = slot {
                if s.1 < self.day {
                    out.push(format!("  I do not know today. I was told it was {} {} day{} ago", s.0, self.day - s.1, if self.day - s.1 > 1 { "s" } else { "" }));
                } else {
                    out.push(if s.0 == w { format!("  yes: it is {w}") } else { format!("  no: it is {}", s.0) });
                }
            } else if self.weather_not.as_ref().map_or(false, |n| n.0 == w && n.1 == self.day) {
                out.push(format!("  no: it is not {w}"));
            } else {
                let guess = self.usual.iter().find(|u| u[1] == w && self.today_w(&u[0])).cloned();
                out.push(match guess {
                    Some(g) => format!("  maybe: it is usually {w} when it is {} [guessed]", g[0]),
                    None => "  I do not know the weather".into(),
                });
            }
            return true;
        }
        if Regex::new(r"(?i)^What is the weather(?: like)?\?$").unwrap().is_match(&t) {
            if self.old_weather(out, false) {
                return true;
            }
            let now: Vec<String> = [&self.weather, &self.temp].iter().filter_map(|x| x.as_ref().map(|y| y.0.clone())).collect();
            out.push(if now.is_empty() { "  I do not know the weather".into() } else { format!("  it is {}", now.join(" and ")) });
            return true;
        }
        false
    }

    fn direction(word: &str) -> [f64; 3] {
        let d = md5::compute(word.as_bytes());
        let hex = format!("{:x}", d);
        let h = i64::from_str_radix(&hex[..6], 16).unwrap() as f64;
        let hi = h as i64;
        let v = [h.cos(), h.sin(), (((hi % 7) - 3) as f64) / 3.0];
        let n = (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt();
        let n = if n == 0.0 { 1.0 } else { n };
        [v[0] / n, v[1] / n, v[2] / n]
    }

    fn radius(&self, w: &str) -> Option<f64> {
        self.place.get(w).map(|p| (p[0] * p[0] + p[1] * p[1] + p[2] * p[2]).sqrt())
    }

    fn put(&mut self, w: &str, radius: f64) {
        let mut d = Self::direction(w);
        if let Some(old) = self.place.get(w) {
            let r = self.radius(w).filter(|r| *r != 0.0).unwrap_or(1.0);
            d = [old[0] / r, old[1] / r, old[2] / r];
        }
        let r3 = |x: f64| (x * radius * 1000.0).round() / 1000.0;
        self.place.insert(w.to_string(), [r3(d[0]), r3(d[1]), r3(d[2])]);
    }

    fn come_near(&mut self, w: &str) {
        self.come_near_f(w, 0.7, 0.5);
    }

    fn come_near_f(&mut self, w: &str, factor: f64, floor: f64) {
        let r = self.radius(w);
        self.put(w, f64::max(floor, r.unwrap_or(3.0) * factor));
    }

    fn drift_far(&mut self, w: &str, factor: f64) {
        if let Some(r) = self.radius(w) {
            self.put(w, f64::min(6.0, r / f64::max(factor, 0.05)));
        }
    }

    fn is_known(&self, w: &str) -> bool {
        w == "Folly" || self.known.iter().any(|k| k == w)
    }

    fn heading_of(&self, p: &str) -> Option<[f64; 2]> {
        if p == "Folly" {
            return Some([0.0, 1.0]);
        }
        let target = match self.heading.get(p) {
            Some(t) => Some(t.clone()),
            None if self.talkers.iter().any(|t| t == p) => Some("Folly".to_string()),
            None => None,
        }?;
        if !self.is_known(p) || (target != "Folly" && !self.is_known(&target)) {
            return None;
        }
        let a = self.place.get(p)?;
        let b = if target == "Folly" { [0.0, 0.0, 0.0] } else { *self.place.get(&target)? };
        let (dx, dy) = (b[0] - a[0], b[1] - a[1]);
        let n = dx.hypot(dy);
        if n > 1e-6 { Some([dx / n, dy / n]) } else { None }
    }

    fn side_of(&self, x: &str, p: &str) -> Option<&'static str> {
        let h = self.heading_of(p)?;
        if !self.is_known(x) || !self.is_known(p) {
            return None;
        }
        let a = if p == "Folly" { [0.0, 0.0] } else { let q = self.place.get(p)?; [q[0], q[1]] };
        let q = self.place.get(x)?;
        let r = [q[0] - a[0], q[1] - a[1]];
        let left = r[0] * -h[1] + r[1] * h[0];
        let front = r[0] * h[0] + r[1] * h[1];
        Some(if left.abs() >= front.abs() { if left > 0.0 { "left" } else { "right" } } else if front > 0.0 { "front" } else { "behind" })
    }

    fn place_relation(&mut self, x: &str, prep: &str, y: &str) {
        let a = if y == "Folly" {
            [0.0, 0.0, 0.0]
        } else {
            if !self.place.contains_key(y) {
                self.come_near(y);
            }
            self.place[y]
        };
        if prep == "far from" {
            self.put(x, 3.5);
            return;
        }
        let mut v: [f64; 3] = match prep {
            "on" | "over" | "above" => [0.0, 0.0, 0.4],
            "under" | "below" => [0.0, 0.0, -0.4],
            "in" => [0.05, 0.05, 0.0],
            "at" => [0.3, 0.0, 0.0],
            "by" | "near" | "next to" => [0.4, 0.0, 0.0],
            "behind" => [0.0, -0.4, 0.0],
            "in front of" => [0.0, 0.4, 0.0],
            "left of" => [-0.4, 0.0, 0.0],
            "right of" => [0.4, 0.0, 0.0],
            _ => [0.3, 0.2, 0.0],
        };
        let rel = [x.to_string(), prep.to_string(), y.to_string()];
        if self.own.contains(&rel) && ["in front of", "behind", "left of", "right of"].contains(&prep) {
            let h = self.heading_of(y);
            if h.is_none() && self.poss.contains(&rel) {
                if y != "Folly" && !self.facing_wait.contains(&rel) {
                    self.facing_wait.push(rel);
                }
                return;
            }
            if let Some(h) = h {
                let lf = [-h[1], h[0]];
                v = match prep {
                    "in front of" => [h[0] * 0.4, h[1] * 0.4, 0.0],
                    "behind" => [-h[0] * 0.4, -h[1] * 0.4, 0.0],
                    "left of" => [lf[0] * 0.4, lf[1] * 0.4, 0.0],
                    _ => [-lf[0] * 0.4, -lf[1] * 0.4, 0.0],
                };
            }
        }
        if y == "Folly" && prep == "near" {
            v = [0.0, 0.5, 0.0];
        }
        let r3 = |x: f64| (x * 1000.0).round() / 1000.0;
        self.place.insert(x.to_string(), [r3(a[0] + v[0]), r3(a[1] + v[1]), r3(a[2] + v[2])]);
        if self.is_known(y) && !self.known.iter().any(|k| k == x) {
            self.known.push(x.to_string());
            let rels = self.relations.clone();
            for r in rels {
                if r[2] == x && !self.known.contains(&r[0]) {
                    self.place_relation(&r[0], &r[1], x);
                }
            }
        }
    }

    fn read_facing(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        if let Some(q) = Regex::new(r"^Which way does ([A-Z][a-z]+) face\?$").unwrap().captures(text) {
            out.push(format!("  ask {}: which way", &q[1]));
            return true;
        }
        let Some(m) = Regex::new(r"^([A-Z][a-z]+|I) (?:faces|is facing|face|am facing) (?:the |a |an )?([a-z]+)\.?$").unwrap().captures(text) else { return false };
        let p = if &m[1] == "I" { self.speaker.clone() } else { m[1].to_string() };
        let t = &m[2];
        let t = if t == "me" { self.speaker.clone() } else if t == "you" || t == "folly" { "Folly".to_string() } else { self.pname(&self.stem(t)) };
        if p.is_empty() || t.is_empty() {
            return false;
        }
        self.heading.insert(p.clone(), t.clone());
        out.push(format!("  {p} faces {}", if t != "Folly" { t.clone() } else { "me".into() }));
        let waits: Vec<[String; 3]> = self.facing_wait.iter().filter(|w| w[2] == p).cloned().collect();
        for w in waits {
            self.facing_wait.retain(|x| *x != w);
            self.place_relation(&w[0], &w[1], &w[2]);
            if self.is_known(&w[0]) {
                out.push(format!("  now I can place the {}: {} of {} (for me: {})", w[0], w[1].replace(" of", ""), w[2], self.side_of(&w[0], "Folly").unwrap_or("None")));
            }
        }
        true
    }

    fn ask_view(&self, text: &str, out: &mut Vec<String>) -> bool {
        let Some(m) = Regex::new(r"^Is (?:the |a |an )?([a-z]+) (?:on|to) (my|your|[A-Z][a-z]+'s) (left|right)\?$").unwrap().captures(text) else { return false };
        let x = self.pname(&self.stem(&m[1]));
        let owner = if &m[2] == "my" { self.speaker.clone() } else if &m[2] == "your" { "Folly".to_string() } else { m[2][..m[2].len() - 2].to_string() };
        let side = if owner.is_empty() { None } else { self.side_of(&x, &owner) };
        let label = if owner == "Folly" { "my".to_string() } else { format!("{owner}'s") };
        let Some(side) = side else {
            out.push(format!("  I do not know: the {x}, or which way {} faces", if owner.is_empty() { "she" } else { &owner }));
            return true;
        };
        let wh = match side {
            "left" => format!("on {label} left"),
            "right" => format!("on {label} right"),
            "front" => if owner != "Folly" { format!("in front of {owner}") } else { "in front of me".into() },
            _ => if owner != "Folly" { format!("behind {owner}") } else { "behind me".into() },
        };
        out.push(format!("  {}: the {x} is {wh}", if side == &m[3] { "yes" } else { "no" }));
        true
    }

    fn ask_relation(&self, text: &str, out: &mut Vec<String>) -> bool {
        let re = Regex::new(&format!(r"^Is (?:the |a |an )?([A-Za-z]+) ({}) (?:the |a |an )?([A-Za-z]+)\?$", Self::PREP_RE)).unwrap();
        let Some(c) = re.captures(text.trim()) else { return false };
        let x = self.stem(&c[1].to_lowercase());
        let prep = c[2].to_string();
        let y = self.stem(&c[3].to_lowercase());
        if self.relations.contains(&[x.clone(), prep.clone(), y.clone()]) {
            out.push(format!("  yes: {x} {prep} {y}"));
        } else if let Some(ch) = self.derive(&x, &prep, &y) {
            out.push(format!("  yes: {x} {prep} {}", ch[1..].join(&format!(" {prep} "))));
        } else {
            let excl = ["on", "in", "under", "at"];
            let now: Vec<&[String; 3]> = self.relations.iter().filter(|r| r[0] == x && excl.contains(&r[1].as_str())).collect();
            if !now.is_empty() && excl.contains(&prep.as_str()) && !now.iter().any(|r| r[2] == y) {
                let (p0, b0) = (&now[0][1], &now[0][2]);
                let where_ = self.relations.iter().find(|r| &r[0] == b0 && excl.contains(&r[1].as_str()));
                let tail = where_.map(|w| format!(" ({b0} {} {})", w[1], w[2])).unwrap_or_default();
                out.push(format!("  no: {x} is {p0} {b0}{tail}"));
            } else {
                out.push(format!("  I do not know if {x} is {prep} {y}"));
            }
        }
        true
    }

    /// How a word is recognised as a thing, not by a list.
    fn things_in(&self, text: &str) -> Vec<String> {
        const THING_PREPS: [&str; 8] = ["in", "on", "at", "after", "before", "to", "from", "near"];
        const NOUN_SIGNS: [&str; 26] = ["the", "a", "an", "this", "that", "these", "those", "my", "your", "his", "her", "its",
            "our", "their", "some", "many", "several", "all", "both", "each", "every", "no", "any", "one", "two", "three"];
        const MORE_SIGNS: [&str; 7] = ["four", "five", "six", "seven", "eight", "nine", "ten"];
        let is_sign = |w: &str| NOUN_SIGNS.contains(&w) || MORE_SIGNS.contains(&w);
        let words = words_of(&text.to_lowercase());
        let mut found: Vec<String> = vec![];
        for (i, w) in words.iter().enumerate() {
            let Some(nxt) = words.get(i + 1) else { continue };
            let w = w.as_str();
            if THING_PREPS.contains(&w) && !self.not_thing.contains(nxt) && !["the", "a", "an"].contains(&nxt.as_str()) {
                if !(w == "to" || w == "from") || self.things.contains(nxt) {
                    let (mut head, mut j) = (nxt.clone(), i + 2);
                    while j < words.len() && j <= i + 3 && !THING_PREPS.contains(&words[j].as_str())
                        && !self.not_thing.contains(&words[j]) && !is_sign(&words[j])
                        && !(words[j].len() > 3 && (words[j].ends_with("ed") || words[j].ends_with("ly")))
                    {
                        head = words[j].clone();
                        j += 1;
                    }
                    found.push(head);
                }
            }
            if ["the", "a", "an", "my", "your"].contains(&w) {
                let (mut j, mut last) = (i + 1, None);
                while j < words.len() && j <= i + 3 && !THING_PREPS.contains(&words[j].as_str()) && !self.not_thing.contains(&words[j]) {
                    last = Some(words[j].clone());
                    j += 1;
                }
                if let Some(l) = last {
                    found.push(l);
                }
            }
            if ["give", "take", "have", "see", "hold"].contains(&w) {
                let mut cand = nxt.clone();
                if ["you", "me", "him", "her"].contains(&cand.as_str()) && i + 2 < words.len() {
                    cand = words[i + 2].clone();
                }
                if !self.tb.basic.contains(&cand) {
                    found.push(cand);
                }
            }
        }
        found.into_iter()
            .filter(|w| !self.not_thing.contains(w) && !is_sign(w) && !self.not_thing.contains(&self.stem(w)))
            .map(|w| self.stem(&w))
            .collect()
    }

    fn wonder_about(&mut self, text: &str, unknown: &[String], out: &mut Vec<String>) {
        let low = text.to_lowercase();
        let low = low.trim_end_matches(|c| ".!? ".contains(c));
        for (verb, kind) in self.frames.clone() {
            let re = Regex::new(&format!(r"\b{} ((?:the |a |an |my |your )?[a-z]+(?: [a-z]+)?)", regex::escape(&verb))).unwrap();
            for m in re.captures_iter(low) {
                let mut np: Vec<&str> = m[1].split(' ').collect();
                while !np.is_empty() && ["the", "a", "an", "my", "your"].contains(&np[0]) {
                    np.remove(0);
                }
                for stop in ["and", "with", "in", "on", "at", "to", "of", "for"] {
                    if let Some(pos) = np.iter().position(|w| *w == stop) {
                        np.truncate(pos);
                    }
                }
                let Some(last) = np.last() else { continue };
                let head = self.stem(last);
                if unknown.contains(&head) && !self.dictionary.contains_key(&head) {
                    match self.wonders.iter_mut().find(|w| w.0 == head) {
                        Some(w) => w.2 += 1,
                        None => {
                            out.push(format!("  wonder: {head} is maybe {kind}"));
                            self.wonders.push((head.clone(), kind.clone(), 1));
                        }
                    }
                }
            }
        }
    }

    fn clause(text: &str) -> String {
        let t = text.trim().to_lowercase();
        let t = t.trim_end_matches(|c| ".!?,".contains(c)).to_string();
        let t = Regex::new(r"^(?:then|next|first),? ").unwrap().replace(&t, "").into_owned();
        let t = Regex::new(r"\b(yesterday|today|tomorrow)\b,? ?").unwrap().replace_all(&t, "").into_owned();
        let t = t.trim_matches(|c| c == ' ' || c == ',').to_string();
        Regex::new(r" +").unwrap().replace_all(&t, " ").into_owned()
    }

    fn day_of(&self, text: &str) -> i64 {
        let low = text.to_lowercase();
        for (w, d) in [("yesterday", -1), ("today", 0), ("tomorrow", 1)] {
            if Regex::new(&format!(r"\b{w}\b")).unwrap().is_match(&low) {
                return self.day as i64 + d;
            }
        }
        self.day as i64
    }

    fn event(&mut self, text: &str, day: Option<i64>) -> Option<String> {
        let key = Self::clause(text);
        if key.is_empty() {
            return None;
        }
        let day = day.unwrap_or_else(|| self.day_of(text));
        if !self.timeline.iter().any(|e| e.0 == key && e.1 == day) {
            self.timeline.push((key.clone(), day));
        }
        Some(key)
    }

    /// then / after / before in a sentence. They are told, so they are kept.
    fn order_in(&mut self, text: &str, out: &mut Vec<String>) {
        let t = text.trim().to_lowercase();
        let t = t.trim_end_matches(|c| ".!?".contains(c)).to_string();
        let mut pair: Option<(String, String)> = None;
        if let Some(c) = Regex::new(r"^(?:then|next),? (.+)$").unwrap().captures(&t) {
            if let Some(le) = &self.last_event {
                pair = Some((le.clone(), c[1].to_string()));
            }
        }
        let pats: [(&str, bool); 5] = [(r"^(.+), then (.+)$", false), (r"^after (.+?), (.+)$", false), (r"^before (.+?), (.+)$", true),
            (r"^(.+?) after (.+)$", true), (r"^(.+?) before (.+)$", false)];
        for (pat, swap) in pats {
            if let Some(c) = Regex::new(pat).unwrap().captures(&t) {
                if c[1].split_whitespace().count() >= 2 && c[2].split_whitespace().count() >= 2 {
                    pair = Some(if swap { (c[2].to_string(), c[1].to_string()) } else { (c[1].to_string(), c[2].to_string()) });
                    break;
                }
            }
        }
        let Some((pa, pb)) = pair else {
            self.last_event = self.event(text, None);
            return;
        };
        let d = self.day_of(text);
        let a = self.event(&pa, Some(d));
        let b = self.event(&pb, Some(d));
        self.last_event = b.clone();
        if let (Some(a), Some(b)) = (a, b) {
            if a != b && !self.before.contains(&(a.clone(), b.clone())) {
                out.push(format!("  order: {a} before {b}"));
                self.before.push((a, b));
            }
        }
    }

    /// What is ported of read_line: sleep, feeling, first time. The rest is not read yet.
    fn room_facts(&self) -> Vec<(String, String)> {
        let mut f = vec![];
        for r in &self.relations {
            f.push((format!("rel|{}|{}|{}", r[0], r[1], r[2]), "1".to_string()));
        }
        for (x, ks) in &self.props {
            for (k, d) in ks {
                f.push((format!("prop|{x}|{k}"), format!("{:?}{:?}", d.value, d.cands)));
            }
        }
        for (t, ws) in &self.counts {
            for (w, n) in ws {
                f.push((format!("count|{t}|{w}"), n.to_string()));
            }
        }
        if let Some(h) = &self.here {
            f.push(("here".to_string(), h.clone()));
        }
        f
    }

    fn renew_facts(&mut self, text: &str) {
        let low = text.to_lowercase();
        let mut words: BTreeSet<String> = Regex::new(r"[a-z]+").unwrap().find_iter(&low).map(|m| m.as_str().to_string()).collect();
        let more: Vec<String> = words.iter().map(|w| self.thing_word(w)).collect();
        words.extend(more);
        let asked = text.trim().ends_with('?');
        let facts = self.room_facts();
        for (key, val) in &facts {
            let parts: Vec<&str> = key.split('|').collect();
            let mentioned = match parts[0] {
                "rel" => (words.contains(parts[1]) && words.contains(parts[3])) || (asked && (words.contains(parts[1]) || words.contains(parts[3]))),
                "prop" | "count" => words.contains(parts[1]),
                _ => words.contains(val.as_str()),
            };
            let stale_val = self.told.get(key).map_or(true, |t| &t.1 != val);
            if stale_val || mentioned {
                if !self.told.contains_key(key) {
                    self.seq_n += 1;
                    self.told_seq.insert(key.clone(), self.seq_n);
                }
                self.told.insert(key.clone(), (self.day, val.clone()));
            }
        }
        let keys: BTreeSet<&String> = facts.iter().map(|f| &f.0).collect();
        self.told.retain(|k, _| keys.contains(k));
    }

    fn stale(&self, key: &str) -> String {
        match self.told.get(key) {
            Some(t) if self.day - t.0 >= 3 => format!(" (I was told {} days ago)", self.day - t.0),
            _ => String::new(),
        }
    }

    fn forget_old_facts(&mut self) -> Vec<String> {
        let mut gone = vec![];
        let mut old: Vec<String> = self.told.iter().filter(|(_, t)| self.day - t.0 >= 8).map(|(k, _)| k.clone()).collect();
        old.sort_by_key(|k| self.told_seq.get(k).copied().unwrap_or(0));
        for key in old {
            let parts: Vec<String> = key.split('|').map(|x| x.to_string()).collect();
            match parts[0].as_str() {
                "rel" => {
                    self.relations.retain(|r| r[0] != parts[1] || r[1] != parts[2] || r[2] != parts[3]);
                    gone.push(format!("{} {} {}", parts[1], parts[2], parts[3]));
                }
                "prop" => {
                    if let Some(p) = self.props.iter_mut().find(|p| p.0 == parts[1]) {
                        p.1.retain(|k| k.0 != parts[2]);
                    }
                    gone.push(format!("{} {}", parts[1], parts[2]));
                }
                "count" => {
                    if let Some(c) = self.counts.iter_mut().find(|c| c.0 == parts[1]) {
                        c.1.retain(|k| k.0 != parts[2]);
                    }
                    gone.push(format!("how many {} on {}", parts[1], parts[2]));
                }
                _ => {
                    self.here = None;
                    gone.push("where we are".to_string());
                }
            }
            self.told.remove(&key);
        }
        gone
    }

    const NUM_NAME: [&'static str; 11] = ["zero","one","two","three","four","five","six","seven","eight","nine","ten"];

    fn inst_say(n: usize) -> String {
        Self::NUM_NAME[n].replace("two", "second").replace("three", "third")
    }

    fn pretty_inst(&self, line: &str) -> String {
        let mut line = line.to_string();
        for (pair, one) in &self.compounds {
            if *one == Some(true) {
                line = line.replace(&pair.replace(' ', ""), pair);
            }
        }
        for (room, say) in &self.home.say {
            if !say.contains(room.as_str()) {
                line = Regex::new(&format!(r"\b(?:the )?{room}\b")).unwrap().replace_all(&line, say.as_str()).into_owned();
            } else {
                line = Regex::new(&format!(r"\b(in|at|to|near|from|of|through) {room}\b")).unwrap().replace_all(&line, format!("$1 {say}").as_str()).into_owned();
            }
        }
        for (key, thing, n) in &self.instances {
            line = Regex::new(&format!(r"\bthe {key}\b")).unwrap().replace_all(&line, format!("the {} {thing}", Self::inst_say(*n))).into_owned();
            line = Regex::new(&format!(r"\b{key}\b")).unwrap().replace_all(&line, format!("{} {thing}", Self::inst_say(*n))).into_owned();
        }
        line
    }

    fn name_instances(&mut self, text: &str) -> String {
        let re = Regex::new(r"(?i)\b(one|another|a second|the second|the other|the first) ([a-z]+)\b").unwrap();
        let mut res = String::new();
        let mut last = 0;
        for c in re.captures_iter(text) {
            let m0 = c.get(0).unwrap();
            res.push_str(&text[last..m0.start()]);
            last = m0.end();
            let word = c[1].to_lowercase();
            let thing = self.thing_word(&c[2]);
            let mine: Vec<String> = self.instances.iter().filter(|i| i.1 == thing).map(|i| i.0.clone()).collect();
            let rep: String = if word == "one" {
                let total: i64 = self.counts.iter().filter(|x| x.0 == thing).flat_map(|x| x.1.iter()).map(|k| k.1).sum();
                if total < 2 {
                    m0.as_str().to_string()
                } else if self.ones.get(&thing).copied().unwrap_or(0) == 0 {
                    self.ones.insert(thing.clone(), 1);
                    thing.clone()
                } else {
                    let n = mine.len() + 2;
                    if n - 1 >= self.ones[&thing] + mine.len() && n <= 9 {
                        let key = format!("{thing}{}", Self::NUM_NAME[n.min(10)]);
                        self.instances.push((key.clone(), thing.clone(), n));
                        *self.ones.get_mut(&thing).unwrap() += 1;
                        key
                    } else {
                        m0.as_str().to_string()
                    }
                }
            } else if word == "another" || word == "a second" {
                let n = mine.len() + 2;
                let key = format!("{thing}{}", Self::NUM_NAME[n.min(10)]);
                self.instances.push((key.clone(), thing.clone(), n));
                key
            } else if (word == "the second" || word == "the other") && !mine.is_empty() {
                let mut m = mine.clone();
                m.sort();
                m[0].clone()
            } else if word == "the first" && !mine.is_empty() {
                thing.clone()
            } else {
                m0.as_str().to_string()
            };
            res.push_str(&rep);
        }
        res.push_str(&text[last..]);
        res
    }

    fn describe_one(&self, key: &str) -> String {
        if let Some(p) = self.props.iter().find(|p| p.0 == key) {
            for (_, d) in &p.1 {
                if let Some(v) = &d.value {
                    return format!("the {v} one");
                }
            }
        }
        let n = self.instances.iter().find(|i| i.0 == key).map_or(1, |i| i.2);
        if n == 1 { "the first one".into() } else { "the second one".into() }
    }

    fn change_prep(p: &str) -> String {
        match p { "to" => "at", "onto" => "on", "into" => "in", o => o }.to_string()
    }

    fn move_thing(&mut self, x: &str, prep: &str, dest: &str, out: &mut Vec<String>) {
        self.held_loc.retain(|h| h.0 != x);
        let new = [x.to_string(), prep.to_string(), dest.to_string()];
        let old: Vec<[String; 3]> = self.relations.iter().filter(|r| r[0] == x && **r != new).cloned().collect();
        self.relations.retain(|r| r[0] != x);
        self.relations.push(new);
        self.things.insert(x.to_string());
        self.place_relation(x, prep, dest);
        let had = old.iter().map(|r| format!("{} {}", r[1], r[2])).collect::<Vec<_>>().join(", ");
        let props: Vec<String> = self.props.iter().find(|p| p.0 == x).map(|p| p.1.iter().filter_map(|k| k.1.value.clone()).collect()).unwrap_or_default();
        let tail = if props.is_empty() { format!(" It is still the {x}.") } else { format!(" It is still the {x} ({}).", props.join(", ")) };
        out.push(if old.is_empty() { format!("  moved: the {x} is now {prep} {dest}.{tail}") } else { format!("  moved: the {x} was {had}, now {prep} {dest}.{tail}") });
        let inside: Vec<String> = self.relations.iter().filter(|r| r[2] == x && r[1] == "in").map(|r| r[0].clone()).collect();
        if !inside.is_empty() {
            out.push(format!("  with it: {}", inside.iter().map(|t| format!("the {t} (in the {x})")).collect::<Vec<_>>().join(", ")));
        }
    }

    const RULE_RE: &'static str = r"(?i)^(?:When|If|Whenever) (.+?), (put|ask|do|say|take|bring|go|come|stay|wear|open|close|call|use|turn|wash|wait) (.+)$";

    fn is_rule_text(x: &str) -> bool {
        Regex::new(Self::RULE_RE).unwrap().is_match(x.trim().trim_end_matches('.'))
    }

    fn negate_clause(&self, c: &str) -> String {
        let c = c.trim();
        if Regex::new(r"\b(is|are|am) ").unwrap().is_match(c) {
            return Regex::new(r"\b(is|are|am) ").unwrap().replace(c, "$1 not ").into_owned();
        }
        let w: Vec<&str> = c.split(' ').collect();
        if w.len() >= 2 {
            let last = w[w.len() - 1];
            let mut base = self.stem(&last.to_lowercase());
            if base == last.to_lowercase() && last.ends_with('s') {
                base = last[..last.len() - 1].to_string();
            }
            return format!("{} does not {base}", w[..w.len() - 1].join(" "));
        }
        c.to_string()
    }

    fn unless_to_if(&self, text: &str) -> String {
        let re = Regex::new(r"\b[Uu]nless ([^,]+), ").unwrap();
        let mut o = String::new();
        let mut last = 0;
        for c in re.captures_iter(text) {
            let m0 = c.get(0).unwrap();
            o.push_str(&text[last..m0.start()]);
            o.push_str(&format!("If {}, ", self.negate_clause(&c[1])));
            last = m0.end();
        }
        o.push_str(&text[last..]);
        o
    }

    fn cond_state(&self, cond: &str) -> Vec<(bool, String, String, String, String, bool)> {
        // (is_prop, a, b, c, d, neg): prop: x kind v ""; rel: x prep y ""
        let low = cond.to_lowercase();
        let mut items = vec![];
        for (x, kind, v, neg) in self.props_in(&low) {
            items.push((true, x, kind, v, String::new(), neg));
        }
        let neg = Regex::new(r"\b(?:is|are) not\b").unwrap().is_match(&low);
        for r in self.relations_in(&low, "") {
            items.push((false, r[0].clone(), r[1].clone(), r[2].clone(), String::new(), neg));
        }
        items
    }

    fn cond_holds(&self, items: &[(bool, String, String, String, String, bool)]) -> bool {
        for it in items {
            if it.0 {
                let cur = self.props.iter().find(|p| p.0 == it.1).and_then(|p| p.1.iter().find(|k| k.0 == it.2)).and_then(|k| k.1.value.clone());
                if it.5 && !(cur.is_some() && cur.as_deref() != Some(&it.3)) {
                    return false;
                }
                if !it.5 && cur.as_deref() != Some(&it.3) {
                    return false;
                }
            } else {
                let here = self.relations.contains(&[it.1.clone(), it.2.clone(), it.3.clone()]);
                if here == it.5 {
                    return false;
                }
            }
        }
        !items.is_empty()
    }

    fn cond_now(&mut self, idx: Option<usize>, when: &str, text: Option<&str>) -> (bool, Vec<(bool, String, String, String, String, bool)>) {
        let mut seen: Vec<String> = idx.map(|i| self.rules[i].seen.clone()).unwrap_or_default();
        let mut held = vec![];
        let mut ok_any = false;
        let alts: Vec<Vec<String>> = when.split(" or ").filter(|a| !a.trim().is_empty())
            .map(|alt| alt.split(" and ").map(|a| a.trim().to_string()).filter(|a| !a.is_empty()).collect()).collect();
        for alt in alts {
            let mut ok = true;
            let mut here = vec![];
            for atom in &alt {
                let items = self.cond_state(atom);
                if !items.is_empty() {
                    if !self.cond_holds(&items) {
                        ok = false;
                    }
                    here.extend(items);
                } else {
                    let want = self.content(atom);
                    if let Some(t) = text {
                        if !want.is_empty() && want.is_subset(&self.content(t)) && !seen.contains(atom) {
                            seen.push(atom.clone());
                        }
                    }
                    if !seen.contains(atom) {
                        ok = false;
                    }
                }
            }
            if ok {
                ok_any = true;
                held = here;
                break;
            }
        }
        if let Some(i) = idx {
            self.rules[i].seen = seen;
        }
        (ok_any, held)
    }

    fn read_rule(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        let t = text.trim().trim_end_matches('.');
        let Some(m) = Regex::new(Self::RULE_RE).unwrap().captures(t) else { return false };
        let cond = Self::clause(&m[1]);
        let mut kind = m[2].to_lowercase();
        let mut arg = m[3].trim().to_string();
        if !["put", "ask", "do", "say"].contains(&kind.as_str()) {
            arg = format!("{kind} {arg}");
            kind = "told".to_string();
        }
        if let Some(r) = self.rules.iter_mut().find(|r| r.when == cond && r.kind == kind && r.arg == arg) {
            r.w = 1.0;
            return true;
        }
        let (now, items) = self.cond_now(None, &cond, None);
        self.rules.push(Rule { when: cond.clone(), kind: kind.clone(), arg: arg.clone(), w: 1.0, state: now, seen: vec![] });
        out.push(format!("  rule: when {cond}: {kind} {arg}"));
        if now {
            let i = self.rules.len() - 1;
            self.fire(i, &items, out);
        }
        true
    }

    fn fire(&mut self, i: usize, items: &[(bool, String, String, String, String, bool)], out: &mut Vec<String>) {
        self.rules[i].w = 1.0;
        let (kind, arg, because) = (self.rules[i].kind.clone(), self.rules[i].arg.clone(), self.rules[i].when.clone());
        if kind == "told" {
            out.push(format!("  you told me: when {because}, {arg}"));
            return;
        }
        let subject = items.first().map(|it| it.1.clone());
        let did;
        if kind == "put" {
            let Some(m) = Regex::new(r"^(?:the |my )?([a-z]+) (on|in|under|by|to|onto|into) (?:the |a |an )?([a-z]+)$").unwrap().captures(&arg) else {
                out.push(format!("  rule: I do not know how to put: {arg}"));
                return;
            };
            let x = if &m[1] == "it" { subject.unwrap_or_default() } else { self.thing_word(&m[1]) };
            if x.is_empty() {
                out.push(format!("  rule: I do not know what it is: {arg}"));
                return;
            }
            out.push(format!("  rule fires: {because}, so I put the {x} {} the {}", &m[2], &m[3]));
            let dest = self.pname(&self.stem(&m[3]));
            self.move_thing(&x, &Self::change_prep(&m[2]), &dest, out);
            did = format!("folly put the {x} {} the {}", &m[2], &m[3]);
        } else if kind == "ask" {
            let q: String = arg.chars().next().unwrap().to_uppercase().collect::<String>() + &arg[1..];
            out.push(format!("  rule fires: {because}, so I ask"));
            out.push(format!("Folly: {q}?"));
            did = format!("folly ask {arg}");
        } else if kind == "say" {
            out.push(format!("  rule fires: {because}, so I say"));
            out.push(format!("Folly: {}.", arg.chars().next().unwrap().to_uppercase().collect::<String>() + &arg[1..]));
            did = format!("folly say {arg}");
        } else {
            out.push(format!("  rule fires: {because}, so I do: {arg}"));
            did = format!("folly do {arg}");
        }
        self.acts.push((did.clone(), because.clone()));
        self.causes.push((because, did));
    }

    fn run_rules(&mut self, text: &str, out: &mut Vec<String>) {
        for i in 0..self.rules.len() {
            let when = self.rules[i].when.clone();
            let (mut now, items) = self.cond_now(Some(i), &when, Some(text));
            if now && !self.rules[i].state {
                self.fire(i, &items, out);
                if !self.rules[i].seen.is_empty() {
                    self.rules[i].seen.clear();
                    now = self.cond_now(None, &when, None).0;
                }
            }
            self.rules[i].state = now;
        }
    }

    fn ask_rules(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        if let Some(m) = Regex::new(r"^(?:Please )?[Ff]orget the rules?(?: about (?:the )?([a-z ]+?))?\.?$").unwrap().captures(text) {
            let about = m.get(1).map(|x| x.as_str().to_string());
            let mut keep = vec![];
            let mut dropped = 0;
            for r in std::mem::take(&mut self.rules) {
                let hay = format!("{} {}", r.when, r.arg).to_lowercase();
                let drop = match &about {
                    None => true,
                    Some(a) => a.split(' ').all(|w| hay.contains(&self.stem(w)) || hay.contains(w)),
                };
                if drop { dropped += 1; } else { keep.push(r); }
            }
            self.rules = keep;
            out.push(if dropped > 0 {
                format!("  forgot {dropped} rule{}{}", if dropped == 1 { "" } else { "s" }, about.map_or(String::new(), |a| format!(" about {a}")))
            } else {
                format!("  I have no rule about {}", about.unwrap_or("that".into()))
            });
            return true;
        }
        if text == "What rules do you have?" {
            out.push(if self.rules.is_empty() { "  I have no rules".into() } else { format!("  {}", self.rules.iter().map(|r| format!("when {}: {} {}", r.when, r.kind, r.arg)).collect::<Vec<_>>().join("; ")) });
            return true;
        }
        if text == "What did you do?" {
            out.push(if self.acts.is_empty() { "  I did nothing".into() } else { format!("  {}", self.acts.iter().map(|a| format!("{} (because {})", a.0, a.1)).collect::<Vec<_>>().join("; ")) });
            return true;
        }
        false
    }

    fn read_change(&mut self, text: &str, out: &mut Vec<String>) -> bool {
        let t = text.trim().trim_end_matches('.');
        if let Some(c) = Regex::new(r"^(?:I|[A-Z][a-z]+) (?:move|moves|moved|carry|carries|carried|put|puts) (?:the |my )([a-z]+) (to|onto|into|on|in|under|by) (?:the |a |an )?([a-z]+)$").unwrap().captures(t) {
            let x = self.thing_word(&c[1]);
            let prep = Self::change_prep(&c[2]);
            let dest = self.pname(&self.stem(&c[3]));
            self.move_thing(&x, &prep, &dest, out);
            return true;
        }
        let adj = self.adj_re();
        if let Some(c) = Regex::new(&format!(r"^(?:I|[A-Z][a-z]+) (?:paint|paints|painted|color|colors) (?:the |my )?([a-z]+) ({adj})$")).unwrap().captures(t) {
            let v = c[2].to_lowercase();
            if self.value_of(&v).as_deref() == Some("color") {
                let x = self.thing_word(&c[1]);
                if !self.props.iter().any(|p| p.0 == x) {
                    self.props.push((x.clone(), vec![]));
                }
                let old = self.prop_slot(&x, "color").and_then(|d| d.value.clone());
                match old {
                    Some(w) if w != v => {
                        let d = self.prop_slot(&x, "color").unwrap();
                        d.value = Some(v.clone());
                        d.cands = vec![v.clone()];
                        d.asked = false;
                        out.push(format!("  painted: the {x} was {w}, now {v}. It is still the {x}."));
                    }
                    _ => {
                        let slots = &mut self.props.iter_mut().find(|p| p.0 == x).unwrap().1;
                        let nd = PropD { value: Some(v.clone()), cands: vec![v.clone()], asked: false };
                        match slots.iter_mut().find(|k| k.0 == "color") {
                            Some(k) => k.1 = nd,
                            None => slots.push(("color".to_string(), nd)),
                        }
                        out.push(format!("  painted: the {x} is {v}"));
                    }
                }
                self.things.insert(x);
                return true;
            }
        }
        false
    }

    fn read_line(&mut self, name: &str, text: &str, out: &mut Vec<String>) {
        if name != "Folly" {
            self.last_talker = name.to_string();
        }
        let start = out.len();
        self.read_line_inner(name, text, out);
        if !self.is_luna {
            for i in start..out.len() {
                out[i] = self.pretty_inst(&out[i].clone());
            }
        }
        let t = same_words(&self.tb, &expand_short(text));
        self.renew_facts(&t);
    }

    const TAG_SAY: [(&'static str, &'static str); 7] = [("tagsecret", "[a secret key]"), ("tagemail", "[an email address]"), ("tagcard", "[a card number]"), ("tagid", "[an ID number]"), ("tagphone", "[one's phone number]"), ("tagpostal", "[a postal code]"), ("tagpassword", "[a password]")];

    fn tag_rules() -> Vec<(String, String, String)> {
        let mut v = vec![];
        for l in std::fs::read_to_string("../lang/tags.txt").unwrap_or_default().lines() {
            if l.trim_start().starts_with('#') || !l.contains('|') {
                continue;
            }
            let p: Vec<&str> = l.splitn(3, '|').map(|x| x.trim()).collect();
            if p.len() == 3 {
                v.push((p[0].to_string(), p[1].to_string(), p[2].to_string()));
            }
        }
        v
    }

    fn tag_secrets(text: &str) -> (String, Vec<String>) {
        let mut text = text.to_string();
        let mut kinds = vec![];
        for (kind, _, pat) in Self::tag_rules() {
            let Ok(re) = fancy_regex::Regex::new(&pat) else { continue };
            let word = format!("tag{kind}");
            let mut replaced = String::new();
            let mut last = 0;
            for m in re.find_iter(&text).flatten() {
                replaced.push_str(&text[last..m.start()]);
                replaced.push_str(&word);
                last = m.end();
                kinds.push(kind.clone());
            }
            replaced.push_str(&text[last..]);
            text = replaced;
        }
        (text, kinds)
    }

    fn ask_tag(&self, t: &str, out: &mut Vec<String>) -> bool {
        if let Some(m) = Regex::new(r"^What is (my|your|[A-Z][a-z]+'s) ([a-z]+(?: [a-z]+)?)\?$").unwrap().captures(t) {
            let owner = match &m[1] { "my" => self.last_talker.clone(), "your" => "you".to_string(), o => o[..o.len() - 2].to_string() };
            for tt in &self.told_tag {
                if tt.1 == m[2] && tt.0 == owner {
                    let say = Self::TAG_SAY.iter().find(|x| x.0 == tt.2).map_or("", |x| x.1);
                    out.push(format!("  It is {say}. I never saw it: the security system has it."));
                    return true;
                }
            }
        }
        false
    }

    fn fillers() -> (Vec<String>, Vec<String>, Vec<String>) {
        let (mut f, mut m, mut p) = (vec![], vec![], vec![]);
        for l in std::fs::read_to_string("../lang/fillers.txt").unwrap_or_default().lines() {
            let l = l.split('#').next().unwrap().trim();
            if let Some((k, v)) = l.split_once(':') {
                let v = v.trim();
                match k.trim() {
                    "filler" => f = v.split_whitespace().map(String::from).collect(),
                    "marker" => m = v.split_whitespace().map(String::from).collect(),
                    "phrase" => p = v.split('|').map(|x| x.trim().to_string()).filter(|x| !x.is_empty()).collect(),
                    _ => {}
                }
            }
        }
        (f, m, p)
    }

    fn strip_fillers(text: &str) -> (String, Vec<String>) {
        let (fl, mk, ph) = Self::fillers();
        let alt = |v: &Vec<String>| v.iter().map(|x| regex::escape(x)).collect::<Vec<_>>().join("|");
        let (f, m, p) = (alt(&fl), alt(&mk), alt(&ph));
        let mut found = vec![];
        let mut out = vec![];
        let split = fancy_regex::Regex::new(r"(?<=[.!?])\s+").unwrap();
        let parts: Vec<String> = {
            let mut v = vec![];
            let mut last = 0;
            for mm in split.find_iter(text).flatten() {
                v.push(text[last..mm.start()].to_string());
                last = mm.end();
            }
            v.push(text[last..].to_string());
            v
        };
        for part in parts {
            let mut cur = part.clone();
            loop {
                let mm = if !m.is_empty() { Regex::new(&format!(r"(?i)^({m}),\s+")).unwrap().captures(&cur).map(|c| (c[1].to_lowercase(), c.get(0).unwrap().end())) } else { None };
                let mm = mm.or_else(|| if !p.is_empty() { Regex::new(&format!(r"(?i)^({p}),\s+")).unwrap().captures(&cur).map(|c| (c[1].to_lowercase(), c.get(0).unwrap().end())) } else { None });
                let Some((w, end)) = mm else { break };
                found.push(w);
                cur = cur[end..].to_string();
            }
            if !f.is_empty() {
                let re = fancy_regex::Regex::new(&format!(r"(?i)(?:(?<=^)|(?<=\s))({f})(?:\.\.\.|,|\s)\s*")).unwrap();
                let mut o = String::new();
                let mut last = 0;
                for c in re.captures_iter(&cur).flatten() {
                    let m0 = c.get(0).unwrap();
                    o.push_str(&cur[last..m0.start()]);
                    last = m0.end();
                    found.push(c.get(1).unwrap().as_str().to_lowercase());
                }
                o.push_str(&cur[last..]);
                cur = o;
            }
            if !p.is_empty() {
                let re = Regex::new(&format!(r"(?i),\s*({p}),\s*")).unwrap();
                let mut o = String::new();
                let mut last = 0;
                for c in re.captures_iter(&cur) {
                    let m0 = c.get(0).unwrap();
                    o.push_str(&cur[last..m0.start()]);
                    o.push_str(", ");
                    last = m0.end();
                    found.push(c[1].to_lowercase());
                }
                o.push_str(&cur[last..]);
                cur = o;
            }
            let mut cur = cur.trim().to_string();
            if let (Some(c0), Some(p0)) = (cur.chars().next(), part.chars().next()) {
                if c0.is_lowercase() && p0.is_uppercase() {
                    let up: String = c0.to_uppercase().collect();
                    cur = up + &cur[c0.len_utf8()..];
                }
            }
            if cur.chars().any(|c| c.is_ascii_alphabetic()) {
                out.push(cur);
            }
        }
        (out.join(" "), found)
    }

    fn snapshot(&self) -> Foliage {
        let mut c = self.clone();
        c.undo = None;
        c
    }

    fn split_keep(text: &str) -> Vec<String> {
        let mut parts = vec![];
        let mut cur = String::new();
        let cs: Vec<char> = text.chars().collect();
        let mut i = 0;
        while i < cs.len() {
            cur.push(cs[i]);
            if ".!?".contains(cs[i]) && i + 1 < cs.len() && cs[i + 1] == ' ' {
                while i + 1 < cs.len() && cs[i + 1] == ' ' {
                    i += 1;
                }
                parts.push(std::mem::take(&mut cur));
            }
            i += 1;
        }
        parts.push(cur);
        parts
    }

    fn resolve_it(&mut self, text: &str, out: &mut Vec<String>) -> String {
        let adj = self.adj_re();
        let weather_re = Regex::new(&format!(r"(?i)\bit (?:is )?(?:not )?(?:{})\b", Self::WEATHER.join("|"))).unwrap();
        let mut notes: Vec<String> = vec![];
        let focus = self.focus.first().cloned();
        let mut res = vec![];
        for part in Self::split_keep(text) {
            if Self::is_rule_text(&part) {
                res.push(part);
                continue;
            }
            let mut x = part.clone();
            {
                let nf = Regex::new(r"(?i)\b(this|that) (one|[a-z]+)\b").unwrap();
                let mut o = String::new();
                let mut last = 0;
                for c in nf.captures_iter(&x) {
                    let m0 = c.get(0).unwrap();
                    o.push_str(&x[last..m0.start()]);
                    last = m0.end();
                    let which = c[1].to_lowercase();
                    let noun = c[2].to_lowercase();
                    let mut pool: Vec<String>;
                    if noun == "one" {
                        pool = self.focus.iter().filter(|f| self.place.contains_key(*f)).cloned().collect();
                        pool.sort();
                        pool.dedup();
                    } else {
                        let thing = self.thing_word(&noun);
                        if !self.things.contains(&thing) && !self.instances.iter().any(|i| i.0 == thing) {
                            o.push_str(m0.as_str());
                            continue;
                        }
                        let mut keys = vec![thing.clone()];
                        let mut ik: Vec<String> = self.instances.iter().filter(|i| i.1 == thing).map(|i| i.0.clone()).collect();
                        ik.sort();
                        keys.extend(ik);
                        pool = keys.into_iter().filter(|k| self.place.contains_key(k)).collect();
                    }
                    if pool.is_empty() {
                        notes.push(format!("  {which} {noun}: I do not know which one"));
                        o.push_str(m0.as_str());
                        continue;
                    }
                    pool.sort_by(|a, b| self.radius(a).unwrap_or(9.0).partial_cmp(&self.radius(b).unwrap_or(9.0)).unwrap());
                    let pick = if which == "this" { pool[0].clone() } else { pool[pool.len() - 1].clone() };
                    notes.push(format!("  {which} {noun} = the {pick}"));
                    o.push_str(&pick);
                }
                o.push_str(&x[last..]);
                x = o;
            }
            let mut sub = |re: &Regex, x: &str, tail_re: bool, notes: &mut Vec<String>| -> String {
                let mut o = String::new();
                let mut last = 0;
                for c in re.captures_iter(x) {
                    let m0 = c.get(0).unwrap();
                    o.push_str(&x[last..m0.start()]);
                    last = m0.end();
                    let Some(f) = &focus else {
                        if !weather_re.is_match(text) {
                            notes.push("  it: I do not know what it is".into());
                        }
                        o.push_str(m0.as_str());
                        continue;
                    };
                    notes.push(format!("  it = the {f}"));
                    let pre = c.get(1).unwrap().as_str();
                    let the = if Regex::new(r"(?:move|moves|moved|put|puts|take|takes|paint|paints|carry|carries) $").unwrap().is_match(pre) { "the " } else { "" };
                    o.push_str(pre);
                    o.push_str(the);
                    o.push_str(f);
                    if tail_re {
                        if let Some(t) = c.get(2) {
                            o.push_str(t.as_str());
                        }
                    }
                }
                o.push_str(&x[last..]);
                o
            };
            let pats = [
                (format!(r"(^|, |and |then |\. )(?:It|it)( (?:is|are) (?:not )?(?:{adj}|on|in|at|under|by|near)\b)"), true),
                (r"((?:move|moves|moved|put|puts|take|takes|paint|paints|carry|carries) )it\b".to_string(), false),
                (format!(r"(\bIs )it( (?:{adj})\b)"), true),
                (r"((?:Where|What \w+) (?:is|are) )it\b".to_string(), false),
            ];
            for (pat, tail) in pats {
                let re = Regex::new(&pat).unwrap();
                x = sub(&re, &x, tail, &mut notes);
            }
            res.push(x);
        }
        out.extend(notes);
        res.join(" ")
    }

    fn read_line_inner(&mut self, name: &str, text: &str, out: &mut Vec<String>) {
        if let Some(m) = Regex::new(r"(?i)^No, (?:I mean |it is |it was )?(?:the |a |an )?([a-z]+)\.?$").unwrap().captures(text.trim()) {
            if let Some(u) = self.undo.take() {
                let y = self.stem(&m[1].to_lowercase());
                let (snap, uname, utext, taken) = *u;
                if snap.things.contains(&y) || self.things.contains(&y) {
                    let keep_instances = self.instances.clone();
                    let _ = keep_instances;
                    *self = snap;
                    self.undo = None;
                    self.focus.retain(|f| *f != y);
                    self.focus.insert(0, y.clone());
                    out.push(format!("  correction: it is the {y}, not the {taken}. I read the line again"));
                    self.read_line(&uname, &utext, out);
                    return;
                } else {
                    self.undo = Some(Box::new((snap, uname, utext, taken)));
                }
            }
        }
        let raw_text = text.to_string();
        let had_it = Regex::new(r"(?i)\bit\b").unwrap().is_match(text);
        if name != "Folly" && !text.trim().ends_with('?') {
            self.undo = None;
        }
        if let Some(pair) = self.pending_compound.take() {
            let t = text.trim().trim_end_matches(|c| c == '.' || c == '!').to_lowercase();
            if t == "yes" || t == "no" {
                let yes = t == "yes";
                if let Some(c) = self.compounds.iter_mut().find(|c| c.0 == pair) { c.1 = Some(yes); }
                if yes {
                    self.things.insert(pair.replace(' ', ""));
                }
                out.push(if yes { format!("  {pair} is one thing") } else { format!("  {pair} is two words") });
                return;
            }
        }
        if !self.raw_sentence {
            self.speaker = name.to_string();
            if self.ask_source(text, out) || self.read_usual(text, out) || (self.pending_doubt.is_some() && self.answer_doubt(text, out)) || (self.pending_forget.is_some() && self.answer_forget(name, text, out)) {
                return;
            }
            if self.clock_in(name, text, out) {
                return;
            }
            if self.asleep {
                if name == "Folly" && Regex::new(r"^(?:Where|How) are you\?$").unwrap().is_match(text.trim()) {
                    out.push(format!("  (asleep in {})", self.home.rname(&self.heart_room)));
                } else if name != "Luna" {
                    self.luna_hears(name, text, out);
                }
                return;
            }
            self.luna_listens(name, text);
            if name != "Folly" && !text.trim().ends_with('?') {
                self.feel_line(name, text);
            }
        }
        let snap0 = if had_it { Some(self.snapshot()) } else { None };
        let (stripped, let_go) = Self::strip_fillers(text);
        let text = &stripped;
        let text = &self.unless_to_if(text);
        let text = &self.room_names_in(text);
        let text = &Regex::new(r"(?i)\b(\d{1,2}) o'clock\b").unwrap().replace_all(text, "$1:00").to_string();
        let text = &self.vague_in(text, out);
        if !let_go.is_empty() {
            let mut d: Vec<String> = vec![];
            for w in let_go {
                if !d.contains(&w) {
                    d.push(w);
                }
            }
            out.push(format!("  filler: {} (not asked)", d.join(", ")));
        }
        if text.is_empty() {
            return;
        }
        let text = &same_words(&self.tb, &expand_short(text));
        let text = &self.compound_in(text, out);
        self.register_people(text);
        self.register_names(text);
        self.mark_names(text);
        let text = &self.name_instances(text);
        let n_out = out.len();
        let text = &self.resolve_it(text, out);
        let taken: Vec<String> = out[n_out..].iter().filter(|l| l.starts_with("  it = the ")).cloned().collect();
        if let (Some(t), Some(snap)) = (taken.first(), snap0) {
            self.undo = Some(Box::new((snap, name.to_string(), raw_text, t["  it = the ".len()..].to_string())));
        }
        if let Some(c) = Regex::new(r"^([A-Z][a-z]+) (?:(?:is|was|sits|stands) (?:in|at|on|under|near|by) the |(?:went|goes|walks|runs) (?:in)?to |is (?:taller|bigger|smaller|older|younger) than )").unwrap().captures(text) {
            let n = c[1].to_lowercase();
            if !self.tb.basic.contains(&n) && !self.not_name(&n) && n != "folly" && !self.placenames.contains(&n) && !self.persons.contains(&n) {
                self.persons.push(n);
            }
        }
        if let Some(c) = Regex::new(r"^([A-Z][a-z]+) (?:went|goes|walked|walks|ran|runs) (?:in)?to (?:the )?([a-z]+)(?: room)?\.?$").unwrap().captures(text) {
            let who_l = c[1].to_lowercase();
            let place = c[2].to_lowercase();
            let rooms = ["kitchen","living","bathroom","entrance","outside","house","school","park","store","garden","room"];
            if self.persons.contains(&who_l) && (self.placenames.contains(&place) || rooms.contains(&place.as_str())) {
                let who = self.pname(&who_l);
                self.relations.retain(|r| !(r[0] == who && ["on","in","under","at"].contains(&r[1].as_str())));
                self.relations.push([who.clone(), "in".into(), place.clone()]);
                out.push(format!("  {who} walks to {}", self.pretty_inst(&place)));
            }
        }
        let named: Vec<String> = {
            let mut v: Vec<String> = vec![];
            for m in Regex::new(r"\b[A-Z][a-z]+\b").unwrap().find_iter(text) {
                let w = m.as_str().to_string();
                if self.persons.contains(&w.to_lowercase()) && w != name && w != "Folly" && !v.contains(&w) {
                    v.push(w);
                }
            }
            v
        };
        if !text.trim().ends_with('?') {
            if !named.is_empty() {
                self.last_named = named;
                self.named_ago = 0;
            } else {
                self.named_ago += 1;
            }
        }
        let ship = self.focus.iter().find(|f| *f == "ship" || *f == "boat").cloned();
        let recent: Vec<String> = if ship.is_some() && self.named_ago > 1 { vec![] } else { self.last_named.clone() };
        let mut text_owned = text.to_string();
        if let Some(hm) = Regex::new(r"^Where is (he|she)\?$").unwrap().captures(text) {
            let who = hm[1].to_string();
            let mut cands = if who == "she" { recent.clone() } else { self.last_named.clone() };
            if who == "she" {
                if let Some(sh) = &ship {
                    cands.push(format!("the {sh}"));
                }
            }
            if cands.is_empty() {
                out.push(format!("  I do not know who {who} is"));
                return;
            }
            if cands.len() > 1 {
                out.push(format!("Folly: {}?", cands.join(" or ")));
                return;
            }
            out.push(format!("  {who} = {}", cands[0]));
            text_owned = format!("Where is {}?", cands[0]);
        } else if let (Some(sh), true) = (&ship, recent.is_empty()) {
            if Regex::new(r"^She (?:is|was) ").unwrap().is_match(text) {
                out.push(format!("  she = the {sh}"));
                text_owned = format!("The {sh}{}", &text[3..]);
            }
        }
        let text = text_owned.as_str();
        if self.pending_forget.is_some() && self.answer_forget(name, text, out) {
            return;
        }
        if name != "Folly" && !self.raw_sentence && !self.known.iter().any(|k| k == name) && !self.place.contains_key(name) {
            self.put(name, 1.0);
        }
        if name != "Folly" {
            self.last_talker = name.to_string();
        }
        if name != "Folly" && !self.raw_sentence && !self.talkers.iter().any(|t| t == name) {
            self.talkers.push(name.to_string());
        }
        if name != "Folly" && !self.raw_sentence && !self.persons.contains(&name.to_lowercase()) {
            self.persons.push(name.to_lowercase());
        }
        let world_s: String = split_sentences(text).into_iter().filter(|x| self.is_mind(x).is_none() && !Self::is_rule_text(x)).collect::<Vec<_>>().join(" ");
        let world = world_s.as_str();
        let about_here = Regex::new(r"^(?:(?:This|Here) is |(?:We|I) (?:am|are) (?:in|at) |Is this |.*\?$)").unwrap().is_match(text);
        if !about_here {
            for w in self.things_in(world) {
                if !self.persons.contains(&w) {
                    self.things.insert(w.clone());
                    self.come_near(&w);
                    self.seen_today.insert(w);
                }
            }
        }
        self.speaker = name.to_string();
        if name != "Folly" {
            self.last_person = name.to_string();
        }
        let t1 = text.trim();
        if Regex::new(r"^Is this (?:an? [a-z]+|[A-Z][a-z]+)\?$").unwrap().is_match(t1) && self.read_place_sentence(t1, out) {
            return;
        }
        if !(self.pending_forget.is_some() || Regex::new(r"^(?:Who told you|How do you know)|^When it is [a-z]+, it is usually").unwrap().is_match(text.trim())) {
            self.guess_place(text);
        }
        if self.ask_home(text, out) || self.ask_source(text, out) || self.read_usual(text, out) || (self.pending_doubt.is_some() && self.answer_doubt(text, out)) || self.ask_relation(text, out) || self.ask_body(text, out) || self.ask_misc(text, out) || self.ask_prop(text, out) || self.ask_mind(text, out) || self.ask_where(text, out) || self.ask_why(text, out) || self.ask_time(text, out) || self.ask_count(text, out) {
            self.doubt_notes(text, out);
            return;
        }
        if self.forget_line(text, out) {
            return;
        }
        if !about_here {
            self.read_relations(name, world, out);
        }
        if !text.ends_with('?') {
            self.update_focus(world);
        }
        if !text.ends_with('?') {
            for (x, kind, v, neg) in self.props_in(world) {
                self.things.insert(x.clone());
                self.set_prop(&x, &kind, &v, neg, out);
                if !neg && name != "Folly" {
                    self.src.insert(format!("prop|{x}|{kind}"), (name.to_string(), self.day));
                }
            }
        }
        let mut normal = false;
        let mut norm_before = false;
        let _ = &mut norm_before;
        for sent in split_sentences(text) {
            let changed = self.read_denial(&sent, out);
            if let Some(c) = Regex::new(r"^By the way, about ([a-z]+)").unwrap().captures(&sent) {
                let word = c[1].to_string();
                if let Some(e) = self.dictionary.get_mut(&word) {
                    e.weight = 1.0;
                    self.seen_today.insert(word.clone());
                    out.push(format!("  recall {word}: {} (back in my head)", e.meaning));
                    if !e.source.is_empty() {
                        out.push(format!("  from: {}", e.source));
                    }
                    if !e.was.is_empty() {
                        out.push(format!("  I thought before: {}", e.was.join(", ")));
                    }
                    let mut near: Vec<(String, f32)> = vec![];
                    for (k, w) in &self.links {
                        let (a, b) = k.split_once('|').unwrap();
                        if a == word { near.push((b.to_string(), *w)); } else if b == word { near.push((a.to_string(), *w)); }
                    }
                    near.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
                    if !near.is_empty() {
                        out.push(format!("  near: {}", near.iter().take(5).map(|(w, v)| format!("{w} {v:.1}")).collect::<Vec<_>>().join(", ")));
                    }
                    let mine: Vec<&SceneRec> = self.scenes.iter().filter(|s| s.words.contains(&word)).collect();
                    for sc in mine.iter().skip(mine.len().saturating_sub(3)) {
                        let feel = if sc.feeling.is_empty() { "no strong feeling".to_string() } else { sc.feeling.join(", ") };
                        out.push(format!("  scene on day {}: {feel}", sc.day));
                        if !sc.lines.is_empty() {
                            out.push(format!("    I said: {}", sc.lines[0]));
                            for c in sc.claims.iter().take(3) {
                                for l in say_claim(c) {
                                    out.push(format!("  {l}"));
                                }
                            }
                        } else if !sc.feeling.is_empty() {
                            out.push("    the lines have faded. The feeling stays.".into());
                        } else {
                            out.push("    the lines have faded.".into());
                        }
                    }
                } else {
                    out.push(format!("  recall {word}: I do not know it yet"));
                }
                continue;
            }
            if let Some(c) = Regex::new(r"^Which ([a-z]+) do you mean\?$").unwrap().captures(&sent) {
                let thing = self.stem(&c[1]);
                let mut keys = vec![thing.clone()];
                let mut more: Vec<String> = self.instances.iter().filter(|i| i.1 == thing).map(|i| i.0.clone()).collect();
                more.sort();
                keys.extend(more);
                if keys.len() >= 2 {
                    out.push(format!("  open: which {thing}? {}. I keep both", keys.iter().map(|k| self.describe_one(k)).collect::<Vec<_>>().join(" or ")));
                    self.meant.retain(|m| m.0 != thing);
                    self.meant.push((thing, keys));
                }
                continue;
            }
            if !self.meant.is_empty() {
                let a = Regex::new(r"(?i)^(?:I mean |Yes, )?(?:the )?([a-z]+) one\.?$").unwrap().captures(&sent).map(|c| (c[1].to_lowercase(), None));
                let b = Regex::new(r"(?i)^(?:I mean )?the (second|first) ([a-z]+)\.?$").unwrap().captures(&sent).map(|c| (c[1].to_lowercase(), Some(self.stem(&c[2].to_lowercase()))));
                if let Some((w, th)) = a.or(b) {
                    let mut hit: Option<(usize, String, String)> = None;
                    'o: for (i, (thing, cands)) in self.meant.iter().enumerate() {
                        for k in cands {
                            let label = self.describe_one(k);
                            if label == format!("the {w} one") && th.as_ref().map_or(true, |t| t == thing) {
                                hit = Some((i, k.clone(), label));
                                break 'o;
                            }
                        }
                    }
                    if let Some((i, k, label)) = hit {
                        let thing = self.meant.remove(i).0;
                        self.focus = vec![k];
                        out.push(format!("  settled: you mean {label} ({thing})"));
                        continue;
                    }
                }
            }
            if Regex::new(r"^What are you (?:pondering|thinking about)\?$").unwrap().is_match(&sent) {
                let mut items: Vec<String> = vec![];
                for r in &self.arrows {
                    if r.2.is_none() {
                        items.push(format!("the arrow {} to {}: join or move or look [undecided]", r.0, r.1));
                    }
                }
                for (t, cands) in &self.meant {
                    items.push(format!("which {t}: {} [undecided]", cands.iter().map(|k| self.describe_one(k)).collect::<Vec<_>>().join(" or ")));
                }
                for h in &self.held_loc {
                    items.push(format!("the {}: {} [told]", h.0, h.1.iter().map(|c| format!("{} the {}", c[0], c[1])).collect::<Vec<_>>().join(" or ")));
                }
                for (x, ks) in &self.props {
                    for (_, d) in ks {
                        if d.cands.len() > 1 {
                            items.push(format!("the {x}: {} [told]", d.cands.join(" or ")));
                        }
                    }
                }
                for p in &self.mismatch {
                    items.push(format!("{}: {} [told]", p.word, p.cands.iter().map(|c| said_kind(c)).collect::<Vec<_>>().join(" or ")));
                }
                for w in &self.wonders {
                    if self.margin.iter().any(|m| m.0 == w.0) {
                        items.push(format!("{}: maybe {} [guessed]", w.0, w.1));
                    }
                }
                out.push(if items.is_empty() { "  Nothing. I am not holding anything".into() } else { format!("  {}", items.join("; ")) });
                continue;
            }
            if Regex::new(r"^(?:Review|Let us review)\.?$").unwrap().is_match(&sent) {
                let l = self.review();
                if l.is_empty() { out.push("  review: nothing to let go".into()); } else { out.extend(l); }
                continue;
            }
            if let Some(m) = Regex::new(r"^I wonder (where|why|how many|what) (.+?)\.?$").unwrap().captures(&sent) {
                out.push(format!("  wonder: {} {}", &m[1], &m[2]));
                let rest = if &m[1] == "where" { m[2].trim_end_matches(" is").to_string() } else { m[2].to_string() };
                let q = match &m[1] { "where" => format!("Where is {rest}?"), "why" => format!("Why {rest}?"), "how many" => format!("How many {rest}?"), _ => format!("What {rest}?") };
                if &m[1] != "where" || !rest.is_empty() {
                    let _ = self.ask_where(&q, out) || self.ask_why(&q, out) || self.ask_count(&q, out);
                }
                continue;
            }
            if let Some(m) = Regex::new(r"^Is (?:the |a |an )?([a-z]+) (on|in|under|at) (?:the |a |an )?([a-z]+) or (on|in|under|at) (?:the |a |an )?([a-z]+)\?$").unwrap().captures(&sent) {
                let x = self.stem(&m[1]);
                if let Some(h) = self.held_loc.iter_mut().find(|h| h.0 == x) { h.2 = true; }
                out.push(format!("  ask the {x}: {} the {} or {} the {}", &m[2], &m[3], &m[4], &m[5]));
                continue;
            }
            if sent == "How are you?" {
                self.how_are_you(out);
                continue;
            }
            if sent.starts_with("Good night") {
                for l in self.review() { out.push(l); }
                self.day += 1;
                let forgot = self.forget_old_facts();
                self.stamina = (self.stamina + 0.7).min(1.0);
                for l in self.links.iter_mut() {
                    l.1 = ((l.1 as f64 * 0.7 * 1000.0).round() / 1000.0) as f32;
                }
                self.links.retain(|l| l.1 >= 0.1);
                for g in self.frame_guess.iter_mut() {
                    g.1 = ((g.1 as f64 * 0.5 * 1000.0).round() / 1000.0) as f32;
                }
                self.frame_guess.retain(|g| g.1 >= 0.1);
                for sc in self.scenes.iter_mut() {
                    sc.feeling_weight = ((sc.feeling_weight as f64 * 0.9 * 1000.0).round() / 1000.0) as f32;
                    sc.lines_weight = ((sc.lines_weight as f64 * 0.63 * 1000.0).round() / 1000.0) as f32;
                    if sc.lines_weight < 0.1 {
                        sc.lines.clear();
                        sc.claims.clear();
                    }
                }
                for r in self.rules.iter_mut() {
                    r.w = ((r.w as f64 * 0.9 * 1000.0).round() / 1000.0) as f32;
                }
                self.rules.retain(|r| r.w >= 0.1);
                self.scenes.retain(|sc| sc.feeling_weight >= 0.1);
                let (faded, slipped) = self.sleep_words();
                out.push("  sleep".into());
                for w in faded {
                    out.push(format!("  {w} faded out of my head. Ask me and it comes back."));
                }
                for w in slipped {
                    out.push(format!("  {w} slipped out of the margin. Nobody came back to it."));
                }
                for f in forgot {
                    out.push(format!("  forgot: {f}. Nobody said it for 8 days."));
                }
                continue;
            }
            if self.read_place_sentence(&sent, out) {
                continue;
            }
            if self.ask_tag(&sent, out) {
                continue;
            }
            if self.read_facing(&sent, out) || self.ask_view(&sent, out) {
                continue;
            }
            if let Some(c) = Regex::new(r"(?i)^I circle (?:the |a |an )?([a-z]+)\.?$").unwrap().captures(&sent) {
                let x = self.stem(&c[1].to_lowercase());
                self.focus = vec![x.clone()];
                if !self.circled.contains(&x) {
                    self.circled.push(x.clone());
                }
                out.push(format!("  circle: {x} (you point at it; it is the one we talk about now)"));
                continue;
            }
            if let Some(c) = Regex::new(r"(?i)^I draw an? arrow from (?:the |a |an )?([a-z]+) to (?:the |a |an )?([a-z]+)\.?$").unwrap().captures(&sent) {
                let (a, b) = (self.stem(&c[1].to_lowercase()), self.stem(&c[2].to_lowercase()));
                self.arrows.push((a.clone(), b.clone(), None, false));
                out.push(format!("  arrow: {a} to {b}. Maybe joined, maybe moved, maybe looking. I keep all three; nothing is changed yet"));
                continue;
            }
            if let Some(c) = Regex::new(r"(?i)^The arrow (?:means|is) (?:a |to )?(join|joined|move|moved|look|looking)\.?$").unwrap().captures(&sent) {
                let k = c[1].to_lowercase();
                let kind = match k.as_str() { "join" | "joined" => "join", "move" | "moved" => "move", _ => "look" };
                match self.arrows.iter().rposition(|r| r.2.is_none()) {
                    None => out.push("  I do not see an arrow that is open".into()),
                    Some(i) => {
                        self.arrows[i].2 = Some(kind.to_string());
                        let (a, b) = (self.arrows[i].0.clone(), self.arrows[i].1.clone());
                        out.push(format!("  settled: the arrow {a} to {b} means {kind} (told)"));
                        if kind == "move" {
                            self.move_thing(&a, "at", &b, out);
                        } else if kind == "join" {
                            let r = [a.clone(), "near".to_string(), b.clone()];
                            if !self.relations.contains(&r) {
                                self.relations.push(r);
                            }
                            out.push(format!("  {a} is joined to {b}"));
                        } else {
                            out.push(format!("  the {a} looks at the {b}"));
                        }
                    }
                }
                continue;
            }
            if let Some(c) = Regex::new(r"^What is ([a-z]+)\?").unwrap().captures(&sent) {
                let w = c[1].to_string();
                match self.dictionary.get(&w) {
                    Some(e) if self.speaker != "Folly" => {
                        let art = if "aeiou".contains(e.meaning.chars().next().unwrap()) { "an" } else { "a" };
                        out.push(format!("  {w} is {art} {}", e.meaning));
                    }
                    _ => out.push(format!("  ask {w}")),
                }
                continue;
            }
            if let Some(c) = Regex::new(r"^Is ([A-Za-z]+) an? .+\?$").unwrap().captures(&sent) {
                let word = c[1].to_lowercase();
                if let Some(p) = self.mismatch.iter_mut().find(|p| p.word == word) {
                    p.asked = true;
                }
                out.push(format!("  ask {word}"));
                continue;
            }
            if self.learn_branch(&sent, out) {
                continue;
            }
            if sent.starts_with("That is") {
                let low = sent.to_lowercase();
                self.scene_feeling.extend(words_of(&low).into_iter().filter(|w| FEELING.contains(&w.as_str())));
                for w in self.scene_words.clone() {
                    self.bump(&w, 0.3);
                }
                out.push(format!("  that = the scene before ({} sentences)", self.scene.len()));
                continue;
            }
            {
                normal = true;
                let q = sent.ends_with('?');
                let is_rule = !q && self.read_rule(&sent, out);
                if !q {
                    self.read_change(&sent, out);
                    self.read_misc(&sent, out);
                    self.read_count(&sent, out);
                }
                let mind = !q && self.read_mind(&sent, out);
                let low = sent.to_lowercase().replace("'s", "");
                let ws = words_of(&low);
                let mut unknown: Vec<String> = vec![];
                for w in &ws {
                    if self.tb.basic.contains(w) {
                        continue;
                    }
                    let st = self.stem(w);
                    if !self.tb.basic.contains(&st) && !unknown.contains(&st)
                        && !self.persons.contains(&st) && !self.instances.iter().any(|i| i.0 == st) && !self.placenames.contains(&st) && !self.names.contains(&st) {
                        unknown.push(st);
                    }
                }
                self.line_unknown = unknown.clone();
                for w in &unknown {
                    if self.see(w) {
                        out.push(format!("  see {w}: I know it"));
                    } else {
                        let n = self.margin.iter().find(|m| &m.0 == w).unwrap().1;
                        out.push(format!("  see {w}: I do not know it yet ({n})"));
                    }
                }
                self.scene.push(sent.clone());
                self.wonder_about(&sent, &unknown, out);
                self.order_in(&sent, out);
                self.cause_in(&sent, out);
                for w in &unknown {
                    if !self.scene_words.contains(w) {
                        self.scene_words.push(w.clone());
                    }
                }
                let mut lw = unknown.clone();
                lw.extend(ws.iter().filter(|w| FEELING.contains(&w.as_str()) || self.dictionary.contains_key(*w) || self.things.contains(*w)).cloned());
                self.link(&lw);
                if !mind && !is_rule && !changed {
                    if let Some(c) = claim_of(&sent) {
                        out.extend(say_claim(&c));
                        self.scene_claims.push(c);
                    }
                }
                if !is_rule {
                    self.run_rules(&sent, out);
                }
            }
        }
        self.doubt_notes(text, out);
        if !normal {
            return;
        }
        let low = text.to_lowercase();
        let feel: Vec<String> = low
            .split(|c: char| !c.is_ascii_lowercase())
            .filter(|w| FEELING.contains(w))
            .map(String::from)
            .collect();
        let has = !feel.is_empty();
        self.scene_feeling.extend(feel);
        if has {
            out.push("  feeling in this line: keep the scene".into());
        }
        if low.contains("first time") {
            for w in self.line_unknown.clone() {
                self.bump(&w, 0.5);
            }
            out.push("  first time: keep the scene".into());
        }
    }
}

fn is_name(s: &str) -> bool {
    let mut c = s.chars();
    matches!(c.next(), Some(f) if f.is_ascii_uppercase()) && c.all(|x| x.is_ascii_lowercase())
}

fn split_keep_sp(text: &str) -> Vec<String> {
    let mut res = vec![];
    let mut cur = String::new();
    let cs: Vec<char> = text.chars().collect();
    let mut i = 0;
    while i < cs.len() {
        cur.push(cs[i]);
        if ".!?".contains(cs[i]) && i + 1 < cs.len() && cs[i + 1].is_whitespace() {
            while i + 1 < cs.len() && cs[i + 1].is_whitespace() { i += 1; }
            res.push(std::mem::take(&mut cur));
        }
        i += 1;
    }
    if !cur.is_empty() { res.push(cur); }
    res
}
