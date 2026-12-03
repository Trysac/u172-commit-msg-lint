# Enforcing the rules in your own commit-msg hook

This skill never installs a hook. If the user wants one, they can create `.git/hooks/commit-msg`
in their repository themselves, make it executable, and point it at the script they copied:

```sh
#!/bin/sh
# .git/hooks/commit-msg  (runs with the message file path as $1)
exec python3 path/to/skill/scripts/commit_lint.py "$1"
```

Exit code 1 blocks the commit and prints the findings. Add `--fix` to rewrite the message
automatically when a safe suggestion exists. Remind the user that hooks are local to each clone;
a team convention also needs a check in CI.
