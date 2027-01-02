#!/bin/bash
# Prints the changes of a version from changelog.txt as Markdown, for the GitHub release: scripts/release_notes.sh 0.0.104

set -eo pipefail

cd "$(dirname "$0")/.."

# GitHub shows every line break of a release, so the wrapped lines are joined
awk -v version="${1#v}" '
	/^\[B\]/ { found = $1 == "[B]v" version "[/B]"; next }
	!found || !NF { next }
	sub(/^ - /, "- ") { printf "%s%s", (printed ? "\n" : ""), $0; printed = 1; next }
	{ sub(/^ +/, " "); printf "%s", $0 }
	END {
		if (!printed) {
			print "No changes of " version " in changelog.txt" > "/dev/stderr"
			exit 1
		}
		print ""
	}
' changelog.txt
