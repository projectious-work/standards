#include "app/files.hpp"

#include <algorithm>
#include <chrono>
#include <cstddef>
#include <filesystem>
#include <format>
#include <fstream>
#include <optional>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include "app/tasks.hpp"

namespace app {

namespace {

constexpr std::string_view time_form = "dddd-dd-ddTdd:dd:ddZ";

constexpr int decimal = 10;

int number(std::string_view text, std::size_t start, std::size_t length) {
    int value = 0;
    for (const char digit : text.substr(start, length)) {
        value = (value * decimal) + (digit - '0'); // digits only, checked before
    }
    return value;
}

bool is_title(std::string_view text) {
    constexpr unsigned char delete_sign = 0x7F;
    const auto is_control = [](unsigned char byte) { return byte < ' ' || byte == delete_sign; };
    return !text.empty() && std::ranges::none_of(text, is_control);
}

} // namespace

std::optional<Time> parse_time(std::string_view text) {
    if (text.size() != time_form.size()) {
        return std::nullopt;
    }
    for (std::size_t i = 0; i < text.size(); ++i) {
        const bool digit = text.at(i) >= '0' && text.at(i) <= '9';
        if (time_form.at(i) == 'd' ? !digit : text.at(i) != time_form.at(i)) {
            return std::nullopt;
        }
    }
    const std::chrono::year_month_day day{
        std::chrono::year{number(text, 0, 4)},
        std::chrono::month{static_cast<unsigned>(number(text, 5, 2))},
        std::chrono::day{static_cast<unsigned>(number(text, 8, 2))}};
    const std::chrono::hours hours{number(text, 11, 2)};
    const std::chrono::minutes minutes{number(text, 14, 2)};
    const std::chrono::seconds seconds{number(text, 17, 2)};
    if (!day.ok() || hours >= std::chrono::days{1} || minutes >= std::chrono::hours{1} ||
        seconds >= std::chrono::minutes{1}) {
        return std::nullopt;
    }
    return std::chrono::sys_days{day} + hours + minutes + seconds;
}

std::string format_time(Time time) { return std::format("{:%FT%TZ}", time); }

TextTaskFile::TextTaskFile(std::filesystem::path path) : path_{std::move(path)} {}

std::vector<Task> TextTaskFile::tasks() const {
    std::ifstream file{path_};
    if (!file) {
        throw TaskFileError{std::format("{}: cannot be read", path_.string())};
    }
    std::vector<Task> tasks;
    std::string line;
    for (int number = 1; std::getline(file, line); ++number) {
        const std::string_view text{line};
        const auto space = text.find(' ');
        const auto due = parse_time(text.substr(0, space));
        if (!due || space == std::string_view::npos || !is_title(text.substr(space + 1))) {
            throw TaskFileError{std::format(
                "{}:{}: needs a time such as 2026-01-05T09:00:00Z, a space, and a title",
                path_.string(), number)};
        }
        tasks.push_back({.title = std::string{text.substr(space + 1)}, .due = *due});
    }
    if (file.bad()) {
        throw TaskFileError{std::format("{}: cannot be read", path_.string())};
    }
    return tasks;
}

} // namespace app
