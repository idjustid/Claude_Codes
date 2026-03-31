#!/bin/bash
# Sets up a daily cron job to run the AI news pipeline at 2:00 AM UTC
# Usage: bash setup_cron.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="$(which python3)"
LOG_FILE="$SCRIPT_DIR/output/pipeline.log"

CRON_JOB="0 2 * * * cd $SCRIPT_DIR && $PYTHON pipeline.py --no-upload >> $LOG_FILE 2>&1"

# Add to crontab if not already present
(crontab -l 2>/dev/null | grep -qF "pipeline.py") && \
  echo "Cron job already exists." || \
  (crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo "Cron job registered:"
echo "  $CRON_JOB"
echo ""
echo "To view current crontab: crontab -l"
echo "To remove: crontab -e"
