# Jobs, bots, data, ML

| poc | personal | standard | production |
|---|---|---|---|
| Local script | Scheduled job on one host | Managed scheduler + alerts | Queue, retries, monitoring |

Features must respect: safe to run twice; resumes after a crash; says when it last succeeded; pinned data and model versions.
User's to-dos: API tokens (by name), where data lives, compute budget and a cap.
Rollback: previous version and previous model or data snapshot. Verify: one run on a small sample with a known answer.
