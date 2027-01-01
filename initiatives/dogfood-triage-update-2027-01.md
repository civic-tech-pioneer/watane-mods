# First update of the five mods (January 2027)

For a person who has Attitudes, Rating, Ranking, Deliberation or Triage installed. Put together from the five release texts that were approved in review (`design/LOG.md` of each mod); where the two differ, the mod's own text and page decide. Not published yet: publishing is the product owner's step.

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

**Attitudes first, then Rating, Ranking and Deliberation, then Triage.** The new mods do not start with the old Attitudes. If you start with another one, watane installs the newer ones it needs along with it, when it can find them. If it cannot, the update is refused and names what is missing; nothing is lost.

## What to do once

**If you installed the mods from a publisher:** make your first board in Triage. It asks for approval three times, each time on the Attitudes page:
1. Rating, Ranking and Triage together.
2. What Rating and Ranking need in addition.
3. Deliberation, after your first score: "Top, tested" on the board asks for it. Then press "Test the top again".

These approvals include everything; you need no "Let it state as you".

**If you go from mods you built yourself to the published ones:** these are separate mods to watane, each with its own data. The published ones start empty: what you made with your own builds does not move along. If you remove your own builds, choose to keep their data; the published mods do not show it.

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
