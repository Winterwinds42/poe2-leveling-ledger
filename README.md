# POE2 Leveling Ledger (website copy)

**Open it:** https://winterwinds42.github.io/poe2-leveling-ledger/

A Path of Exile 2 leveling guide: a checklist per act with sources for every claim, world maps, skill gems,
vendor regex, and optional live tracking from the game's log file (your browser reads `Client.txt` on your own
PC when you pick it; nothing is uploaded). Your ticks and settings stay in your own browser.

This repository only holds the published page (`index.html`). The guide is built elsewhere and updated
weekly; `publish.py` copies each new build here and uploads it.

**How it stays up to date:** the guide updates itself every Friday. A daily task on the publisher's PC
("POE2 Leveling Ledger publish", 10:43) runs `publish.py`, which uploads a new copy only when the guide changed.
