FSCORES_VERSION="1.0.0"
FSCORES_ORG="${FSCORES_ORG:-nodemode-dev}"
FSCORES_GIT="${FSCORES_GIT:-git@github.com:$FSCORES_ORG}"
FSCORES_SITE="${FSCORES_SITE:-https://formai.tools}"
FSCORES_KEY="${FSCORES_KEY:-$HOME/.ssh/id_ed25519_nodemode}"
FSCORES_PREFIX="bot/formbench-readme-"
FSCORES_FILE="${(%):-%x}"

fscores() { ( _fscores "$@" ); }

_fscores_help() {
  echo "fscores $FSCORES_VERSION: the FormBench section in the apps' READMEs, by hand and in your name"
  echo "  fscores --check [app ...]    change nothing: where each README stands"
  echo "  fscores <app> [app ...]      open the pull request for these apps, signed by you"
  echo "  fscores --all                the same for every app that still needs it"
  echo "  fscores --merge [app ...]    merge the open ones whose checks passed and that change nothing but the section"
  echo "  example: fscores formcad formvis"
}

_fscores_tool() { python3 -I "$TOOLS/readmes.py" "$@"; }

_fscores_raw() { gh api -H "Accept: application/vnd.github.raw" "repos/$FSCORES_ORG/$1/contents/README.md?ref=$2" 2>/dev/null; }

_fscores_picture() {
  local name got
  for name in score.svg score-dark.svg; do
    got="$(curl -sS -m 20 -o /dev/null -w '%{http_code} %{content_type}' "$FSCORES_SITE/benchmarks/$1/$name" 2>/dev/null)"
    case "$got" in
      "200 image/svg+xml"*) ;;
      *) echo "the site does not serve $name yet (${got:-no answer})"; return 1 ;;
    esac
  done
}

_fscores_look() {
  local app="$1" repo="$2" said code row
  STATE="" SAID="" NUMBER="" BRANCH=""
  mkdir -p "$WORK/$app"
  _fscores_raw "$repo" main > "$WORK/$app/README.md" && [ -s "$WORK/$app/README.md" ] || { STATE=stop; SAID="README.md on main could not be read; is gh signed in?"; return; }
  said="$(_fscores_tool write --check --app "$app" --file "$WORK/$app/README.md" --scores "$WORK/scores.json" 2>&1)"
  code=$?
  [ "$code" != 0 ] || { STATE=done; SAID="in step"; return; }
  [ "$code" = 1 ] || { STATE=stop; SAID="${said#::error::}"; return; }
  said="$(_fscores_tool pull --app "$app" --scores "$WORK/scores.json" --branch-prefix "$FSCORES_PREFIX" --out "$WORK/$app" 2>&1)" || { STATE=stop; SAID="${said#::error::}"; return; }
  BRANCH="$(<"$WORK/$app/branch")"
  row="$(gh pr list -R "$FSCORES_ORG/$repo" --state all --head "$BRANCH" --json number,state -q '(map(select(.state == "OPEN")) + map(select(.state != "OPEN")))[0] // empty | "\(.number) \(.state)"' 2>/dev/null)" || { STATE=stop; SAID="the pull requests could not be read"; return; }
  NUMBER="${row%% *}"
  case "$row" in
    *OPEN) STATE=open; SAID="pull request #$NUMBER is open: https://github.com/$FSCORES_ORG/$repo/pull/$NUMBER"; return ;;
    *MERGED) STATE=stop; SAID="#$NUMBER was merged and the section was taken out afterwards; left alone"; return ;;
    *CLOSED) STATE=stop; SAID="#$NUMBER was closed without a merge; reopen it on GitHub if you want it"; return ;;
  esac
  said="$(_fscores_picture "$app")" || { STATE=wait; SAID="$said"; return; }
  STATE=ready; SAID="needs the section"
}

_fscores_open() {
  local app="$1" repo="$2" dir="$WORK/$1/clone" got
  git clone -q --depth 1 --filter=blob:none --no-checkout --branch main "$FSCORES_GIT/$repo.git" "$dir" || { SAID="could not be cloned"; return 1; }
  git -C "$dir" sparse-checkout set --no-cone /README.md && git -C "$dir" checkout -q -b "$BRANCH" || { SAID="could not be checked out"; return 1; }
  git -C "$dir" config gpg.format ssh && git -C "$dir" config user.signingkey "$FSCORES_KEY.pub" && \
  git -C "$dir" config gpg.ssh.allowedSignersFile "$HOME/.ssh/allowed_signers" || { SAID="git could not be set up"; return 1; }
  _fscores_tool write --app "$app" --file "$dir/README.md" --scores "$WORK/scores.json" >/dev/null || { SAID="the section could not be written"; return 1; }
  [ "$(git -C "$dir" status --porcelain)" = " M README.md" ] || { SAID="something other than README.md changed"; return 1; }
  if [ -z "$(git -C "$dir" ls-remote --heads origin "$BRANCH")" ]; then
    TZ=America/New_York git -C "$dir" -c user.useConfigOnly=true commit -q -S -a -F "$WORK/$app/title" || { SAID="the commit could not be made and signed (above is why)"; return 1; }
    [ "$(git -C "$dir" log -1 --format='%G?')" = G ] || { SAID="the commit's signature is not valid here"; return 1; }
    git -C "$dir" push -q origin "HEAD:refs/heads/$BRANCH" || { SAID="the branch could not be pushed"; return 1; }
  fi
  got="$(gh pr create -R "$FSCORES_ORG/$repo" --base main --head "$BRANCH" --title "$(<"$WORK/$app/title")" --body-file "$WORK/$app/body.md")" || { SAID="the branch is pushed, but the pull request could not be opened"; return 1; }
  rm -rf "$dir"
  SAID="opened ${got##*$'\n'}"
}

_fscores_merge() {
  local app="$1" repo="$2" base files oid
  { read -r base; read -r files; } <<< "$(gh api "repos/$FSCORES_ORG/$repo/compare/main...$BRANCH" --jq '.merge_base_commit.sha, (.files | map(.filename) | join(" "))' 2>/dev/null)"
  oid="$(gh pr view "$NUMBER" -R "$FSCORES_ORG/$repo" --json headRefOid -q .headRefOid 2>/dev/null)"
  [ -n "$base" ] && [ -n "$oid" ] || { SAID="#$NUMBER could not be read"; return 1; }
  [ "$files" = README.md ] || { SAID="#$NUMBER changes more than README.md; look at it on GitHub"; return 1; }
  _fscores_raw "$repo" "$base" > "$WORK/$app/before.md" && _fscores_raw "$repo" "$oid" > "$WORK/$app/after.md" || { SAID="#$NUMBER's README could not be read"; return 1; }
  _fscores_tool agrees --app "$app" --scores "$WORK/scores.json" --before "$WORK/$app/before.md" --after "$WORK/$app/after.md" >/dev/null || { SAID="#$NUMBER changes more than the section; look at it on GitHub"; return 1; }
  gh pr checks "$NUMBER" -R "$FSCORES_ORG/$repo" > "$WORK/$app/checks" 2>&1
  case $? in
    0) ;;
    8) SAID="#$NUMBER waits for its checks; run this again later"; return 1 ;;
    *) grep -q "no checks reported" "$WORK/$app/checks" && SAID="#$NUMBER has no checks yet; run this again later" || SAID="#$NUMBER has a failed check; look at it on GitHub"
       return 1 ;;
  esac
  gh pr merge "$NUMBER" -R "$FSCORES_ORG/$repo" --merge --match-head-commit "$oid" >/dev/null || { SAID="#$NUMBER could not be merged"; return 1; }
  SAID="merged #$NUMBER"
}

_fscores() {
  local mode=open a app repo here WORK TOOLS STATE SAID NUMBER BRANCH faults=0
  local -a wanted rows
  local -A repos
  case "${1:-}" in
    ""|-h|--help|help) _fscores_help; return ;;
    --version) echo "fscores $FSCORES_VERSION"; return ;;
    --check) mode=check; shift ;;
    --merge) mode=merge; shift ;;
    --all) mode=all; shift; [ $# = 0 ] || { echo "STOP: --all takes no app"; return 1; } ;;
    -*) echo "fscores: unknown argument $1"; _fscores_help; return 1 ;;
  esac
  for a in gh git python3 curl; do type "$a" >/dev/null 2>&1 || { echo "STOP: $a is not installed"; return 1; }; done
  gh auth status >/dev/null 2>&1 || { echo "STOP: gh is not signed in; run: gh auth login"; return 1; }
  WORK="$(mktemp -d)" || return 1
  trap 'rm -rf "$WORK"' EXIT
  here="${FSCORES_FILE:A:h}"
  if [ -f "$here/readmes.py" ] && [ -f "$here/../spec/ids.json" ]; then
    TOOLS="$here"
  else
    gh repo clone "$FSCORES_ORG/formadaptor" "$WORK/formadaptor" -- -q --depth 1 || { echo "STOP: formadaptor could not be fetched"; return 1; }
    TOOLS="$WORK/formadaptor/scripts"
    [ -f "$TOOLS/readmes.py" ] || { echo "STOP: formadaptor's main has no scripts/readmes.py yet; merge its pull request first"; return 1; }
  fi
  curl -fsS -m 30 -o "$WORK/scores.json" "$FSCORES_SITE/benchmarks/data/scores.json" || { echo "STOP: $FSCORES_SITE/benchmarks/data/scores.json is not there yet; the website has to be released first"; return 1; }
  rows=("${(@f)$(_fscores_tool apps --scores "$WORK/scores.json")}")
  [ -n "${rows[1]}" ] || { echo "STOP: the scores file could not be read"; return 1; }
  for a in "${rows[@]}"; do repos[${a%% *}]="${a#* }"; done
  wanted=("$@")
  [ $# != 0 ] || wanted=("${(@)rows%% *}")
  for app in "${wanted[@]}"; do [ -n "${repos[$app]:-}" ] || { echo "STOP: $app has no benchmark; the names are: ${(j: :)${(@)rows%% *}}"; return 1; }; done
  [ "$mode" = check ] || [ "$mode" = merge ] || ssh-add --apple-use-keychain "$FSCORES_KEY" >/dev/null 2>&1
  for app in "${wanted[@]}"; do
    repo="${repos[$app]}"
    _fscores_look "$app" "$repo"
    case "$mode:$STATE" in
      open:ready|all:ready) _fscores_open "$app" "$repo" || faults=$((faults + 1)) ;;
      merge:open) _fscores_merge "$app" "$repo" || faults=$((faults + 1)) ;;
      *:stop) faults=$((faults + 1)) ;;
    esac
    printf '%-14s %s\n' "$app" "$SAID"
  done
  [ "$mode" != check ] || return 0
  [ "$faults" = 0 ] || { echo "$faults of ${#wanted[@]} need a look; the lines above say why. It is safe to run this again."; return 1; }
}

[[ "$ZSH_EVAL_CONTEXT" != toplevel ]] || fscores "$@"
