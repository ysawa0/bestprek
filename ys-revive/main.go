// Run revive with the repository's revive.toml or bestprek's bundled default policy.
package main

import (
	"errors"
	"log"
	"os"
	"os/exec"
	"strings"

	"github.com/ysawa0/bestprek"
)

func main() {
	os.Exit(run(os.Args[1:]))
}

func run(args []string) int {
	log.SetFlags(0)
	finalArgs, cleanup, err := resolveArgs(args)
	if err != nil {
		log.Print(err)
		return 1
	}
	defer cleanup()

	command := exec.Command("revive", finalArgs...)
	command.Stdout = os.Stdout
	command.Stderr = os.Stderr
	if err := command.Run(); err != nil {
		var exitErr *exec.ExitError
		if errors.As(err, &exitErr) {
			return exitErr.ExitCode()
		}
		log.Print(err)
		return 1
	}
	return 0
}

func resolveArgs(args []string) ([]string, func(), error) {
	noop := func() {}
	if hasConfigFlag(args) {
		return args, noop, nil
	}
	if _, err := os.Stat("revive.toml"); err == nil {
		return append([]string{"-config", "revive.toml"}, args...), noop, nil
	}
	tmp, err := os.CreateTemp("", "bestprek-revive-*.toml")
	if err != nil {
		return nil, noop, err
	}
	name := tmp.Name()
	cleanup := func() { _ = os.Remove(name) }
	if _, err := tmp.Write(bestprek.DefaultReviveConfig); err != nil {
		_ = tmp.Close()
		cleanup()
		return nil, noop, err
	}
	if err := tmp.Close(); err != nil {
		cleanup()
		return nil, noop, err
	}
	return append([]string{"-config", name}, args...), cleanup, nil
}

func hasConfigFlag(args []string) bool {
	for _, arg := range args {
		if arg == "-config" || arg == "--config" ||
			strings.HasPrefix(arg, "-config=") || strings.HasPrefix(arg, "--config=") {
			return true
		}
	}
	return false
}
