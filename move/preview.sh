#!/bin/bash
# Puts a copy of the new site on a temporary Firebase preview link.
# It never changes www.movesummit.ge itself.
set -e
cd "$(dirname "$0")"
rm -rf public
echo "1/2 COPYING THE SITE, PLEASE WAIT..."
python3 copy.py "${1:-https://united-move-summit.netlify.app}"
[ -n "$COPY_ONLY" ] && exit 0
echo "2/2 UPLOADING TO A PREVIEW LINK..."
FB=firebase; command -v firebase >/dev/null || FB="npx -y firebase-tools"
go(){ $FB hosting:channel:deploy new2027 --expires 7d --project movesummit-ge; }
go || { echo "SIGN IN WITH info@movesummit.ge"; $FB login --no-localhost; go; }
echo "DONE. SEND THE Channel URL ABOVE TO CLAUDE."
