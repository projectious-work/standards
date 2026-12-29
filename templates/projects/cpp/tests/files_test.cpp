#include "app/files.hpp"

#include <gtest/gtest.h>

#include <filesystem>
#include <fstream>
#include <string>
#include <string_view>

namespace {

std::filesystem::path write(std::string_view content) {
    const auto *test = testing::UnitTest::GetInstance()->current_test_info();
    auto path = std::filesystem::path{testing::TempDir()} / (std::string{test->name()} + ".txt");
    std::ofstream{path} << content;
    return path;
}

TEST(TextTaskFile, ReadsWhatItWrites) {
    const auto tasks = app::TextTaskFile{write("2024-02-29T09:00:00Z Send it\n")}.tasks();
    ASSERT_EQ(tasks.size(), 1U);
    EXPECT_EQ(tasks.front().title, "Send it");
    EXPECT_EQ(app::format_time(tasks.front().due), "2024-02-29T09:00:00Z");
}

TEST(TextTaskFile, RefusesInvalidLines) {
    for (const auto *line : {"2026-01-05T09:00:00 No zone", "2026-02-30T09:00:00Z No such day",
                             "2026-01-05T09:00:00Z ", "2026-01-05T09:00:00Z a\x1b[31mb", "text"}) {
        const app::TextTaskFile file{write(line)};
        EXPECT_THROW((void)file.tasks(), app::TaskFileError) << line;
    }
    EXPECT_THROW((void)app::TextTaskFile{"none.txt"}.tasks(), app::TaskFileError);
}

} // namespace
