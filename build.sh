#!/usr/bin/env bash
set -euo pipefail

bump="${1:-patch}"
case "$bump" in
  major|minor|patch) ;;
  *)
    echo "Usage: ./build.sh [major|minor|patch]" >&2
    exit 2
    ;;
esac

if [[ -n "$(git status --porcelain)" ]]; then
  echo "Working directory is not clean" >&2
  git status --short >&2
  exit 1
fi

version="$(sed -n 's/^version = "\([^"]*\)".*/\1/p' pyproject.toml | head -n 1)"
if [[ -z "$version" ]]; then
  echo "Version not found in pyproject.toml" >&2
  exit 1
fi

IFS=. read -r major minor patch <<<"$version"
case "$bump" in
  major) major=$((major + 1)); minor=0; patch=0 ;;
  minor) minor=$((minor + 1)); patch=0 ;;
  patch) patch=$((patch + 1)) ;;
esac
new_version="$major.$minor.$patch"

sed -i "0,/^version = \".*\"$/s//version = \"$new_version\"/" pyproject.toml
printf '__version__ = "%s"\n' "$new_version" > src/unamp/version.py

git add pyproject.toml src/unamp/version.py
git commit -m "chore: bump version to v$new_version"

rm -rf dist
uv build

wheel="$(find dist -maxdepth 1 -name '*-py3-none-any.whl' -print -quit)"
cp "$wheel" "dist/unamp-0-py3-none-any.whl"
cp src/unamp/version.py dist/version.py
printf '%s' "$(basename "$wheel")" > dist/latest

tag="v$new_version"
git tag "$tag"
git push
git push origin "$tag"

echo "Git tag $tag pushed; GitHub Actions will build and publish the release"
