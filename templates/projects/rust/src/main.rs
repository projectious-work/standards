//! The command line: wires the file to the rules and prints the result.

use std::path::PathBuf;

use clap::Parser;
use jiff::Timestamp;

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
    for task in due_tasks(&JsonTaskFile::new(arguments.file), Timestamp::now())? {
        println!("{}  {}", task.due, task.title);
    }
    Ok(())
}
