/** @file
 * The rules. This part knows no files and no command line.
 */
#ifndef APP_TASKS_H
#define APP_TASKS_H

#include <stdbool.h>
#include <stddef.h>

/** Length of a point in time such as `2026-01-05T09:00:00Z`, without the final zero. */
#define APP_TIME_LENGTH 20

/** Longest title in bytes, without the final zero. */
#define APP_TITLE_MAX 200

/** Something to do until a point in time. */
struct app_task {
    char due[APP_TIME_LENGTH + 1]; /**< Point in time in UTC. */
    char title[APP_TITLE_MAX + 1]; /**< What to do; never empty. */
};

/** Tells whether a text is a point in time in UTC, such as `2026-01-05T09:00:00Z`.
 * @param text the text; must not be null
 * @return whether it has this form
 */
bool app_time_is_valid(const char *text);

/** Keeps the tasks that are due, the oldest first.
 * @param tasks the tasks; the function reorders them, and the caller keeps ownership
 * @param count number of tasks
 * @param now the present point in time in UTC
 * @return number of due tasks, now at the start of `tasks`
 */
size_t app_due_tasks(struct app_task *tasks, size_t count, const char *now);

#endif
