// The command line: wires the file to the rules and prints the result.
#include <chrono>
#include <cstdlib>
#include <exception>
#include <iostream>
#include <span>

#include "app/files.hpp"
#include "app/tasks.hpp"

namespace {

constexpr auto program = "starter-app";
constexpr auto file_variable = "STARTER_APP_FILE";
constexpr int exit_usage = 2;

int run(std::span<const char *const> arguments) {
    // NOLINTNEXTLINE(concurrency-mt-unsafe): the program has one thread
    const char *fallback = std::getenv(file_variable);
    const char *path = arguments.size() == 2 ? arguments.back() : fallback;
    if (arguments.size() > 2 || path == nullptr || *path == '\0') {
        std::cerr << "usage: " << program << " <file>  (default: $" << file_variable << ")\n";
        return exit_usage;
    }
    const auto now = std::chrono::floor<std::chrono::seconds>(std::chrono::system_clock::now());
    for (const auto &task : app::due_tasks(app::TextTaskFile{path}, now)) {
        std::cout << app::format_time(task.due) << "  " << task.title << '\n';
    }
    return std::cout.flush() ? EXIT_SUCCESS : EXIT_FAILURE;
}

} // namespace

int main(int argc, char **argv) {
    try {
        return run(std::span<const char *const>{argv, static_cast<std::size_t>(argc)});
    } catch (const std::exception &error) {
        std::cerr << "error: " << error.what() << '\n';
        return EXIT_FAILURE;
    }
}
