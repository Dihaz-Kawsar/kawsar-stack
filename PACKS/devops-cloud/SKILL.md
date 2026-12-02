---
id: pack-devops-cloud
name: Containers, Kubernetes, Terraform & Cloud Pack
tier: pack
description: Production Dockerfiles, Kubernetes manifests, Terraform IaC, CI/CD hygiene, shell safety, and cloud IAM security.
triggers: [docker, kubernetes, k8s, terraform, deploy, ci, cd, cloud, iam, infra]
---

# Containers, Kubernetes, Terraform & Cloud Pack

## When to Use
Writing Dockerfiles, Kubernetes manifests, Terraform modules, CI/CD pipelines, or deployment scripts.

## Core Practices
- **Docker:** Multi-stage builds, pinned base versions/digests, non-root `USER`, minimal `.dockerignore`, explicit `HEALTHCHECK`, zero secrets baked into layers.
- **Kubernetes:** Set CPU/memory `requests` and `limits`, liveness/readiness probes, `runAsNonRoot: true`, drop unneeded Linux capabilities, read-only rootfs where feasible.
- **Terraform:** Remote state with locking, least-privilege IAM (no `*` wildcards), always inspect `terraform plan` before apply.
- **CI/CD & Shell Safety:** Pin third-party CI actions to full commit SHAs, set minimal `permissions:`, start bash scripts with `set -euo pipefail`, quote all variables (`"$var"`), and verify rollback paths.

## Anti-Patterns
- `:latest` tags in prod, `chmod 777`, hardcoded secrets in workflow YAML, unquoted shell globs.

## Verification & Stop When
`docker build` / `terraform fmt -check && terraform validate` / `kubectl --dry-run=client` / `bash -n` (and `shellcheck` if installed) pass cleanly.
