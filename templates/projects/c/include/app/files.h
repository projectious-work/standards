/** @file
 * Reads tasks from a text file and validates them.
 */
#ifndef APP_FILES_H
#define APP_FILES_H

#include <stddef.h>
#include <stdio.h>

#include "app/tasks.h"

/** Result of reading a task file. */
enum app_read_status {
    APP_READ_OK,      /**< All lines were read. */
    APP_READ_IO,      /**< The file could not be read. */
    APP_READ_INVALID, /**< A line breaks the format; `line` names it. */
    APP_READ_FULL     /**< The file has more tasks than there is room for. */
};

/** Reads one task from each line: a point in time in UTC, a space, and a title.
 * @param file the open file; the caller closes it
 * @param tasks room for the tasks; the caller keeps ownership
 * @param capacity number of tasks that fit
 * @param[out] count number of tasks read
 * @param[out] line number of the last line read, from 1
 * @return what happened
 */
enum app_read_status app_read_tasks(FILE *file, struct app_task *tasks, size_t capacity,
                                    size_t *count, size_t *line);

#endif
