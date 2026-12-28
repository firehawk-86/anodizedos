#!/bin/bash
# online-bij.sh proef|1|2|3|4   put a NEW version online beside the ones that are there. "proef" (also without an argument) only practises and sends nothing.
# Steps 1 to 3 SEND: only after the owner's own yes in the chat. 1 = the code and the front page, 2 = images and sources as a draft that nobody sees, 3 = publish that draft and bring the package source up to date (from then on every installed AnodizedOS sees the update), 4 = compare all that is online with what is here.
# TEKST = the text of the release. The old packages stay in the package source: somebody with the old list can still fetch them.
set -eo pipefail; cd "$(dirname "$0")/.."; P=$PWD; WIE=firehawk-86; REPO=$WIE/anodizedos; V=$(cat uitgave/versie); N=${V##*.}; UIT=build/uitgave/github$N; BRON=build/uitgave/bron$N; TEKST=${TEKST:-build/meting/$N/uitgavetekst.md}; stap=${1:-proef}
ok() { echo "  ok   $*"; }; fout() { echo "  STOP $*"; exit 1; }; W=$(mktemp -d -p build); trap 'rm -rf "$W"' EXIT
LIJST="Packages Packages.gz Packages.xz Release Release.gpg InRelease"   # last, and InRelease at the very end: until then apt sees the old list
online() { gh api "repos/$REPO/releases/tags/$1" --jq '.assets[] | .name + " " + (.digest // "-" | sub("sha256:"; ""))' | sort; }
hier() { (cd $1 && sha256sum * | awk '{print $2, $1}' | sort); }
controle() {
  [ "$(gh api user -q .login)" = "$WIE" ] && ok "logged in as $WIE" || fout "gh is not logged in as $WIE"; [ -z "$(git status --porcelain --untracked-files=no -- overlay src rootfs publiek uitgave/versie uitgave/online-bij.sh)" ] && ok "what goes online is committed" || fout "there are changes that are not committed"
  [ "$(git branch --show-current)" = programmas ] && git diff --quiet versie-$N HEAD -- overlay src rootfs && ok "the code is that of tag versie-$N" || fout "overlay, src or rootfs differ from tag versie-$N, or this is another branch"
  (cd $UIT && sha256sum -c --quiet SHA256SUMS && gpgv -q --keyring "$P/overlay/usr/share/keyrings/anodizedos.gpg" SHA256SUMS.asc SHA256SUMS 2>/dev/null) && ok "images and sources match their signed list" || fout "checksums or signature of $UIT"
  gpgv -q --keyring overlay/usr/share/keyrings/anodizedos.gpg $BRON/InRelease 2>/dev/null && ok "the package list is signed with our key" || fout "signature of $BRON"
  for f in $UIT/* $BRON/*; do [ "$(stat -c %s "$f")" -lt 2147483648 ] || fout "too large for GitHub: $f"; case "${f##*/}" in *[!A-Za-z0-9._-]*) fout "GitHub would rename $f";; esac; done; ok "file sizes and names"
  [ -s "$TEKST" ] && grep -q "$V" "$TEKST" && ! grep -qE -f tests/thuis.regex "$TEKST" && ok "text of the release" || fout "text $TEKST"
  gh release view v$V -R $REPO --json isDraft >/dev/null 2>&1 && ok "release v$V is there already (step 2 has run)" || ok "no release v$V yet"
  # a package that is online under the same name has to be the same file
  online packages > $W/o; hier $BRON > $W/h; join $W/o $W/h | while read -r n a b; do case " $LIJST " in *" $n "*) ;; *) [ "$a" = "$b" ] || echo "$n";; esac; done > $W/anders; [ ! -s $W/anders ] && ok "$(join $W/o $W/h | wc -l) names are online already, the packages among them are the same file" || fout "same name, other content: $(xargs < $W/anders)"
  join -v2 $W/o $W/h | cut -d' ' -f1 > $W/erbij; ok "$(wc -l < $W/erbij) new packages, $(cd $BRON && du -ch $(cat "$P/$W/erbij") 2>/dev/null | tail -1 | cut -f1)"
}
boom() {   # the public tree: what is online now, with the new tree laid over it, as one commit
  git -c credential.helper= clone -q --depth 5 "https://github.com/$REPO.git" $W/web; bash publiek/maak.sh "$P/$W/nieuw" > $W/maak.log 2>&1 || { tail -5 $W/maak.log; fout "maak.sh"; }; ! grep -q "HOME DATA" $W/maak.log || { tail -4 $W/maak.log; fout "home data in the public tree"; }
  rsync -a --delete --exclude=/.git $W/nieuw/ $W/web/; git -C $W/web config user.name $WIE; git -C $W/web config user.email "192511732+$WIE@users.noreply.github.com"; git -C $W/web config commit.gpgsign false; git -C $W/web add -A -f
  git -C $W/web commit -q -m "AnodizedOS $V"; ok "one commit by $(git -C $W/web log -1 --format='%an <%ae>, sent by %ce'): $(git -C $W/web show --shortstat --format= | xargs)"; git -C $W/web show --name-status --format= | { grep ^D || :; } | sed 's/^/       /' | head
}
echo "AnodizedOS $V, step: $stap"
case $stap in
proef) controle; boom; echo "       images and sources: $(du -shL $UIT | cut -f1)"; echo "Practised only, nothing was sent.";;
1) controle; boom; git -C $W/web -c credential.helper= -c credential.helper='!gh auth git-credential' push -q "https://github.com/$REPO.git" HEAD:main; ok "code and front page are online";;
2) controle; gh release create v$V -R $REPO --draft --target main --title "AnodizedOS $V (test version)" --notes-file "$TEKST"; for f in $UIT/*; do gh release upload v$V -R $REPO "$f"; ok "${f##*/} $(date +%T)"; done;;
3) controle; gh release view v$V -R $REPO --json assets --jq '.assets[] | .name + " " + (.digest | sub("sha256:"; ""))' | sort > $W/d; hier $UIT | diff -q - $W/d >/dev/null && ok "the draft is complete and the same" || fout "the draft differs from $UIT"
   gh release edit v$V -R $REPO --draft=false --latest; ok "release v$V is public"; [ ! -s $W/erbij ] || (cd $BRON && gh release upload packages -R $REPO $(cat "$P/$W/erbij")); ok "new packages are there"
   for f in $LIJST; do [ ! -e $BRON/$f ] || gh release upload packages -R $REPO --clobber $BRON/$f; done; ok "the new list is there: from now on everybody sees $V, $(date +%T)";;
4) online packages > $W/o; hier $BRON | while read -r n h; do grep -qxF "$n $h" $W/o || echo "$n"; done > $W/weg; [ ! -s $W/weg ] && ok "package source: all $(ls $BRON | wc -l) files are the same online" || fout "differs or missing: $(xargs < $W/weg)"
   online v$V > $W/d; hier $UIT | diff - $W/d && ok "release v$V: all $(ls $UIT | wc -l) files are the same online"; curl -fsL https://github.com/$REPO/releases/download/packages/InRelease | gpgv -q --keyring overlay/usr/share/keyrings/anodizedos.gpg - 2>/dev/null >/dev/null && ok "what everybody gets is signed with our key"; curl -fsL https://github.com/$REPO/releases/download/packages/InRelease | grep "^Description"
   curl -fsIL -o /dev/null -w '  latest: %{url_effective}\n' https://github.com/$REPO/releases/latest;;
*) echo "usage: $0 proef|1|2|3|4"; exit 1;;
esac
