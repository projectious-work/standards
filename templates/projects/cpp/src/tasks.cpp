#include "app/tasks.hpp"

#include <algorithm>
#include <vector>

namespace app {

std::vector<Task> due_tasks(const TaskSource &source, Time now) {
    auto tasks = source.tasks();
    std::erase_if(tasks, [now](const Task &task) { return task.due > now; });
    std::ranges::stable_sort(tasks, {}, &Task::due);
    return tasks;
}

} // namespace app
