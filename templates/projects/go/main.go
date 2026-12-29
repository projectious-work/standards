// Command starter-app lists the tasks of a JSON file that are due.
package main

import (
	"os"
	"time"

	"example.com/starter-app/internal/cli"
)

func main() {
	os.Exit(cli.Run(os.Args[1:], os.Getenv, time.Now(), os.Stdout, os.Stderr))
}
