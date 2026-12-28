//! The rules. This module knows no files and no command line.

use jiff::civil::DateTime;

/// Something to do until a point in time.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Task {
    /// What to do.
    pub title: String,
    /// When it is due, in UTC.
    pub due: DateTime,
}

/// Where the tasks come from.
pub trait TaskSource {
    /// Why the tasks are not available.
    type Error;

    /// Returns all tasks, in any order.
    ///
    /// # Errors
    /// Fails if the source cannot be read.
    fn tasks(&self) -> Result<Vec<Task>, Self::Error>;
}

/// Returns the tasks that are due at `now` (UTC), the oldest first.
///
/// # Errors
/// Passes on the error of the source.
pub fn due_tasks<S: TaskSource>(source: &S, now: DateTime) -> Result<Vec<Task>, S::Error> {
    let mut tasks = source.tasks()?;
    tasks.retain(|task| task.due <= now);
    tasks.sort_by_key(|task| task.due);
    Ok(tasks)
}

#[cfg(test)]
mod tests {
    use std::convert::Infallible;

    use jiff::civil::date;

    use super::*;

    struct Fixed(Vec<Task>);

    impl TaskSource for Fixed {
        type Error = Infallible;

        fn tasks(&self) -> Result<Vec<Task>, Infallible> {
            Ok(self.0.clone())
        }
    }

    fn task(second: i8) -> Task {
        Task {
            title: second.to_string(),
            due: date(2026, 1, 5).at(12, 0, second, 0),
        }
    }

    #[test]
    fn due_tasks_come_oldest_first() {
        let source = Fixed(vec![task(10), task(11), task(5)]);
        let now = date(2026, 1, 5).at(12, 0, 10, 0);
        assert_eq!(due_tasks(&source, now), Ok(vec![task(5), task(10)]));
    }
}
