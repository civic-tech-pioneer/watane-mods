# demo

`demo/up.py` is the one command for the integrated demo; its docstring says how to run it.
`demo/test_up.py` unit-tests its kept-home steps with the app mocked
(`python3 -m unittest discover -s demo -p 'test_*.py'`), which runs anywhere; the demo itself runs
only on a Mac.

## Known limits

- **The approval loop approves any consent the app shows.** While `up.py` waits on an install or
  on the agent manager, it answers each consent window the app puts up with Approve, without
  checking that the question is the one it caused. A request that overlaps it (another mod asking
  for a signature, say) is approved too. This holds only for the driver build `up.py` starts
  explicitly, in its own home (`$WATANE_DEMO/home`), never for your own watane app or home; do not
  use that app for anything else while `up.py` runs. Accepted in PR #48's review (round 1).
- **The grant retry approves what this demo's mods declare.** When triage's board meets
  `not_granted`, `up.py` approves, in that space, exactly what each mod it installed declared and
  enables those mods' roles; another mod's declarations are left for you to approve.
