#!/usr/bin/env bash
# Multi-Agent AutoML Framework
# Configure GitHub Actions variables and secrets
# from Terraform outputs.
#
# Usage
#   scripts/set_github_vars.sh --dry-run
#   scripts/set_github_vars.sh
set -euo pipefail
cd "$(dirname "$0")/.."

TF_DIR=deployment/terraform/ml-team-adk
REPO="${REPO:-$(gh repo view --json nameWithOwner --jq .nameWithOwner 2>/dev/null || true)}"
DRY_RUN=false
[ "${1:-}" = "--dry-run" ] && DRY_RUN=true

SECRETS=" WIF_PROVIDER AGENT_ENGINE_ID "

fail() { echo "✗ $*" >&2; exit 1; }

command -v gh >/dev/null || fail "gh is not installed: brew install gh"
command -v terraform >/dev/null || fail "terraform is not installed: brew install hashicorp/tap/terraform"
gh auth status >/dev/null 2>&1 || fail "gh is not logged in: gh auth login"
[ -n "$REPO" ] || fail "No GitHub repository found here; set REPO=owner/name"

json="$(terraform -chdir="$TF_DIR" output -json github_variables 2>/dev/null)" ||
  fail "No Terraform output in $TF_DIR: run terraform init and terraform apply first (SETUP.md part 7)"

# name<TAB>value per line, from the Terraform output, then ML_MODEL if given
pairs="$(python3 -c 'import json,sys; [print(f"{k}\t{v}") for k, v in sorted(json.load(sys.stdin).items())]' <<<"$json")"
[ -n "${ML_MODEL:-}" ] && pairs+=$'\n'"ML_MODEL"$'\t'"$ML_MODEL"

echo "Repository variables and secrets for $REPO:"
while IFS=$'\t' read -r name value; do
  if [[ "$SECRETS" == *" $name "* ]]; then
    printf '  %-16s (secret)\n' "$name"
    $DRY_RUN && continue
    gh secret set "$name" --repo "$REPO" --body "$value"
    gh variable delete "$name" --repo "$REPO" >/dev/null 2>&1 || true # set as a variable before
  else
    printf '  %-16s %s\n' "$name" "$value"
    $DRY_RUN || gh variable set "$name" --repo "$REPO" --body "$value"
  fi
done <<<"$pairs"

if $DRY_RUN; then
  echo "Dry run: nothing was set. Run without --dry-run to set them."
else
  echo "✓ Set. Check: gh variable list --repo $REPO; gh secret list --repo $REPO"
fi
