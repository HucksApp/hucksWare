#!/bin/sh
set -eu
origin=$(git remote get-url origin)
build=$(pwd)/build
test -f "$build/index.html"
checkout=$(mktemp -d)
trap 'rm -rf "$checkout"' EXIT
git clone --quiet --branch gh-pages --single-branch "$origin" "$checkout"
git -C "$checkout" rm -r --quiet --ignore-unmatch .
cp -R "$build/." "$checkout/"
git -C "$checkout" add --all
if git -C "$checkout" diff --cached --quiet; then
  echo "Portfolio is already published."
else
  git -C "$checkout" commit -m "Publish portfolio"
  git -C "$checkout" push origin HEAD:gh-pages
fi
