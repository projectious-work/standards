// Package files reads tasks from a JSON file and validates them.
package files

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"time"

	"example.com/starter-app/internal/tasks"
)

// ErrInvalid reports a task file that breaks the format.
var ErrInvalid = errors.New("not valid")

// JSON is a task source in one JSON file.
type JSON struct {
	Path string
}

// Tasks returns the tasks of the file. The file is read on each call.
func (j JSON) Tasks() (_ []tasks.Task, err error) {
	file, err := os.Open(j.Path)
	if err != nil {
		return nil, fmt.Errorf("opening the task file: %w", err)
	}
	defer func() { err = errors.Join(err, file.Close()) }()

	// A map instead of a struct, because encoding/json ignores the case of field names.
	var records []map[string]string
	decoder := json.NewDecoder(file)
	if err := decoder.Decode(&records); err != nil {
		return nil, fmt.Errorf("%s: %w: %w", j.Path, ErrInvalid, err)
	}
	if records == nil {
		return nil, fmt.Errorf("%s: %w: needs a list", j.Path, ErrInvalid)
	}
	if _, err := decoder.Token(); !errors.Is(err, io.EOF) {
		return nil, fmt.Errorf("%s: %w: text after the list", j.Path, ErrInvalid)
	}
	result := make([]tasks.Task, 0, len(records))
	for i, record := range records {
		task, err := parse(record)
		if err != nil {
			return nil, fmt.Errorf("%s: %w: %d: %w", j.Path, ErrInvalid, i, err)
		}
		result = append(result, task)
	}
	return result, nil
}

func parse(record map[string]string) (tasks.Task, error) {
	const fields = 2
	if _, ok := record["due"]; !ok || record["title"] == "" || len(record) != fields {
		return tasks.Task{}, errors.New("needs exactly a title that is not empty, and due")
	}
	var due time.Time
	if err := due.UnmarshalText([]byte(record["due"])); err != nil {
		return tasks.Task{}, fmt.Errorf("due: %w", err)
	}
	due = due.UTC().Truncate(time.Second)
	if due.Year() < 1 {
		return tasks.Task{}, errors.New("due: is before the year 1")
	}
	return tasks.Task{Title: record["title"], Due: due}, nil
}
