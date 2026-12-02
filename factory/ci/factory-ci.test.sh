#!/bin/sh
# factory/ci/factory-ci.test.sh: self-check for the factory-ci.yml template (sync.sh copies only the
# .yml into a project, so this test stays here). It reads the template with python3's yaml and checks
# the gate's shape: Linux only, watane pinned, the wasm target on stable before the gate, plan-only
# PRs still fast. Then it runs the install step's own script against a fake release (a fake curl,
# rustup and tar archive) and checks that a bad checksum stops it.
HERE=$(cd "$(dirname "$0")" && pwd) T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
Y=$HERE/factory-ci.yml FAIL=0
ok() { echo "ok   $1"; }
bad() { echo "FAIL $1"; [ -z "${2:-}" ] || echo "$2" | sed 's/^/     /'; FAIL=1; }
q() {  # <python expression over w (the workflow) and g (its gate job)>: prints the result
  python3 -I -c 'import sys, yaml
w = yaml.safe_load(open(sys.argv[1])); g = w["jobs"]["gate"]
steps = g["steps"]; byname = {s.get("name"): s for s in steps}
print(eval(sys.argv[2]))' "$Y" "$1"
}
is() {  # <name> <want> <expression>
  got=$(q "$3" 2>&1); if [ "$got" = "$2" ]; then ok "$1"; else bad "$1" "want $2, got $got"; fi
}

is "jobs: scope and gate, nothing dropped" "['gate', 'scope']" 'sorted(w["jobs"])'
is "no job runs on macOS" "False" '"macos" in str([j["runs-on"] for j in w["jobs"].values()])'
is "gate runs on ubuntu-latest" "ubuntu-latest" 'g["runs-on"]'
is "gate still needs scope and never skips on its failure" "scope|\${{ !cancelled() }}" 'g["needs"] + "|" + g["if"]'
is "plan-only: one echo step runs" "1" 'sum(1 for s in steps if s.get("if") == "needs.scope.outputs.code == '"'"'false'"'"'")'
is "every other step is off for plan-only" "True" 'all("needs.scope.outputs.code != '"'"'false'"'"'" in s["if"] for s in steps if s.get("name") != "Planning files only")'
INSTALL='[s for s in steps if "WATANE_VERSION" in s.get("env", {})][0]'
is "watane pinned to 0.1.3" "0.1.3" "$INSTALL[\"env\"][\"WATANE_VERSION\"]"
is "install only for a mod (wit/world.wit)" "True" "\"hashFiles('wit/world.wit')\" in $INSTALL[\"if\"]"
is "install before gate" "True" "steps.index($INSTALL) < steps.index(byname[\"gate\"])"
is "gate step reads the config's gate" "True" '"factory/config.toml" in byname["gate"]["run"]'
is "no aarch64-apple-darwin left" "False" '"apple-darwin" in open(sys.argv[1]).read()'

# Run the install step against a fake release.
q "$INSTALL[\"run\"]" >"$T/install.sh" || bad "install step has a run script"
V=$(q "$INSTALL[\"env\"][\"WATANE_VERSION\"]")
N=watane-$V-x86_64-unknown-linux-gnu
mkdir -p "$T/rel/$N/bin" "$T/bin" "$T/tmp"
for b in watane watane-dev watane-node; do printf '#!/bin/sh\necho %s\n' "$b" >"$T/rel/$N/bin/$b"; chmod +x "$T/rel/$N/bin/$b"; done
(cd "$T/rel" && tar czf "$N.tar.gz" "$N" && rm -r "$N" && sha256sum "$N.tar.gz" >SHA256SUMS \
  && echo "0000000000000000000000000000000000000000000000000000000000000000  watane-$V-aarch64-apple-darwin.tar.gz" >>SHA256SUMS)
cat >"$T/bin/curl" <<'EOF'
#!/bin/sh
# fake curl: each -O URL is served from $REL by its basename into the current folder; logs the URLs.
while [ $# -gt 0 ]; do
  case $1 in -O) shift; echo "$1" >>"$LOG"; cp "$REL/${1##*/}" . || exit 22 ;; esac; shift
done
EOF
cat >"$T/bin/rustup" <<'EOF'
#!/bin/sh
echo "rustup $*" >>"$LOG"
EOF
chmod +x "$T/bin/curl" "$T/bin/rustup"
run_install() {
  rm -rf "$T/tmp" && mkdir -p "$T/tmp" && : >"$T/log" && : >"$T/path"
  OUT=$(cd "$T" && PATH=$T/bin:$PATH REL=$T/rel LOG=$T/log RUNNER_TEMP=$T/tmp GITHUB_PATH=$T/path \
    WATANE_VERSION=$V bash -e "$T/install.sh" 2>&1); RC=$?
}
run_install
if [ $RC = 0 ]; then ok "install passes on a good release"; else bad "install passes on a good release" "$OUT"; fi
P=$(head -1 "$T/path")
if [ "$P" = "$T/tmp/$N/bin" ] && [ "$("$P/watane-dev")" = watane-dev ]; then ok "watane-dev on GITHUB_PATH"
else bad "watane-dev on GITHUB_PATH" "path: $P"; fi
if grep -qx "https://github.com/civic-tech-pioneer/watane/releases/download/v$V/$N.tar.gz" "$T/log" \
   && grep -qx "https://github.com/civic-tech-pioneer/watane/releases/download/v$V/SHA256SUMS" "$T/log"; then
  ok "archive and SHA256SUMS from the v$V release"; else bad "archive and SHA256SUMS from the v$V release" "$(cat "$T/log")"; fi
if grep -qx "rustup target add wasm32-wasip2 --toolchain stable" "$T/log"; then ok "wasm32-wasip2 added to stable"
else bad "wasm32-wasip2 added to stable" "$(cat "$T/log")"; fi

(cd "$T/rel" && sed -i "s/^[0-9a-f]\{64\}  $N/1111111111111111111111111111111111111111111111111111111111111111  $N/" SHA256SUMS)
run_install
if [ $RC != 0 ] && [ ! -s "$T/path" ]; then ok "a checksum mismatch stops the install"
else bad "a checksum mismatch stops the install" "rc $RC, path $(cat "$T/path")"; fi
(cd "$T/rel" && grep -v "  $N" SHA256SUMS >s && mv s SHA256SUMS)
run_install
if [ $RC != 0 ] && [ ! -s "$T/path" ]; then ok "an archive missing from SHA256SUMS stops the install"
else bad "an archive missing from SHA256SUMS stops the install" "rc $RC, path $(cat "$T/path")"; fi
exit $FAIL
