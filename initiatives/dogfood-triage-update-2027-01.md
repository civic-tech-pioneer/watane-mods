# First update of the five mods (January 2027)

For a person who has Attitudes, Rating, Ranking, Deliberation or Triage installed. Put together from the five release texts that were approved in review (`design/LOG.md` of each mod); where the two differ, the mod's own text and page decide. Published 2027-01-02.

| Mod | From | To |
|---|---|---|
| Attitudes | 0.2.0 | 0.2.1 |
| Rating | 0.3.0 | 0.3.1 |
| Ranking | 0.2.0 | 0.2.1 |
| Deliberation | 0.2.0 | 0.2.1 |
| Triage | 0.2.0 | 0.3.0 |

## What did not work, and now does

Installed from a publisher, Rating, Ranking, Deliberation and Triage could not make anything: "Kind not owned." After this update they can. Attitudes worked already.

## How to update

**Do you have mods you built yourself (Attitudes, Rating, Ranking, Deliberation, Triage or the mods they use)? Remove those first, and choose to keep their data.** If the published ones come first, the links to Attitudes lead to "not found", and removing your own builds afterwards does not repair that.

Then, in the watane app:
1. Choose **Add mod**.
2. Paste the install link of Triage, also when Triage is already installed.
3. Choose **Continue**. watane installs or updates the other four along with it. For an update it asks nothing.

The window gives no message afterwards: you see that it worked by the new version numbers in the table above. If you publish these mods yourself, the Updates page keeps saying "Nothing needs you"; use the steps above.

You can also do it with one link per mod: **Attitudes first, then Rating, Ranking and Deliberation, then Triage.** The new mods do not start with the old Attitudes. If you start with another one, watane installs the newer ones it needs along with it, when it can find them. If it cannot, the update is refused and names what is missing; nothing is lost.

## What to do once

**If you installed the mods from a publisher:** make your first board in Triage. It asks for approval three times, each time on the Attitudes page:
1. Rating, Ranking and Triage together.
2. What Rating and Ranking need in addition.
3. Deliberation, after your first score: "Top, tested" on the board asks for it. Then press "Test the top again".

These approvals include everything; you need no "Let it state as you".

**If you want Claude to rate and compare for you:** approving access is not enough.
1. In watane's Settings, choose Claude Code. You must be signed in to it (`claude auth login` in a terminal).
2. In the manager of the agent harness, save two profiles, `rater` and `comparer`, and allow Attitudes to use both.
3. On the Attitudes page, turn on the four agent roles for the space of your board.
If Claude stops working after an update of Claude Code, choose it again in Settings.

**If you want Jev to judge (System One):** store the key as `jev.key` in Vault, and add a route in Gateway: host `api.typesafe.ai`, header `Authorization`, value `Bearer {jev.key}`. This has not been tried yet with the published mods.
Vault 0.2.0 shows "That did not work" when its permission to read `WATANE_VAULT_` variables is off, and it is off after an install. Turn that permission on in Vault's details in the manager; restarting does not help. A repair is being made.

**If you go from mods you built yourself to the published ones:** these are separate mods to watane, each with its own data. The published ones start empty: what you made with your own builds does not move along, and neither do the keys you gave your own Vault. Kept data is there again when you install your own builds again.

**If you made boards, scales, rankings or questions with mods you built yourself, and update those with a newer build of your own:** all of it stays. Then, for each space:
- On Attitudes, choose "Let it state as you" for Rating and for Ranking, and for Deliberation if you had approved it to write there. Until then their pages refuse your scores, choices and stances, say so, and save nothing.
- Approve Deliberation when "Top, tested" on your board asks for it.
- Go through the drafts that still wait on Attitudes. **If you confirm an old draft after giving a newer score, choice or stance, the old one replaces the newer one.** Drop what is out of date. The list does not show titles or dates yet, so if you are not sure which draft is which, leave it waiting: a draft that waits changes nothing.

## What is different

- What you score, choose or state on a mod's own page counts at once. You no longer confirm it on Attitudes, except in shared spaces.
- The order on an older board can shift once, the first time you open it. Triage's order value for a score you had confirmed, and its "holds up" values, now count without your confirming them, marked as triage's. Under "People first", the default, what you compared, pinned or confirmed yourself still wins. "People and agents" counts both.
- The pages show who stated something, and which mod it came from.
- A board keeps a status for each item and what it waits for; done items leave the order.
- To stop a mod from stating as you, withdraw its access in that space on Attitudes. That takes away all of its access there; approving it again gives the consent again.

## For makers of mods

Mods built for the published Attitudes, Rating, Ranking and Deliberation keep working unchanged. Triage's records gained fields: a mod built for Triage 0.2.0 cannot read those of 0.3.0. The new calls are listed in each mod's `design/LOG.md`.
