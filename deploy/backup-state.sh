#!/usr/bin/env bash
set -euo pipefail

APP_DIR="/srv/bug-rojak"
BACKUP_DIR="/srv/bug-rojak/backups"
LOG_FILE="/var/log/bugrojak/backup.log"
KEEP_DAYS=14
STAMP="$(date -u +%Y%m%d-%H%M%S)"
ARCHIVE="${BACKUP_DIR}/bugrojak-state-${STAMP}.tar.gz"

mkdir -p "${BACKUP_DIR}"

TARGETS=()
for d in state-demo state-live; do
  if [ -d "${APP_DIR}/${d}" ]; then
    TARGETS+=("${d}")
  fi
done

if [ "${#TARGETS[@]}" -eq 0 ]; then
  echo "[$(date -u +%FT%TZ)] No state directories found, skipping backup." >> "${LOG_FILE}"
  exit 0
fi

tar -czf "${ARCHIVE}" -C "${APP_DIR}" "${TARGETS[@]}"
tar -tzf "${ARCHIVE}" >/dev/null
chmod 600 "${ARCHIVE}"

# Remove backups older than KEEP_DAYS
find "${BACKUP_DIR}" -maxdepth 1 -type f -name 'bugrojak-state-*.tar.gz' -mtime +${KEEP_DAYS} -delete

SIZE="$(du -h "${ARCHIVE}" | cut -f1)"
echo "[$(date -u +%FT%TZ)] Backup OK: ${ARCHIVE} (${SIZE})" >> "${LOG_FILE}"
