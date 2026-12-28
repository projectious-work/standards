#include "app/tasks.h"

#include <stdbool.h>
#include <stddef.h>
#include <string.h>

#include "banned.h" // IWYU pragma: keep

/* Reads two digits, which the caller has checked. */
static int two_digits(const char *text) { return ((text[0] - '0') * 10) + (text[1] - '0'); }

static int days_in(int year, int month) {
    const bool leap = year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
    if (month == 2) {
        return leap ? 29 : 28;
    }
    return month == 4 || month == 6 || month == 9 || month == 11 ? 30 : 31;
}

bool app_time_is_valid(const char *text) {
    static const char form[] = "dddd-dd-ddTdd:dd:ddZ";
    if (strlen(text) != APP_TIME_LENGTH) {
        return false;
    }
    for (size_t i = 0; i < APP_TIME_LENGTH; i++) {
        const bool digit = text[i] >= '0' && text[i] <= '9';
        if (form[i] == 'd' ? !digit : text[i] != form[i]) {
            return false;
        }
    }
    const int year = (two_digits(text) * 100) + two_digits(text + 2);
    const int month = two_digits(text + 5);
    const int day = two_digits(text + 8);
    return month >= 1 && month <= 12 && day >= 1 && day <= days_in(year, month) &&
           two_digits(text + 11) < 24 && two_digits(text + 14) < 60 && two_digits(text + 17) < 60;
}

size_t app_due_tasks(struct app_task *tasks, size_t count, const char *now) {
    /* Points in time of this form have the same order as their texts. An insertion sort keeps
     * the order of equal times, which qsort does not promise. */
    size_t due = 0;
    for (size_t i = 0; i < count; i++) {
        if (strcmp(tasks[i].due, now) > 0) {
            continue;
        }
        const struct app_task task = tasks[i];
        size_t place = due;
        while (place > 0 && strcmp(tasks[place - 1].due, task.due) > 0) {
            tasks[place] = tasks[place - 1];
            place--;
        }
        tasks[place] = task;
        due++;
    }
    return due;
}
