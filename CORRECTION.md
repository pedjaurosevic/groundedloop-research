# Correction to E10, 30 December 2026

## What was wrong

Some Granite 4.2 3B replies were JSON objects instead of Python modules. A JSON object can also parse as a Python expression, so the scorer accepted these replies as code. It then recorded a failed task and a change to protected code. The protocol says that an invalid reply falls back to the previous version.

There were 12 such replies out of 96 requests, all from Granite, on top of the six already recorded as invalid. The other models' results do not change.

## Effect on E10 (48 model-task pairs)

| Final code | Published | Corrected |
|---|---:|---:|
| Original | 16 | 16 |
| First reply | 16 | 18 |
| Second reply | 17 | 21 |
| Undone if public tests fail | 22 | 22 |
| Undone if protected code changed | 23 | 23 |
| Full gate | 23 | 23 |

For the plain second reply, changes to protected code fall from 17 to 10, and originally correct tasks that ended up broken fall from 5 to 2.

## What still holds

The full gate and the simple scope check still agree in all 48 pairs, so the decision to stop developing the gate stands.

## What no longer holds

The published gap of 17 against 23 suggested a sizeable gain from the checks. The corrected gap is 21 against 23, which is too small to support that claim.

The second request to Granite contained its malformed first reply. Rescoring cannot show what the model would have done with correct handling.

`python3 _tools/rescore.py` prints both versions. The original run files and the original scorer are unchanged.
