---
id: rule-php
name: PHP & Laravel Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for PHP & Laravel.
---

# PHP & Laravel Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Start files with `declare(strict_types=1);`; use parameterized queries/ORM, explicit `$fillable` (no mass-assignment), and FormRequest/Policy validation.
- Prevent N+1 ORM queries via eager loading (`with()`).

## Verification
- `php -l` + `php artisan test` / `phpunit` (`> 0` executed).
