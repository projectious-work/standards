//! Reads tasks from a JSON file and validates them.

use std::{collections::BTreeMap, fs, path::PathBuf};

use anyhow::{Context, bail, ensure};
use jiff::{SignedDuration, civil::DateTime};

use crate::core::{Task, TaskSource};

/// A task source in one JSON file.
pub struct JsonTaskFile(PathBuf);

impl JsonTaskFile {
    /// Remembers the path; the file is read on each call.
    #[must_use]
    pub const fn new(path: PathBuf) -> Self {
        Self(path)
    }
}

impl TaskSource for JsonTaskFile {
    type Error = anyhow::Error;

    fn tasks(&self) -> anyhow::Result<Vec<Task>> {
        let place = self.0.display();
        let bytes = fs::read(&self.0).with_context(|| format!("{place}: cannot be read"))?;
        // A map instead of a struct, because serde would also read a struct from a list.
        let records: Vec<BTreeMap<String, String>> =
            serde_json::from_slice(&bytes).with_context(|| format!("{place}: not valid"))?;
        records
            .iter()
            .enumerate()
            .map(|(index, record)| parse(record).with_context(|| format!("{place}: {index}")))
            .collect()
    }
}

fn parse(record: &BTreeMap<String, String>) -> anyhow::Result<Task> {
    let (Some(title), Some(due), 2) = (record.get("title"), record.get("due"), record.len()) else {
        bail!("needs exactly title and due");
    };
    ensure!(
        !title.is_empty() && !title.contains(char::is_control),
        "title: needs one line of text"
    );
    let due = parse_time(due).context("due: needs a time such as 2026-01-05T09:00:00Z")?;
    Ok(Task {
        title: title.clone(),
        due,
    })
}

/// Reads a time of RFC 3339, in UTC and without what is smaller than a second. jiff alone would
/// also accept other forms, such as a space instead of the `T`.
fn parse_time(text: &str) -> Option<DateTime> {
    const WITHOUT_ZONE: &str = "dddd-dd-ddTdd:dd:dd";
    let (time, rest) = text.split_at_checked(WITHOUT_ZONE.len())?;
    let zone_start = rest.find(['Z', '+', '-'])?;
    let (fraction, zone) = rest.split_at_checked(zone_start)?;
    let valid = has_form(time, WITHOUT_ZONE)
        && !time.ends_with("60")
        && (fraction.is_empty() || is_fraction(fraction))
        && (zone == "Z"
            || (has_form(&zone[1..], "dd:dd") && &zone[1..] < "24" && &zone[4..] < "60"));
    if !valid {
        return None;
    }
    let local: DateTime = time.parse().ok()?;
    let utc = local.checked_sub(offset(zone)?).ok()?;
    (utc.year() > 0).then_some(utc)
}

/// The offset of a zone that has the form `Z` or `+01:00`.
fn offset(zone: &str) -> Option<SignedDuration> {
    let Some((hours, minutes)) = zone.get(1..)?.split_once(':') else {
        return Some(SignedDuration::ZERO);
    };
    let seconds = (hours.parse::<i64>().ok()? * 60 + minutes.parse::<i64>().ok()?) * 60;
    Some(SignedDuration::from_secs(if zone.starts_with('-') {
        -seconds
    } else {
        seconds
    }))
}

fn is_fraction(text: &str) -> bool {
    text.strip_prefix('.')
        .is_some_and(|digits| !digits.is_empty() && digits.bytes().all(|b| b.is_ascii_digit()))
}

fn has_form(text: &str, form: &str) -> bool {
    text.len() == form.len()
        && text.bytes().zip(form.bytes()).all(|(have, want)| {
            if want == b'd' {
                have.is_ascii_digit()
            } else {
                have == want
            }
        })
}
