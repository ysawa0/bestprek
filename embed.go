// Package bestprek embeds shared hook configurations for Go wrappers.
package bestprek

import _ "embed"

// DefaultReviveConfig is the bundled Revive policy used when a repo has no revive.toml.
//
//go:embed revive.toml
var DefaultReviveConfig []byte
