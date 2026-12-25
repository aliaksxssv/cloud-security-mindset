#!/usr/bin/env bash
# This repository is a public template. Fails when a tracked file looks like it holds private data.
set -uo pipefail
cd "$(dirname "$0")/.."
status=0

check() { # name, extended regular expression
  local hits
  hits=$(git grep -nIE -e "$2" -- . ':!scripts/check-private-data.sh')
  local code=$?
  if [ "$code" -gt 1 ]; then echo "check failed: $1"; status=1; fi
  if [ -n "$hits" ]; then
    # file and line only: the match itself may be a secret
    echo "$1:"; echo "$hits" | cut -d: -f1,2 | sed 's/^/  /'; status=1
  fi
}

check 'AWS account id'   '(^|[^0-9.])[0-9]{12}([^0-9]|$)'
check 'AWS access key'   '(AKIA|ASIA)[0-9A-Z]{16}'
check 'token'            '(ghp_|gho_|github_pat_|xox[abp]-|sk-ant-|AIza)[A-Za-z0-9_-]{10,}|Bearer [A-Za-z0-9._-]{20,}'
check 'private key'      'BEGIN [A-Z ]*PRIVATE KEY'
check 'local path'       '(/Users/|/home/|C:\\Users\\)[A-Za-z0-9._-]+'
check 'email address'    '[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}'

# Notes and results stay local: only the structure of memory/ is tracked
notes=$(git ls-files memory | grep -vE '(README\.md|\.gitkeep)$')
if [ -n "$notes" ]; then echo 'tracked notes:'; echo "$notes" | sed 's/^/  /'; status=1; fi

[ "$status" -eq 0 ] && echo 'no private data found'
exit "$status"
