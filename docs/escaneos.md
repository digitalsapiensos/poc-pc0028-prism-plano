# Secret scans before each push (gitleaks)

Each line: UTC time, HEAD scanned, gitleaks version, result. A line is added in the commit after its scan;
the full JSON reports stay on the factory in `~/ejecuciones/pc0028-gitleaks/`.
20261207T202534Z HEAD=6c287ff (pre-rewrite) gitleaks=8.30.1 history+tree clean. Push of main rejected by GitHub: token without workflow scope; branch recibos pushed.
20261207T202602Z HEAD=bc79198 gitleaks=8.30.1 history+tree clean; reports /home/higini/ejecuciones/pc0028-gitleaks/20261207T202602Z-bc79198-{git,dir}.json
20261207T211501Z HEAD=9aae4d4 gitleaks=8.30.1 history+tree clean; reports /home/higini/ejecuciones/pc0028-gitleaks/20261207T211501Z-9aae4d4-{git,dir}.json
20261207T211515Z HEAD=4cf317d gitleaks=8.30.1 history+tree clean; reports /home/higini/ejecuciones/pc0028-gitleaks/20261207T211515Z-4cf317d-{git,dir}.json
20261207T211541Z HEAD=2f41eb1 gitleaks=8.30.1 history+tree clean; reports /home/higini/ejecuciones/pc0028-gitleaks/20261207T211541Z-2f41eb1-{git,dir}.json
20261210T232244Z HEAD=07c1c32 gitleaks=8.30.1 history+tree clean, from a Claude Code cloud session (shallow clone, 2 commits); reports stay in that session's scratch directory, outside the repo.
20261210T232305Z HEAD=07c1c32 gitleaks=8.30.1 full history (--all, 13 commits) clean, same session, after fetching the complete history.
20261207T212813Z HEAD=a0f63b9 gitleaks=8.30.1 history+tree clean; reports /home/higini/ejecuciones/pc0028-gitleaks/20261207T212813Z-a0f63b9-{git,dir}.json
20261217T021344Z HEAD=646d012 gitleaks=8.30.1 history+tree clean; reports /home/higini/ejecuciones/pc0028-gitleaks/20261217T021344Z-646d012-{git,dir}.json
20261217T024324Z HEAD=dc78503 gitleaks=8.30.1 history+tree clean; reports /home/higini/ejecuciones/pc0028-gitleaks/20261217T024324Z-dc78503-{git,dir}.json
