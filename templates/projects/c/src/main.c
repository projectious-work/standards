/* The command line: wires the file to the rules and prints the result. */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#include "app/files.h"
#include "app/tasks.h"
#include "banned.h" // IWYU pragma: keep

static const char program[] = "starter-app";
static const char file_variable[] = "STARTER_APP_FILE";

enum { MAX_TASKS = 1000, EXIT_USAGE = 2 };

static int print_due(struct app_task *tasks, size_t count) {
    char now[APP_TIME_LENGTH + 1];
    const time_t seconds = time(NULL);
    const struct tm *utc = gmtime(&seconds);
    if (utc == NULL || strftime(now, sizeof now, "%Y-%m-%dT%H:%M:%SZ", utc) == 0) {
        (void)fputs("error: the clock cannot be read\n", stderr);
        return EXIT_FAILURE;
    }
    const size_t due = app_due_tasks(tasks, count, now);
    for (size_t i = 0; i < due; i++) {
        if (printf("%s  %s\n", tasks[i].due, tasks[i].title) < 0) {
            return EXIT_FAILURE;
        }
    }
    return fflush(stdout) == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}

int main(int argc, char **argv) {
    static struct app_task tasks[MAX_TASKS];
    const char *path = argc == 2 ? argv[1] : getenv(file_variable);
    if (argc > 2 || path == NULL || path[0] == '\0') {
        (void)fprintf(stderr, "usage: %s <file>  (default: $%s)\n", program, file_variable);
        return EXIT_USAGE;
    }
    FILE *file = fopen(path, "r");
    if (file == NULL) {
        perror(path);
        return EXIT_FAILURE;
    }
    size_t count = 0;
    size_t line = 0;
    const enum app_read_status status = app_read_tasks(file, tasks, MAX_TASKS, &count, &line);
    (void)fclose(file); /* only read, so nothing can be lost */
    switch (status) {
    case APP_READ_OK:
        return print_due(tasks, count);
    case APP_READ_IO:
        (void)fprintf(stderr, "error: %s: cannot be read\n", path);
        break;
    case APP_READ_INVALID:
        (void)fprintf(
            stderr,
            "error: %s:%zu: needs a time such as 2026-01-05T09:00:00Z, a space, and a title\n",
            path, line);
        break;
    case APP_READ_FULL:
        (void)fprintf(stderr, "error: %s: more than %d tasks\n", path, MAX_TASKS);
        break;
    }
    return EXIT_FAILURE;
}
