#!/usr/bin/env bash
# Brings a hosted Supabase project to this repo's state: schema, functions,
# function secrets and auth config (templates, SMTP, Google). Idempotent;
# re-run after any backend change. Works for dev and prod alike.
#
#   SUPABASE_ACCESS_TOKEN=sbp_... tool/launch/supabase_project.sh <project-ref> [env-file]
#
# env-file (default supabase/.env) holds the function secrets *and* the
# auth settings config.toml reads (SMTP_PASS, GOOGLE_CLIENT_IDS, ...); see
# supabase/.env.example. Nothing here prints a secret.
#
# Create the prod project first (free plan; upgrade in the dashboard):
#   supabase projects create lexery-prod --org-id <org> --region <same as dev> \
#     --db-password "$(openssl rand -base64 24)"
set -euo pipefail
ref=${1:?project ref}
env_file=${2:-supabase/.env}
cd "$(dirname "$0")/../.."
[[ -f $env_file ]] || { echo "missing $env_file (see supabase/.env.example)" >&2; exit 1; }
: "${SUPABASE_ACCESS_TOKEN:?set SUPABASE_ACCESS_TOKEN}"
: "${SUPABASE_DB_PASSWORD:?set SUPABASE_DB_PASSWORD (the project database password)}"

set -a; . "$env_file"; set +a

echo "== link $ref"
supabase link --project-ref "$ref" >/dev/null
echo "== migrations"
supabase db push --yes --remote --include-all -p "$SUPABASE_DB_PASSWORD"
echo "== functions"
supabase functions deploy --use-api --yes --project-ref "$ref"
echo "== function secrets"
# Only the keys the functions read; auth settings stay out of the runtime.
grep -E '^(OPENAI_API_KEY|REVENUECAT_API_KEY|REVENUECAT_WEBHOOK_SECRET|AI_[A-Z_]+|FEEDBACK_[A-Z_]+)=.+' "$env_file" \
  > "${TMPDIR:-/tmp}/fn-secrets.$$" || true
if [[ -s ${TMPDIR:-/tmp}/fn-secrets.$$ ]]; then
  supabase secrets set --yes --project-ref "$ref" --env-file "${TMPDIR:-/tmp}/fn-secrets.$$" >/dev/null
  echo "set: $(cut -d= -f1 "${TMPDIR:-/tmp}/fn-secrets.$$" | tr '\n' ' ')"
fi
rm -f "${TMPDIR:-/tmp}/fn-secrets.$$"
echo "== auth config (templates, SMTP, providers, redirects)"
supabase config push --yes
echo "done: $ref"
