#!/bin/bash

echo "Migrating python to rust..."
claude -p --dangerously-skip-permissions --verbose --output-format stream-json < prompt.md | tee usage/migrate.json
./tools/claude-usage usage/migrate.json > usage/migrate-agg.json
echo "Migration done."