#!/usr/bin/env bash
# Rebuild deck + PDF from research/findings.json. Needs PPTX_SKILL pointing at the pptx skill folder.
set -e; cd "$(dirname "$0")"
NODE_PATH=$PWD/node_modules node build_deck.js
python3 "$PPTX_SKILL/scripts/office/validate.py" NL_UrbanCompany.pptx | tail -1
python3 "$PPTX_SKILL/scripts/office/soffice.py" --headless --convert-to pdf NL_UrbanCompany.pptx >/dev/null 2>&1
ls -la NL_UrbanCompany.pptx NL_UrbanCompany.pdf
