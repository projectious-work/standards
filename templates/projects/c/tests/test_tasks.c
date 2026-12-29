/* The rules, without files. */
#include <stdio.h>
#include <string.h>

#include "app/tasks.h"

#define CHECK(condition)                                                                           \
    do {                                                                                           \
        if (!(condition)) {                                                                        \
            (void)fprintf(stderr, "%s:%d: %s\n", __FILE__, __LINE__, #condition);                  \
            return 1;                                                                              \
        }                                                                                          \
    } while (0)

int main(void) {
    struct app_task tasks[] = {
        {"2026-01-05T12:00:00Z", "now"},
        {"2026-01-05T12:00:01Z", "later"},
        {"2026-01-04T12:00:00Z", "old"},
        {"2026-01-05T12:00:00Z", "now too"},
    };
    CHECK(app_due_tasks(tasks, 4, "2026-01-05T12:00:00Z") == 3);
    CHECK(strcmp(tasks[0].title, "old") == 0);
    CHECK(strcmp(tasks[1].title, "now") == 0);
    CHECK(strcmp(tasks[2].title, "now too") == 0);
    CHECK(app_time_is_valid("2024-02-29T12:00:00Z"));
    CHECK(!app_time_is_valid("2026-02-29T12:00:00Z"));
    CHECK(!app_time_is_valid("2026-01-05T24:00:00Z"));
    CHECK(!app_time_is_valid("2026-01-05T12:00:00"));
    CHECK(!app_time_is_valid("2026-01-05 12:00:00Z"));
    return 0;
}
