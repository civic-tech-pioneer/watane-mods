"""factory/ci/run-gate.py: run the gate job of a factory-ci.yml in a Linux cloud, like a runner would,
in a mod checkout (S281 used it to prove the Linux gate on system-one). Not copied by sync.sh.

Usage: python3 -I factory/ci/run-gate.py <workflow.yml> <mod dir> <runner temp>
`uses:` steps (checkout) are skipped: the mod dir is the checkout. scope's output is taken as
code=true (a code change). GITHUB_PATH lines are prepended to PATH for later steps, as a runner does.
"""
import os, re, subprocess, sys, yaml

wf, mod, tmp = sys.argv[1:4]
gate = yaml.safe_load(open(wf))["jobs"]["gate"]
os.makedirs(tmp, exist_ok=True)
gpath = os.path.join(tmp, "github_path")
open(gpath, "w").close()
env = dict(os.environ, RUNNER_TEMP=tmp, GITHUB_PATH=gpath, GITHUB_ENV=os.path.join(tmp, "github_env"))


def cond(expr):
    if expr is None:
        return True
    e = expr.replace("needs.scope.outputs.code != 'false'", "True")
    e = e.replace("needs.scope.outputs.code == 'false'", "False")
    e = re.sub(r"hashFiles\('([^']+)'\) != ''", lambda m: str(os.path.exists(os.path.join(mod, m.group(1)))), e)
    return eval(e.replace("&&", " and ").replace("||", " or "))


print(f"runs-on: {gate['runs-on']}", flush=True)
for s in gate["steps"]:
    name = s.get("name") or s.get("uses")
    if not cond(s.get("if")):
        print(f"::skip:: {name}", flush=True)
        continue
    if "uses" in s:
        print(f"::skip (uses, the clone stands in):: {name}", flush=True)
        continue
    print(f"::step:: {name}", flush=True)
    extra = open(gpath).read().split()
    senv = dict(env, **{k: str(v) for k, v in (s.get("env") or {}).items()})
    senv["PATH"] = os.pathsep.join(list(reversed(extra)) + [env["PATH"]])
    rc = subprocess.run(["bash", "-e", "-c", s["run"]], cwd=mod, env=senv).returncode
    print(f"::end:: {name}: exit {rc}", flush=True)
    if rc != 0:
        sys.exit(rc)
print("::gate job passed::")
