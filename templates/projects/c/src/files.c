#include "app/files.h"

#include <ctype.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>

#include "app/tasks.h"
#include "banned.h" // IWYU pragma: keep

/* Reads the next line without its line break into `text`. A line that is longer than `size - 1`
 * bytes, or that holds a control character, gives a length of `size`. Returns false at the end. */
static bool read_line(FILE *file, char *text, size_t size, size_t *length) {
    int byte = getc(file);
    if (byte == EOF) {
        return false;
    }
    size_t used = 0;
    bool fits = true;
    for (; byte != EOF && byte != '\n'; byte = getc(file)) {
        if (iscntrl(byte) || used == size - 1) {
            fits = false;
        } else {
            text[used++] = (char)byte;
        }
    }
    text[used] = '\0';
    *length = fits ? used : size;
    return true;
}

static bool parse_line(char *text, size_t length, struct app_task *task) {
    const size_t title = APP_TIME_LENGTH + 1;
    if (length <= title || length > title + APP_TITLE_MAX || text[APP_TIME_LENGTH] != ' ') {
        return false;
    }
    text[APP_TIME_LENGTH] = '\0';
    if (!app_time_is_valid(text)) {
        return false;
    }
    memcpy(task->due, text, sizeof task->due);
    memcpy(task->title, text + title, length - title + 1);
    return true;
}

enum app_read_status app_read_tasks(FILE *file, struct app_task *tasks, size_t capacity,
                                    size_t *count, size_t *line) {
    char text[APP_TIME_LENGTH + 1 + APP_TITLE_MAX + 1];
    size_t length = 0;
    *count = 0;
    *line = 0;
    while (read_line(file, text, sizeof text, &length)) {
        ++*line;
        if (*count == capacity) {
            return APP_READ_FULL;
        }
        if (ferror(file)) {
            return APP_READ_IO;
        }
        if (!parse_line(text, length, &tasks[*count])) {
            return APP_READ_INVALID;
        }
        ++*count;
    }
    return ferror(file) ? APP_READ_IO : APP_READ_OK;
}
