//! The command line: wires the file to the rules and prints the result.

use std::{
    io::{Write, stdout},
    path::PathBuf,
};

use clap::Parser;
use jiff::{Timestamp, tz::TimeZone};

use starter_app::{core::due_tasks, files::JsonTaskFile};

const FILE_VARIABLE: &str = "STARTER_APP_FILE";

/// Lists the tasks that are due.
#[derive(Parser)]
#[command(version)]
struct Arguments {
    /// JSON file with the tasks
    #[arg(env = FILE_VARIABLE)]
    file: PathBuf,
}

fn main() -> anyhow::Result<()> {
    let arguments = Arguments::parse();
    let now = TimeZone::UTC.to_datetime(Timestamp::now());
    let mut out = stdout().lock();
    for task in due_tasks(&JsonTaskFile::new(arguments.file), now)? {
        writeln!(out, "{}Z  {}", task.due, task.title)?;
    }
    Ok(())
}
