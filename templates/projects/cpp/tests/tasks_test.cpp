#include "app/tasks.hpp"

#include <gtest/gtest.h>

#include <chrono>
#include <utility>
#include <vector>

namespace {

class Fixed final : public app::TaskSource {
  public:
    explicit Fixed(std::vector<app::Task> tasks) : tasks_{std::move(tasks)} {}
    [[nodiscard]] std::vector<app::Task> tasks() const override { return tasks_; }

  private:
    std::vector<app::Task> tasks_;
};

TEST(DueTasks, ComeOldestFirst) {
    using std::chrono::seconds;
    const app::Time now{seconds{100}};
    const app::Task exact{.title = "now", .due = now};
    const app::Task old{.title = "old", .due = now - seconds{1}};
    const app::Task later{.title = "later", .due = now + seconds{1}};
    const app::Task equal{.title = "now too", .due = now};
    EXPECT_EQ(app::due_tasks(Fixed{{exact, later, old, equal}}, now),
              (std::vector{old, exact, equal}));
}

} // namespace
