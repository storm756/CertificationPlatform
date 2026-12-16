#!/bin/bash
# Nightly: tar + age-encrypt the media volume and upload it off-site (write-only key, so a full
# encrypted archive each night rather than a sync, which would need list/delete rights).
#
# Films (*.mp4) are left out of the nightly archive: they are large and never change once uploaded.
# Each film is instead encrypted and uploaded once, on its own, to media/films/ (kept, no lifecycle
# rule). /backups/.films_uploaded remembers which ones are already off-site; a new or replaced film
# (different size or time) is uploaded on the next run. Restore = newest nightly archive + every film.
set -euo pipefail

: "${AGE_PUBLIC_KEY:?AGE_PUBLIC_KEY is required}"
: "${BACKUP_ENV_NAME:?}"

stamp="$(date -u +%Y%m%dT%H%M%SZ)"
name="media-${BACKUP_ENV_NAME}-${stamp}.tar.age"
# Same-second runs get their own name and temp file (see db-backup.sh).
# Claim the name atomically (noclobber); if another run holds it, add our process id.
( set -C; : > "/backups/${name}" ) 2>/dev/null || name="media-${BACKUP_ENV_NAME}-${stamp}-$$.tar.age"
out="/backups/${name}"
up() { rclone copyto --s3-no-head --no-check-dest --s3-no-check-bucket "$1" "${BACKUP_REMOTE}/$2"; }

tar -C /media --exclude='*.mp4' -cf - . | age -r "$AGE_PUBLIC_KEY" -o "${out}.$$.tmp"
mv "${out}.$$.tmp" "$out"
echo "wrote ${out} ($(stat -c %s "$out") bytes, films excluded)"

if [ -n "${BACKUP_REMOTE:-}" ]; then
  up "$out" "media/daily/${name}"
  echo "uploaded to ${BACKUP_REMOTE}"

  # Films: once each. The key line is "<size> <mtime> <path relative to /media>" (path last: spaces).
  seen=/backups/.films_uploaded
  touch "$seen"
  find /media -type f -name '*.mp4' -printf '%s %T@ %P\n' | sort -k3 | while read -r size mtime rel; do
    key="${size} ${mtime%.*} ${rel}"
    grep -qxF "$key" "$seen" && continue
    tmp="/backups/film-upload.age.tmp"
    age -r "$AGE_PUBLIC_KEY" -o "$tmp" "/media/${rel}"
    up "$tmp" "media/films/${rel}.${mtime%.*}.age"
    rm -f "$tmp"
    echo "$key" >> "$seen"
    echo "film uploaded: ${rel}"
  done
fi

find /backups -name 'media-*.tar.age' -mmin +4320 -delete
touch /backups/.last_ok_media
