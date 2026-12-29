//! The command with real files.

use std::{fs, path::PathBuf, process::Command};

const PROGRAM: &str = env!("CARGO_BIN_EXE_starter-app");
const FILE_VARIABLE: &str = "STARTER_APP_FILE";

/// Runs the program; returns the exit code and both outputs.
fn run(arguments: &[&str], variable: &str) -> (Option<i32>, String, String) {
    let output = Command::new(PROGRAM)
        .args(arguments)
        .env(FILE_VARIABLE, variable)
        .output()
        .unwrap();
    (
        output.status.code(),
        String::from_utf8(output.stdout).unwrap(),
        String::from_utf8(output.stderr).unwrap(),
    )
}

/// Writes a task file; each test uses another name, because tests run at the same time.
fn write(name: &str, content: &str) -> String {
    let file = PathBuf::from(env!("CARGO_TARGET_TMPDIR")).join(name);
    fs::write(&file, content).unwrap();
    file.into_os_string().into_string().unwrap()
}

#[test]
fn prints_due_tasks_oldest_first() {
    let file = write(
        "due.json",
        r#"[
            {"title": "Second", "due": "2020-01-02T09:00:00Z"},
            {"title": "Third", "due": "2020-01-02T11:00:00.75+02:00"},
            {"title": "First", "due": "2020-01-01T09:00:00Z"},
            {"title": "Never", "due": "9999-12-31T23:59:59Z"}
        ]"#,
    );
    let (code, out, _) = run(&[&file], "");
    assert_eq!(
        out,
        "2020-01-01T09:00:00Z  First\n2020-01-02T09:00:00Z  Second\n2020-01-02T09:00:00Z  Third\n"
    );
    assert_eq!(code, Some(0));
}

#[test]
fn refuses_invalid_files() {
    let cases = [
        r#"[{"title": "Report", "due": "2020-01-01T09:00:00"}]"#,
        r#"[{"title": "Report", "due": "2020-01-01 09:00:00Z"}]"#,
        r#"[{"title": "Report", "due": "2020-01-01T09:00:60Z"}]"#,
        r#"[{"title": "Report", "due": "2020-02-30T09:00:00Z"}]"#,
        r#"[{"title": "Report", "due": "2020-01-01T09:00:00+01:60"}]"#,
        r#"[{"title": "Report", "due": "0001-01-01T00:00:00+01:00"}]"#,
        r#"[{"title": "a\nb", "due": "2020-01-01T09:00:00Z"}]"#,
        r#"[{"title": "Report", "due": 1577869200}]"#,
        r#"[{"title": "", "due": "2020-01-01T09:00:00Z"}]"#,
        r#"[{"title": "Report", "due": "2020-01-01T09:00:00Z", "done": ""}]"#,
        r#"[["Report", "2020-01-01T09:00:00Z"]]"#,
        "no JSON",
    ];
    for content in cases {
        let (code, out, error) = run(&[&write("invalid.json", content)], "");
        assert_eq!((code, out.as_str()), (Some(1), ""), "{content}");
        assert!(error.contains("invalid.json: "), "{error}");
    }
}

#[test]
fn names_a_missing_file() {
    let (code, _, error) = run(&["none.json"], "");
    assert_eq!(code, Some(1));
    assert!(error.contains("none.json: cannot be read"));
}

#[test]
fn takes_the_file_from_the_environment() {
    let (code, out, _) = run(&[], &write("empty.json", "[]"));
    assert_eq!((code, out.as_str()), (Some(0), ""));
}

#[test]
fn refuses_no_file_and_two() {
    assert_eq!(run(&[], "").0, Some(2));
    assert_eq!(run(&["one", "two"], "").0, Some(2));
}
