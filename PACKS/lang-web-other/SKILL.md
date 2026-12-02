---
id: pack-lang-web-other
name: Laravel/PHP, Rails/Ruby & Godot Pack
tier: pack
description: Practical patterns and verification workflows for PHP/Laravel, Ruby/Rails, and Godot/GDScript.
triggers: [php, laravel, ruby, rails, godot, gdscript]
---

# Laravel/PHP, Rails/Ruby & Godot Pack

## When to Use
Loaded on demand for PHP/Laravel, Ruby/Rails, or Godot/GDScript repositories.

## Core Practices
- **Laravel / PHP:** `declare(strict_types=1);`, FormRequest validation, explicit `$fillable` (prevent mass assignment), Policies for authz, eager-load relations (`with()`), reversible migrations.
- **Rails / Ruby:** Strong parameters, keep side effects out of ActiveRecord callbacks (prefer service objects + `ActiveRecord::Base.transaction`), pair model validations with DB unique/null constraints, keep CSRF protection intact.
- **Godot / GDScript:** Typed GDScript, "call down, signal up" decoupling, clean up freed node references (`is_instance_valid()`), headless test runs.

## Anti-Patterns
- `$guarded = []` with raw `$request->all()`, heavy ActiveRecord callbacks triggering hidden loops, N+1 ORM queries.

## Verification & Stop When
`php -l` + `php artisan test`/`phpunit` | `bundle exec rspec`/`rails test` | Godot headless tests pass (`> 0` executed).
