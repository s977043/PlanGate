#!/usr/bin/env bash
set -euo pipefail
pages_token=${INPUT_TOKEN:?set INPUT_TOKEN}
unset INPUT_TOKEN PAGES_READ_ONLY_TOKEN
base=$(git merge-base "${1:?pass base commit}" HEAD)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
image=ghcr.io/actions/jekyll-build-pages@sha256:6791ebfd912185ed59bfb5fb102664fa872496b79f87ff8b9cfba292a7345041

python3 -B scripts/pages/test_links.py
git diff --name-only -z --diff-filter=ACMR "$base" HEAD -- docs > "$tmp/changes"
files=()
while IFS= read -r -d '' file; do
  case "$file" in
    docs/working/*) continue ;;
    *.md|*.markdown) files+=("$file") ;;
  esac
done < "$tmp/changes"
if (( ${#files[@]} )); then
  npx --yes markdownlint-cli2@0.24.2 "${files[@]}"
else
  echo 'No changed public Markdown'
fi

for ref in base head; do
  rev=HEAD
  if [[ $ref == base ]]; then rev=$base; fi
  mkdir "$tmp/$ref"
  git archive "$rev" docs | tar -x -C "$tmp/$ref"
  printf '\nbaseurl: /PlanGate\n' >> "$tmp/$ref/docs/_config.yml"
  INPUT_TOKEN="$pages_token" docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp --platform linux/amd64 -v "$tmp/$ref:/work" \
    -e INPUT_TOKEN -e GITHUB_WORKSPACE=/work -e GITHUB_REPOSITORY=s977043/PlanGate \
    -e INPUT_SOURCE=docs -e INPUT_DESTINATION=site -e INPUT_BUILD_REVISION="$(git rev-parse "$rev")" \
    -e GITHUB_API_URL=https://api.github.com "$image"
done
python3 scripts/pages/check_links.py "$tmp/base/site" "$tmp/head/site"
