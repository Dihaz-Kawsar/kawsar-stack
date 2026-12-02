---
id: rule-cpp
name: C++ Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for C++.
---

# C++ Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Enforce RAII, `std::unique_ptr`/`std::shared_ptr`, and `const`-correctness; ban raw owning `new`/`delete`.
- Prevent undefined behavior (dangling refs, signed integer overflow, out-of-bounds access, uninitialized reads).

## Verification
- Compile with `-Wall -Wextra` + sanitizers (`-fsanitize=address,undefined`) + `ctest` (`> 0` executed).
