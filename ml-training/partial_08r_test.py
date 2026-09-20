#!/usr/bin/env python3
"""
Taking profit at 0.8R (half off, or all of it) vs the live 1R rule and vs holding.
Pre-declared in docs/research/break-even-stop.md (addendum, committed BEFORE this ran).

Run:  python3 partial_08r_test.py
"""
import break_even_test as BE

# 'B be@1R' is kept because main() reads its `armed` / `be_exit` columns for the diagnostics.
BE.POLICIES = {
    'A hold': dict(),
    'B be@1R': dict(be_trigger_r=1.0),
    'D live: 1R half off': dict(be_trigger_r=1.0, be_partial=0.5),
    'E 0.8R half off': dict(be_trigger_r=0.8, be_partial=0.5),
    'F 0.8R full exit': dict(be_trigger_r=0.8, be_partial=1.0),
}

if __name__ == '__main__':
    BE.main()
