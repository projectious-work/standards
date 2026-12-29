/** @file
 * Reads tasks from a text file and validates them.
 */
#pragma once

#include <filesystem>
#include <optional>
#include <stdexcept>
#include <string_view>
#include <vector>

#include "app/tasks.hpp"

namespace app {

/** The task file is missing or not valid. */
class TaskFileError : public std::runtime_error {
  public:
    using std::runtime_error::runtime_error;
};

/** Reads a point in time in UTC such as `2026-01-05T09:00:00Z`; empty if it has another form. */
[[nodiscard]] std::optional<Time> parse_time(std::string_view text);

/** Writes a point in time in the form that parse_time() reads. */
[[nodiscard]] std::string format_time(Time time);

/** A task source in one text file. Each line has a point in time, a space, and a title. */
class TextTaskFile final : public TaskSource {
  public:
    /** Remembers the path; the file is read on each call. */
    explicit TextTaskFile(std::filesystem::path path);

    /** Returns the tasks of the file.
     * @throws TaskFileError if the file cannot be read or a line breaks the format
     */
    [[nodiscard]] std::vector<Task> tasks() const override;

  private:
    std::filesystem::path path_;
};

} // namespace app
