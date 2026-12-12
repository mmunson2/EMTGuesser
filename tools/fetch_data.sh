#!/usr/bin/env bash
# Download the model's source data into <data_dir> (default
# ~/Projects/datasets), skipping anything already there:
#
#   bodyparts3d/ex/   BodyParts3D 4.0 element tables + both OBJ sets (~870 MB)
#   hra-female/       HRA Visible Human female GLBs named in HRA_TARGETS, plus
#                     skin-female (used by fit_hra.py)
#   z-anatomy/        Z-Anatomy.zip and its Startup.blend (~430 MB)
#
# Then `make export-zanatomy` (Blender) makes z-anatomy/obj/.
#
# Checksums: the BodyParts3D files and the HRA GLBs are checked against the
# sha256 of the copies the model and fits were built from (sha256_of below).
# A mismatch stops the script with the download left as <dest>.part: the
# source has changed (BodyParts3D's LATEST, or an HRA organ's `latest`
# pointing at a new version), so rerun `make fit-hra` / `make fit-anny`
# and `make model` with it, then update the hash. Not pinned, since no
# reference copy was kept: the HRA graph.json files (they name the
# current version) and Z-Anatomy.zip (GitHub `master`, floats).
set -euo pipefail
DATA="${1:-$HOME/Projects/datasets}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"

sha256_of() {  # dest file name -> expected sha256, or nothing if not pinned
  case "$1" in
    isa_BP3D_4.0_obj_99.zip) echo 40665852c49f218326590e204db91064a1ecfc3c6f8cbd7bbbcaac62c7cd409e ;;
    partof_BP3D_4.0_obj_99.zip) echo 9fbc713fffeee924a5a657d9813d84d7eb957bded63adb854931dd5e3eb61c97 ;;
    isa_element_parts.txt) echo a3de74423f943b0d724ae8f59b3a817f87c423a544f8db98113b1980817cbeaf ;;
    partof_element_parts.txt) echo 3f5f6df1028eb122b30de77c711597b6bb8e5541658e5985859fd228adbf88ea ;;
    fallopian-tube-female-left.glb) echo 34817c498e038b599b338f8a35e6c1b3cbda576255c4f2ecca6d9efdebac6c15 ;;
    fallopian-tube-female-right.glb) echo eec911de07307d1a27cfe27c939e3f3562590e5c419e27decaf3b1d7b13ab038 ;;
    mammary-gland-female-left.glb) echo e279f2dacb93d44b59dade4f52ed209ddffc1600f228bd544d464dc50663d7d5 ;;
    mammary-gland-female-right.glb) echo 07d176a3a93761e63de47f86628617e763973cb983ce77d92ec62e8f00a1e1db ;;
    ovary-female-left.glb) echo defd5cdc4b053b4e92193c5864bab2abae1807864ffde8bde7a7cb57f4736609 ;;
    ovary-female-right.glb) echo 381df741bf3d2511716e68db3ff70d94c0eda770d28a503af2d9fcb7b65113f8 ;;
    pelvis-female.glb) echo 6ef3436e42b7203afcdfa075e57098e97c4e1aaaec08cfdacf6300ba3d5a551d ;;
    skin-female.glb) echo b7dc8b3e5bae070f22f2619b10194b012a6f3cf930836d251828d5893e69594c ;;
    uterus-female.glb) echo 41014d2b222c2dbbe8d1cc38206b0099ce76d79659a9fdea9f28b8c7d669b864 ;;
  esac
}

get() {  # url dest
  [ -s "$2" ] && return
  echo "  $2"
  mkdir -p "$(dirname "$2")"
  curl -fsSL --retry 3 -o "$2.part" "$1"
  want=$(sha256_of "$(basename "$2")")
  if [ -n "$want" ]; then
    got=$(shasum -a 256 "$2.part" | cut -d' ' -f1)
    if [ "$got" != "$want" ]; then
      echo "ERROR: $1 has sha256 $got, not the $want the model was built from;" >&2
      echo "  left as $2.part (see the note at the top of $0)" >&2
      exit 1
    fi
  fi
  mv "$2.part" "$2"
}

echo "BodyParts3D -> $DATA/bodyparts3d"
BP=https://dbarchive.biosciencedbc.jp/data/bodyparts3d/LATEST
for f in isa_element_parts.txt partof_element_parts.txt; do
  get "$BP/$f" "$DATA/bodyparts3d/$f"
  mkdir -p "$DATA/bodyparts3d/ex"
  [ -s "$DATA/bodyparts3d/ex/$f" ] || cp "$DATA/bodyparts3d/$f" "$DATA/bodyparts3d/ex/$f"
done
for set in isa partof; do
  zip="$DATA/bodyparts3d/${set}_BP3D_4.0_obj_99.zip"
  get "$BP/${set}_BP3D_4.0_obj_99.zip" "$zip"
  [ -d "$DATA/bodyparts3d/ex/${set}_BP3D_4.0_obj_99" ] || unzip -q "$zip" -d "$DATA/bodyparts3d/ex"
done

echo "HRA female -> $DATA/hra-female"
names=$(cd "$HERE/build" && python3 -c '
from parts_table import HRA_TARGETS
print("\n".join(sorted({f for *_, src in HRA_TARGETS for f, _ in src} | {"skin-female"})))')
for name in $names; do
  dest="$DATA/hra-female/$name.glb"
  [ -s "$dest" ] && continue
  base="https://cdn.humanatlas.io/digital-objects/ref-organ/$name/latest"
  get "$base/graph.json" "$DATA/hra-female/$name.graph.json"
  # only from the HRA's own CDN, whatever else graph.json names
  url=$(grep -o '"https://cdn\.humanatlas\.io/[^"]*\.glb"' "$DATA/hra-female/$name.graph.json" | head -1 | tr -d '"' || true)
  if [ -z "$url" ]; then
    echo "ERROR: $DATA/hra-female/$name.graph.json names no https://cdn.humanatlas.io/ .glb" >&2
    exit 1
  fi
  get "$url" "$dest"
done

echo "Z-Anatomy -> $DATA/z-anatomy"
get https://raw.githubusercontent.com/Z-Anatomy/Models-of-human-anatomy/master/Z-Anatomy.zip \
  "$DATA/z-anatomy/Z-Anatomy.zip"
[ -s "$DATA/z-anatomy/Z-Anatomy/Startup.blend" ] ||
  unzip -q "$DATA/z-anatomy/Z-Anatomy.zip" Z-Anatomy/Startup.blend -d "$DATA/z-anatomy"
[ -d "$DATA/z-anatomy/obj" ] || echo "  no z-anatomy/obj yet: run make export-zanatomy"
echo done
