package cli_test

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"example.com/starter-app/internal/cli"
)

func run(variable string, args ...string) (code int, stdout, stderr string) {
	env := func(name string) string {
		if name == cli.FileVariable {
			return variable
		}
		return ""
	}
	var out, err bytes.Buffer
	code = cli.Run(args, env, time.Now(), &out, &err)
	return code, out.String(), err.String()
}

func write(t *testing.T, content string) string {
	t.Helper()
	path := filepath.Join(t.TempDir(), "tasks.json")
	if err := os.WriteFile(path, []byte(content), 0o600); err != nil {
		t.Fatal(err)
	}
	return path
}

func TestPrintsDueTasksOldestFirst(t *testing.T) {
	path := write(t, `[
		{"title": "Second", "due": "2020-01-02T09:00:00Z"},
		{"title": "Third", "due": "2020-01-02T11:00:00.75+02:00"},
		{"title": "First", "due": "2020-01-01T09:00:00Z"},
		{"title": "Far", "due": "2999-01-01T09:00:00Z"}
	]`)
	want := "2020-01-01T09:00:00Z  First\n2020-01-02T09:00:00Z  Second\n2020-01-02T09:00:00Z  Third\n"
	if code, stdout, stderr := run("", path); code != 0 || stdout != want {
		t.Errorf("code %d, stdout %q, stderr %q", code, stdout, stderr)
	}
}

func TestRefusesInvalidFiles(t *testing.T) {
	cases := map[string]string{
		"no zone":        `[{"title": "Report", "due": "2020-01-01T09:00:00"}]`,
		"30 February":    `[{"title": "Report", "due": "2020-02-30T09:00:00Z"}]`,
		"short hour":     `[{"title": "Report", "due": "2020-01-01T9:00:00Z"}]`,
		"comma":          `[{"title": "Report", "due": "2020-01-01T09:00:00,5Z"}]`,
		"large offset":   `[{"title": "Report", "due": "2020-01-01T09:00:00+24:00"}]`,
		"offset minutes": `[{"title": "Report", "due": "2020-01-01T09:00:00+01:60"}]`,
		"two lines":      `[{"title": "a\nb", "due": "2020-01-01T09:00:00Z"}]`,
		"number":         `[{"title": "Report", "due": 1577869200}]`,
		"empty title":    `[{"title": "", "due": "2020-01-01T09:00:00Z"}]`,
		"no due":         `[{"title": "Report"}]`,
		"unknown field":  `[{"title": "Report", "due": "2020-01-01T09:00:00Z", "done": ""}]`,
		"other case":     `[{"Title": "Report", "due": "2020-01-01T09:00:00Z"}]`,
		"no list":        `null`,
		"text after it":  `[] []`,
		"not JSON":       `tasks`,
		"year too small": `[{"title": "Report", "due": "0001-01-01T00:00:00+01:00"}]`,
	}
	for name, content := range cases {
		t.Run(name, func(t *testing.T) {
			code, stdout, stderr := run("", write(t, content))
			if code != 1 || stdout != "" || !strings.Contains(stderr, "tasks.json: not valid") {
				t.Errorf("code %d, stdout %q, stderr %q", code, stdout, stderr)
			}
		})
	}
}

func TestMissingFile(t *testing.T) {
	if code, _, stderr := run("", "none.json"); code != 1 || !strings.Contains(stderr, "none.json") {
		t.Errorf("code %d, stderr %q", code, stderr)
	}
}

func TestFileFromTheEnvironment(t *testing.T) {
	if code, stdout, stderr := run(write(t, "[]")); code != 0 || stdout != "" {
		t.Errorf("code %d, stdout %q, stderr %q", code, stdout, stderr)
	}
}

func TestUsageErrors(t *testing.T) {
	for _, args := range [][]string{{}, {"one", "two"}, {"-unknown"}} {
		if code, _, _ := run("", args...); code != 2 {
			t.Errorf("%q: code %d", args, code)
		}
	}
}
