package tasks_test

import (
	"testing"
	"time"

	"github.com/google/go-cmp/cmp"

	"example.com/starter-app/internal/tasks"
)

type fixed []tasks.Task

func (f fixed) Tasks() ([]tasks.Task, error) { return f, nil }

func TestDueReturnsOldestFirst(t *testing.T) {
	now := time.Date(2026, 1, 5, 12, 0, 0, 0, time.UTC)
	exact := tasks.Task{Title: "now", Due: now}
	old := tasks.Task{Title: "old", Due: now.Add(-time.Hour)}
	later := tasks.Task{Title: "later", Due: now.Add(time.Second)}

	got, err := tasks.Due(fixed{exact, later, old}, now)
	if err != nil {
		t.Fatal(err)
	}
	if diff := cmp.Diff([]tasks.Task{old, exact}, got); diff != "" {
		t.Errorf("Due (-want +got):\n%s", diff)
	}
}
