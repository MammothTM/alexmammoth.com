#!/bin/bash
# Deploy this page to Vercel (Alex's personal account, project "alexmammoth", served at alexmammoth.com).
# Uses the personal CLI login in ~/.vercel-other. Pushing to GitHub does NOT deploy.
set -euo pipefail
cd "$(dirname "$0")"
W=$(mktemp -d)
cp index.html art.png sixtyfour.woff2 boil.html boil0.webp boil1.webp boil2.webp boil3.webp "$W"/    # add new site files here
cd "$W"
VERCEL_ORG_ID=team_NTkqNaRYiOmc53ZYuYVxQpPE VERCEL_PROJECT_ID=prj_qr98BAARHGi44RXx3EKOMHqUkAFa \
  npx -y vercel@latest --global-config "$HOME/.vercel-other" deploy --prod --yes
rm -rf "$W"
