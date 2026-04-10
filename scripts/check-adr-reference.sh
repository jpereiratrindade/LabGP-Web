#!/usr/bin/env sh

set -eu

PROJECT_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$PROJECT_ROOT"

BASE_REF="${1:-}"
HEAD_REF="${2:-HEAD}"

if [ -z "$BASE_REF" ]; then
  echo "Uso: $0 <base-ref> [head-ref]" >&2
  exit 2
fi

changed_files=$(git diff --name-only "$BASE_REF" "$HEAD_REF")

if [ -z "$changed_files" ]; then
  echo "Nenhuma alteracao para avaliar quanto a ADR."
  exit 0
fi

structural_patterns='^(config/|portfolio/(views|models|forms|application|authz|urls)\.py|templates/|requirements\.txt|docker-compose\.yml|docs/architecture/)'

needs_adr=0
for path in $changed_files; do
  if printf '%s\n' "$path" | grep -Eq "$structural_patterns"; then
    needs_adr=1
    break
  fi
done

if [ "$needs_adr" -eq 0 ]; then
  echo "Mudanca sem impacto estrutural detectavel. Referencia a ADR nao obrigatoria."
  exit 0
fi

if printf '%s\n' "$changed_files" | grep -Eq '^docs/adr/[0-9][0-9][0-9][0-9]-.*\.md$'; then
  echo "Mudanca estrutural com ADR incluido nesta revisao."
  exit 0
fi

last_commit_message=$(git log -1 --pretty=%B "$HEAD_REF" || true)
if printf '%s' "$last_commit_message" | grep -Eqi 'ADR[- _:]?[0-9]{4}|docs/adr/[0-9]{4}-'; then
  echo "Mudanca estrutural com referencia a ADR na mensagem de commit."
  exit 0
fi

echo "Mudanca estrutural detectada sem ADR novo e sem referencia explicita a ADR." >&2
echo "Inclua um arquivo em docs/adr/ ou referencie um ADR existente na mensagem de commit/PR." >&2
exit 1
