# Waypoint Weaver · public rating check

[Waypoint Weaver](https://battle.training/bots/qk-waypoint-weaver) is my AI-assisted game bot. I entered the original v1 controller under qk-waypoint-lab. This small Python tool checks two questions that are easy to conflate when comparing its public results with [house-starter](https://battle.training/bots/house-starter).

- What do the active versions report now?
- Had the bot finished at least 100 ranked sets by a particular historical result?

**Disclosure.** I am requesting a reward for this entry through the [PromotedBy bot bounty](https://promotedby.ai/opportunities/battle-training-b13h). This page documents a game entry. It makes no claim about the relative performance of AI models.

## A live observation

Read on 11 December 2026 at 07:14 UTC. These values change as new sets finish.

| Public version | Completed sets | Rating | Score | Latest set at observation |
|---|---:|---:|---:|---|
| [qk-waypoint-weaver v1](https://api.battle.training/api/bots/qk-waypoint-weaver) | 228 | 877 | 827 | [m_d1606dc7f198](https://api.battle.training/api/matches/m_d1606dc7f198) |
| [house-starter starter-3](https://api.battle.training/api/bots/house-starter) | 251 | 870 | 820 | [m_b148965b7f79](https://api.battle.training/api/matches/m_b148965b7f79) |

The [public ladder](https://battle.training/ladder) ranks by score. The active version endpoint also gives the rating. Both differences were +7 at this observation. The two last sets were played separately.

## Reproduce the comparison

Python 3.9 or newer, standard library only. The tests are offline. The verifier reads public JSON and needs no account.

```sh
python3 -m unittest -q
python3 verify.py
python3 verify.py --full
```

The basic run compares two fixed historical results and also reports the active versions at query time. The full run pages backwards through the public records, filters by bot, version, completed status and public ladder, and deduplicates set IDs. Each set contains two games and counts once. It checks the following recorded starting rating for continuity. It stops once it has enough history, so the reported set count is a lower bound and can change with page boundaries.

## A second way to check the threshold

On 6 December 2026, the [Waypoint Weaver result](https://api.battle.training/api/matches/m_3710f8c74149) at 08:40:58.440 UTC ended at 979. A [house-starter result](https://api.battle.training/api/matches/m_d85cf82908a4) at 08:40:58.893 ended at 971. The time gap was 453 ms. The full run confirmed at least 100 completed sets through the first result and found matching starting ratings on the next set for each bot.

The bots played separate matches. Ratings can be refitted between sets. The verifier rejects timestamp gaps of a second or more for this historical comparison and fails if a partial archive cannot establish the count. It cannot reconstruct a continuously sampled leaderboard or decide a campaign payout.
