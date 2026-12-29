/** @file
 * The rules. This part knows no files and no command line.
 */
#pragma once

#include <chrono>
#include <string>
#include <vector>

namespace app {

/** Point in time in UTC. */
using Time = std::chrono::sys_seconds;

/** Something to do until a point in time. */
struct Task {
    std::string title; ///< What to do; never empty.
    Time due;          ///< When it is due.

    /** Compares all members. */
    friend bool operator==(const Task &, const Task &) = default;
};

/** Where the tasks come from. */
class TaskSource {
  public:
    TaskSource() = default;
    TaskSource(const TaskSource &) = delete;
    TaskSource &operator=(const TaskSource &) = delete;
    TaskSource(TaskSource &&) = delete;
    TaskSource &operator=(TaskSource &&) = delete;
    virtual ~TaskSource() = default;

    /** Returns all tasks, in any order. */
    [[nodiscard]] virtual std::vector<Task> tasks() const = 0;
};

/** Returns the tasks that are due at `now`, the oldest first. */
[[nodiscard]] std::vector<Task> due_tasks(const TaskSource &source, Time now);

} // namespace app
