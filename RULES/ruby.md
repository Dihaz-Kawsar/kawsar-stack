---
id: rule-ruby
name: Ruby & Rails Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for Ruby & Rails.
---

# Ruby & Rails Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Always enforce strong parameters, keep CSRF protection enabled, and pair model validations with DB unique/null constraints.
- Avoid hidden side effects in ActiveRecord callbacks; eager-load associations to prevent N+1 queries.

## Verification
- `bundle exec rspec` or `rails test` (`> 0` executed).
