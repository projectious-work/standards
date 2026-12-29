// Package cli wires the file to the rules and prints the result.
package cli

import (
	"errors"
	"flag"
	"fmt"
	"io"
	"time"

	"example.com/starter-app/internal/files"
	"example.com/starter-app/internal/tasks"
)

const (
	program = "starter-app"
	// FileVariable is the environment variable that names the file if no argument does.
	FileVariable = "STARTER_APP_FILE"
)

const (
	exitError = 1
	exitUsage = 2
)

// Run prints the tasks that are due at now and returns the exit code.
func Run(args []string, env func(string) string, now time.Time, stdout, stderr io.Writer) int {
	flags := flag.NewFlagSet(program, flag.ContinueOnError)
	flags.SetOutput(stderr)
	if err := flags.Parse(args); err != nil {
		if errors.Is(err, flag.ErrHelp) {
			return 0
		}
		return exitUsage
	}
	path := flags.Arg(0)
	if path == "" {
		path = env(FileVariable)
	}
	if path == "" || flags.NArg() > 1 {
		_, _ = fmt.Fprintf(stderr, "usage: %s <file>  (default: $%s)\n", program, FileVariable)
		return exitUsage
	}
	due, err := tasks.Due(files.JSON{Path: path}, now)
	if err != nil {
		_, _ = fmt.Fprintln(stderr, "error:", err)
		return exitError
	}
	for _, task := range due {
		if _, err := fmt.Fprintf(stdout, "%s  %s\n", task.Due.UTC().Format(time.RFC3339), task.Title); err != nil {
			return exitError
		}
	}
	return 0
}
