// Foliage runtime in Rust. Same examples, same meaning: it must say what every
// lang/examples/*.out says. The Python runtime (lang/foliage.py) is the model
// until every example is "same".
//
//   foliage run FILE.fol     run one file
//   foliage --verify [DIR]   run every example, compare with its .out
mod irregular;
mod runtime;
mod tables;

use std::{env, fs, path::Path, process};

fn lcs(a: &[&str], b: &[&str]) -> usize {
    let mut t = vec![vec![0usize; b.len() + 1]; a.len() + 1];
    for i in 0..a.len() {
        for j in 0..b.len() {
            t[i + 1][j + 1] = if a[i] == b[j] { t[i][j] + 1 } else { t[i][j + 1].max(t[i + 1][j]) };
        }
    }
    t[a.len()][b.len()]
}

fn verify(dir: &str) -> i32 {
    let mut names: Vec<String> = fs::read_dir(dir)
        .expect("examples directory")
        .filter_map(|e| e.ok())
        .filter_map(|e| e.file_name().into_string().ok())
        .filter(|n| n.ends_with(".fol"))
        .map(|n| n.trim_end_matches(".fol").to_string())
        .collect();
    names.sort();
    let (mut same, mut differs) = (0, 0);
    let (mut got_lines, mut want_lines) = (0usize, 0usize);
    for n in &names {
        let src = fs::read_to_string(format!("{dir}/{n}.fol")).unwrap_or_default();
        let want = fs::read_to_string(format!("{dir}/{n}.out")).unwrap_or_default();
        let got = runtime::Foliage::new().run(&src);
        let (g, w): (Vec<&str>, Vec<&str>) = (got.lines().collect(), want.lines().collect());
        let m = lcs(&g, &w);
        got_lines += m;
        want_lines += w.len();
        if got.trim_end() == want.trim_end() {
            same += 1;
            println!("same     {n}");
        } else {
            differs += 1;
            println!("differs  {n}  ({m} of {} lines right)", w.len());
        }
    }
    println!("\n{same} same, {differs} differs; {got_lines} of {want_lines} lines right");
    if differs == 0 { 0 } else { 1 }
}

fn main() {
    let a: Vec<String> = env::args().collect();
    match a.get(1).map(|s| s.as_str()) {
        Some("--tables") => {
            let t = tables::Tables::load(a.get(2).map(|s| s.as_str()).unwrap_or("../lang"));
            println!("basic {}", t.basic.len());
            for n in ["things", "people", "not a place", "not a name", "be and do", "small words", "time", "how it is"] {
                println!("{n} {}", t.section(n).len());
            }
            println!("same {}", t.same.len());
            println!("air {}", t.air_nouns.len());
            println!("props {} {}", t.props.len(), t.props.iter().map(|p| p.1.len()).sum::<usize>());
            println!("{}", tables::expand_short("It's here. I can't go, she won't, they're done, isn't it"));
            println!("{}", tables::same_words(&t, "Mum has colour"));
        }
        Some("--basic") => {
            let t = tables::Tables::load("../lang");
            for w in &t.basic { println!("{w}"); }
        }
        Some("--verify") => process::exit(verify(a.get(2).map(|s| s.as_str()).unwrap_or("../lang/examples"))),
        Some(f) if Path::new(f).exists() => {
            let src = fs::read_to_string(f).unwrap_or_default();
            print!("{}", runtime::Foliage::new().run(&src));
        }
        _ => {
            eprintln!("usage: foliage FILE.fol | foliage --verify [DIR]");
            process::exit(2);
        }
    }
}
