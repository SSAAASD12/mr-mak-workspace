#!/bin/sh
# Publish the current build to GitHub Pages, in both places it is served from.
#
#   tools/publish-pages.sh /workspace/sa/out/realm-of-ash.html
#
# The root index.html is the link the user opens; city-driver/index.html is the
# named copy. Both have to be the same bytes or the root silently keeps serving
# an older build - which is exactly what happened before this script existed:
# the root sat at a build whose own notes still said the Colosseum was not
# swapped in. Never copy to one without the other.
set -e
BUILT="${1:?path to the built html}"
test -s "$BUILT"
cp "$BUILT" index.html
cp "$BUILT" city-driver/index.html
node /tmp/genlog.mjs > city-driver/CHANGELOG.md
git add index.html city-driver/index.html city-driver/CHANGELOG.md
git -c user.email=bot@local -c user.name=instinct commit -q -m "publish: root and city-driver carry the same build" || echo "nothing to commit"
git push origin HEAD:main
git log --oneline -1
