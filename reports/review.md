
# RTL Review Report

File: rtl/counter.v

## Verible Output

No lint issues found.

## Manual Review

Potential issue:

cnt = cnt + 1;

Recommended:

cnt <= cnt + 1;

Reason:
Use non-blocking assignment in sequential logic.
