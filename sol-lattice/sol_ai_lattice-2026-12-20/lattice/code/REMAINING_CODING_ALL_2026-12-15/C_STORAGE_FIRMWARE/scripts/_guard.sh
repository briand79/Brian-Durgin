guard_dry_run() {
  for a in "$@"; do
    case "$a" in
      --execute|--yes|-y) echo "REFUSED: execution disabled (dry-run only, Brian's hardware, Brian's hand)" >&2; exit 3;;
      /dev/*) echo "REFUSED: real device target '$a' (dry-run only)" >&2; exit 3;;
    esac
  done
  case " $* " in *" --dry-run "*) ;; *) echo "REFUSED: pass --dry-run explicitly" >&2; exit 3;; esac
}
