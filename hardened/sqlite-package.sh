#!/bin/sh
# Build a separately maintained Debian package from the published amalgamation.
set -eu
case "$1" in
    amd64) triplet=x86_64-linux-gnu ;;
    arm64) triplet=aarch64-linux-gnu ;;
    *) exit 1 ;;
esac
target="pkg/usr/lib/$triplet"
mkdir -p /tmp/target-bin
for tool in as ld; do ln -s "/usr/bin/$triplet-$tool" "/tmp/target-bin/$tool"; done
export PATH="/tmp/target-bin:$PATH"
mkdir -p "$target" pkg/DEBIAN pkg/usr/share/doc/libsqlite3-0
"$triplet-gcc" -O2 -fPIC -shared -fstack-protector-strong -D_FORTIFY_SOURCE=3 \
    -Wl,-z,relro,-z,now,-z,noexecstack,-soname,libsqlite3.so.0 -s \
    -DSQLITE_THREADSAFE=1 -DSQLITE_SECURE_DELETE -DSQLITE_USE_URI=1 \
    -DSQLITE_ENABLE_COLUMN_METADATA -DSQLITE_ENABLE_RTREE \
    -DSQLITE_ENABLE_MATH_FUNCTIONS -DSQLITE_ENABLE_UNLOCK_NOTIFY \
    -DSQLITE_MAX_VARIABLE_NUMBER=250000 -DSQLITE_LIKE_DOESNT_MATCH_BLOBS \
    -o "$target/libsqlite3.so.0.8.6" sqlite-amalgamation-3550000/sqlite3.c -ldl -lm -pthread
ln -s libsqlite3.so.0.8.6 "$target/libsqlite3.so.0"
echo 'SQLite is in the public domain. https://sqlite.org/copyright.html' > pkg/usr/share/doc/libsqlite3-0/copyright
# Keep the upstream identity and archive checksum available in the runtime.
cat > pkg/usr/share/doc/libsqlite3-0/upstream.txt <<SOURCE
https://www.sqlite.org/2026/sqlite-amalgamation-3550000.zip
SHA256: c3408626159420e3096ff78825648787eb92e3e1250ecbae1ea096cfeb1fd782
CPE: cpe:2.3:a:sqlite:sqlite:3.55.0:*:*:*:*:*:*:*
SOURCE
cat > pkg/DEBIAN/control <<CONTROL
Package: libsqlite3-0
Source: sqlite-amalgamation
Version: 3.55.0-1+flightreview2
Architecture: $1
Multi-Arch: same
Maintainer: Flight Review fork <CorriganRJ@users.noreply.github.com>
Depends: libc6 (>= 2.41)
Section: libs
Priority: optional
Homepage: https://sqlite.org/
Description: SQLite 3.55.0 shared library built from upstream amalgamation without FTS5
CONTROL
echo 'libsqlite3 0 libsqlite3-0 (>= 3.55.0)' > pkg/DEBIAN/shlibs
(cd pkg && find usr -type f -exec md5sum {} + > DEBIAN/md5sums)
dpkg-deb --root-owner-group --build pkg /sqlite.deb
