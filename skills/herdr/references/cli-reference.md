# Herdr CLI Reference & Recipes

Load this file only when running inside a Herdr-managed pane (`HERDR_ENV=1`) and you need exact `herdr` CLI commands, recipes, or output-format notes.

## Tab Management

```bash
herdr tab list --workspace 1
herdr tab create --workspace 1                    # default numbered tab name
herdr tab create --workspace 1 --label "logs"     # create and name in one step
herdr tab rename 1:2 "logs"
herdr tab focus 1:2
herdr tab close 1:2
```

## Read Another Pane

```bash
herdr pane read 1-1 --source recent --lines 50
```

- `--source visible`: current viewport.
- `--source recent`: recent scrollback as rendered.
- `--source recent-unwrapped`: recent terminal text with soft wraps joined (matches what `pane wait-output --source recent` searches).
- `--format ansi` / `--ansi`: rendered ANSI snapshot for TUI feedback loops.

## Split a Pane and Run a Command

```bash
NEW_PANE=$(herdr pane split 1-2 --direction right --no-focus | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["pane"]["pane_id"])')
herdr pane run "$NEW_PANE" "npm run dev"
# split downward:
herdr pane split 1-2 --direction down --no-focus
```

## Wait for Output or Agent Status

```bash
herdr pane wait-output 1-3 --match "ready on port 3000" --timeout 30000
herdr pane wait-output 1-3 --match "server.*ready" --regex --timeout 30000
herdr agent wait 1-1 --until done --timeout 60000
```

- `pane wait-output` exits `1` on timeout and matches unwrapped recent terminal text.
- `agent wait` uses the same `done` / `idle` distinction the UI shows.

## Send Text or Keys

```bash
herdr pane send-text 1-1 "hello"     # text without Enter
herdr pane send-keys 1-1 Enter       # key press
herdr pane run 1-1 "echo hello"      # text + real Enter in one request
```

## Workspace Management & Closing Panes

```bash
herdr workspace create --cwd /path/to/project
herdr workspace create --cwd /path/to/project --label "api server"
herdr workspace create --no-focus
herdr workspace focus 2
herdr workspace rename 1 "api server"
herdr workspace close 2
herdr pane close 1-3
```

## Recipes

### Run a server / tests in a sibling pane and wait

```bash
NEW_PANE=$(herdr pane split 1-2 --direction right --no-focus | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["pane"]["pane_id"])')
herdr pane run "$NEW_PANE" "npm run dev"
herdr pane wait-output "$NEW_PANE" --match "ready" --timeout 30000
herdr pane read "$NEW_PANE" --source recent --lines 20
```

```bash
herdr pane split 1-2 --direction down --no-focus
herdr pane run 1-3 "cargo test"
herdr pane wait-output 1-3 --match "test result" --timeout 60000
herdr pane read 1-3 --source recent --lines 30
```

### Coordinate with or spawn another agent

```bash
herdr pane list
herdr pane read 1-1 --source recent --lines 80
herdr agent wait 1-1 --until done --timeout 120000
herdr pane read 1-1 --source recent --lines 100
```

```bash
herdr pane split 1-2 --direction right --no-focus
herdr pane run 1-3 "claude"
herdr pane wait-output 1-3 --match ">" --timeout 15000
herdr pane run 1-3 "review the test coverage in src/api/"
```

## Output & Behavior Notes

- `workspace *`, `tab *`, `pane list/get/split/wait-output`, and `agent wait` print JSON on success.
- `pane read` prints plain text (or ANSI with `--ansi`); `pane send-text`, `pane send-keys`, and `pane run` print nothing on success.
- Response ID fields: `workspace create` → `result.workspace`, `result.tab`, `result.root_pane`; `tab create` → `result.tab`, `result.root_pane`; `pane split` → `result.pane.pane_id`.
- Use `pane read` for existing output, `pane wait-output` for future output.
- `--no-focus` keeps your current terminal context focused.
- Raw protocol docs: https://herdr.dev/docs/socket-api/
