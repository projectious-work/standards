// Package tasks holds the rules. It knows no files and no command line.
package tasks

import (
	"fmt"
	"slices"
	"time"
)

// Task is something to do until a point in time.
type Task struct {
	Title string
	Due   time.Time
}

// Source is where the tasks come from.
type Source interface {
	// Tasks returns all tasks, in any order.
	Tasks() ([]Task, error)
}

// Due returns the tasks that are due at now, the oldest first.
func Due(source Source, now time.Time) ([]Task, error) {
	all, err := source.Tasks()
	if err != nil {
		return nil, fmt.Errorf("reading the tasks: %w", err)
	}
	due := slices.DeleteFunc(slices.Clone(all), func(t Task) bool { return t.Due.After(now) })
	slices.SortStableFunc(due, func(a, b Task) int { return a.Due.Compare(b.Due) })
	return due, nil
}
