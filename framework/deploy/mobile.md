# Mobile

| poc | personal | standard | production |
|---|---|---|---|
| Dev build | Internal testing track or sideload | Store release, staged rollout | + crash budget |

Features must respect: old app versions keep working against a new server; permissions asked when needed; works on a poor connection.
User's to-dos: developer account (paid, can take days), signing keys kept safely, store listing, privacy form. Start these early.
Rollback: releases cannot be recalled. Halt the rollout and ship a fix; keep risky parts behind a remote switch.
Verify: install the real artifact on a real device.
