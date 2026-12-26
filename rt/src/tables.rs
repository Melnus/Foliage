// The tables outside the code (lang/*.txt), read the same way as in foliage.py.
use regex::Regex;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;

#[derive(Clone)]
pub struct Tables {
    pub basic: BTreeSet<String>,
    pub sections: BTreeMap<String, BTreeSet<String>>,
    pub same: BTreeMap<String, String>,
    pub air_nouns: BTreeSet<String>,
    pub props: Vec<(String, Vec<String>)>, // kind -> values, in file order
}

fn words_in(s: &str) -> Vec<String> {
    let re = Regex::new(r"[a-z]+").unwrap();
    re.find_iter(s).map(|m| m.as_str().to_string()).collect()
}

fn read(dir: &str, name: &str) -> String {
    fs::read_to_string(format!("{dir}/{name}")).unwrap_or_default()
}

impl Tables {
    pub fn load(dir: &str) -> Tables {
        let words = read(dir, "words.txt");
        let mut basic = BTreeSet::new();
        let mut sections: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
        let mut same = BTreeMap::new();
        let mut on = String::new();
        for line in words.lines() {
            if let Some(h) = line.strip_prefix('#') {
                on = h.trim().to_string();
                continue;
            }
            // basic words: everything before a "#" (lines starting with # were handled above)
            let body = line.split('#').next().unwrap_or("");
            basic.extend(words_in(body));
            sections.entry(on.clone()).or_default().extend(words_in(line));
            if on == "same as" {
                let p: Vec<&str> = line.split_whitespace().collect();
                if p.len() == 2 {
                    same.insert(p[0].to_string(), p[1].to_string());
                }
            }
        }
        let mut air_nouns = BTreeSet::new();
        for line in read(dir, "airnouns.txt").lines() {
            air_nouns.extend(words_in(line.split('#').next().unwrap_or("")));
        }
        let mut props = vec![];
        for line in read(dir, "properties.txt").lines() {
            let l = line.split('#').next().unwrap_or("").trim();
            if let Some((k, v)) = l.split_once(':') {
                props.push((k.trim().to_string(), v.split_whitespace().map(String::from).collect::<Vec<String>>()));
            }
        }
        // properties add their words and kinds to the basic words
        for (k, vs) in &props {
            basic.insert(k.clone());
            basic.extend(vs.iter().cloned());
        }
        Tables { basic, sections, same, air_nouns, props }
    }

    pub fn section(&self, name: &str) -> BTreeSet<String> {
        self.sections.get(name).cloned().unwrap_or_default()
    }
}

/// can't = can not. The t and s are not words to ask about.
pub fn expand_short(text: &str) -> String {
    let rules: [(&str, &str); 9] = [
        (r"\b([Cc])an't\b", "${1}an not"),
        (r"\b([Ww])on't\b", "${1}ill not"),
        (r"\b([Dd]o|[Dd]oes|[Dd]id|[Ii]s|[Aa]re|[Ww]as|[Ww]ere|[Hh]ave|[Hh]as|[Hh]ad|[Cc]ould|[Ww]ould|[Ss]hould)n't\b", "$1 not"),
        (r"\b(it|that|there|what|he|she|who|here|It|That|There|What|He|She|Who|Here)'s\b", "$1 is"),
        (r"\b(I|you|we|they|You|We|They)'re\b", "$1 are"),
        (r"\bI'm\b", "I am"),
        (r"\b(I|you|we|they|You|We|They)'ve\b", "$1 have"),
        (r"\b(I|you|he|she|it|we|they|You|He|She|It|We|They)'ll\b", "$1 will"),
        (r"\b(I|you|he|she|it|we|they|You|He|She|It|We|They)'d\b", "$1 would"),
    ];
    let mut t = text.to_string();
    for (p, r) in rules {
        t = Regex::new(p).unwrap().replace_all(&t, r).into_owned();
    }
    t
}

/// mum is mom. The spelling of a region is the same word.
pub fn same_words(tb: &Tables, text: &str) -> String {
    let re = Regex::new(r"[A-Za-z]+").unwrap();
    re.replace_all(text, |c: &regex::Captures| {
        let w = &c[0];
        match tb.same.get(&w.to_lowercase()) {
            Some(r) => {
                if w.chars().next().unwrap().is_uppercase() {
                    let mut cs = r.chars();
                    cs.next().unwrap().to_uppercase().collect::<String>() + cs.as_str()
                } else {
                    r.clone()
                }
            }
            None => w.to_string(),
        }
    })
    .into_owned()
}
