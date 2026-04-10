#!/usr/bin/env sh

set -eu

PROJECT_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

required_files="
docs/architecture/DDD.md
docs/architecture/LABGP_PHILOSOPHY.md
docs/architecture/ROADMAP.md
docs/architecture/BACKLOG_PHASE_1.md
docs/adr/README.md
docs/dai/README.md
"

for path in $required_files; do
  if [ ! -f "$PROJECT_ROOT/$path" ]; then
    echo "Arquivo obrigatorio ausente: $path" >&2
    exit 1
  fi
done

adr_count=$(find "$PROJECT_ROOT/docs/adr" -maxdepth 1 -type f -name '[0-9][0-9][0-9][0-9]-*.md' | wc -l | tr -d ' ')
if [ "$adr_count" -lt 1 ]; then
  echo "Nenhum ADR encontrado em docs/adr." >&2
  exit 1
fi

dai_count=$(find "$PROJECT_ROOT/docs/dai" -maxdepth 1 -type f -name '20[0-9][0-9]-[0-1][0-9].md' | wc -l | tr -d ' ')
if [ "$dai_count" -lt 1 ]; then
  echo "Nenhum registro DAI encontrado em docs/dai." >&2
  exit 1
fi

if ! grep -q 'docs/architecture/LABGP_PHILOSOPHY.md' "$PROJECT_ROOT/README.md"; then
  echo "README.md nao referencia LABGP_PHILOSOPHY.md." >&2
  exit 1
fi

if ! grep -q 'docs/architecture/BACKLOG_PHASE_1.md' "$PROJECT_ROOT/docs/architecture/ROADMAP.md"; then
  echo "ROADMAP.md nao referencia o backlog executavel da Fase 1." >&2
  exit 1
fi

echo "Governanca documental minima validada."
