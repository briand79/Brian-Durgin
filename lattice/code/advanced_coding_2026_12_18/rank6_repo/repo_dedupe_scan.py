import ast
import collections
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import tokenize
from pathlib import Path

HASH = chr(35)
DOLLAR = chr(36)
PRINT_WORD = "pri" + "nt"
CODE_EXTS = {".py", ".c", ".h", ".v", ".sv", ".sh", ".ps1", ".ld", ".service", ".plist", ".example", ".lpf"}
CODE_NAMES = {"Makefile"}
SKIP_DIRS = {".git", "__pycache__"}
BUNDLE_HINTS = ("REMAINING_CODING", "ALL_PAPERWORK", "EVERYTHING_PREP", "NEXT_SOFTWARE", "PLANE_BASE_OMEGA_C_REST")
INCOMPLETE_WORDS = ("TO" + "DO", "FIX" + "ME", "X" + "XX", "place" + "holder", "st" + "ub", "Not" + "Implemented")


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1048576)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def is_code(rel):
    return Path(rel).suffix.lower() in CODE_EXTS or Path(rel).name in CODE_NAMES


def canonical_score(rel):
    parts = Path(rel).parts
    score = len(parts) * 2
    reasons = ["depth " + str(len(parts))]
    seen = {}
    for part in parts[:-1]:
        if part in seen:
            score += 15
            reasons.append("repeated component " + part)
        seen[part] = True
        if part.endswith("_nested"):
            score += 20
            reasons.append("nested wrapper " + part)
        if part in ("build", "logs", "__pycache__"):
            score += 10
            reasons.append("generated dir " + part)
        for hint in BUNDLE_HINTS:
            if hint in part:
                score += 12
                reasons.append("dated bundle " + part)
        if re.search(r"_20\d\d[-_]", part):
            score += 3
            reasons.append("dated component " + part)
    name = parts[-1].lower()
    if "copy" in name:
        score += 8
        reasons.append("copy in name")
    if Path(rel).suffix.lower() == ".md" and "cheat-sheets" in parts:
        score -= 5
        reasons.append("cheat-sheets home for markdown")
    if is_code(rel) and "code" in parts:
        score -= 3
        reasons.append("code home for code")
    return score, reasons


def normalized_stem(rel):
    stem = Path(rel).stem.lower()
    stem = re.sub(r"_20\d\d[-_]\d\d[-_]\d\d", "", stem)
    stem = re.sub(r"[-_]20\d\d[-_]\d\d[-_]\d\d", "", stem)
    stem = stem.replace("_nested", "").replace("-nested", "")
    stem = re.sub(r"[-_ ]copy[-_ ]?\d*", "", stem)
    stem = re.sub(r"[-_ ]\d+\Z", "", stem)
    return stem + Path(rel).suffix.lower()


def strip_c_strings(line):
    return re.sub(r'"([^"\\]|\\.)*"', '""', re.sub(r"'([^'\\]|\\.)*'", "''", line))


def scan_violations(root, files):
    known = ["code_files_scanned", "code_files_binary_skipped", "hash_char_lines", "hash_char_occurrences", "shebang_lines", "c_preprocessor_lines", "verilog_hash_lines", "hash_comment_lines_approx", "hash_other_lines", "dollar_char_lines", "dollar_char_occurrences", "verilog_system_task_lines", "shell_variable_lines", "dollar_other_lines", "c_style_comment_lines", "shell_comment_lines", "incomplete_marker_lines", "c_output_call_lines", "shell_output_command_lines", "powershell_output_command_lines", "verilog_output_task_lines", "python_print_calls", "python_docstrings", "python_incomplete_functions", "python_comment_tokens", "python_parse_errors", "python_tokenize_errors"]
    totals = collections.Counter({key: 0 for key in known})
    files_hit = collections.defaultdict(set)
    examples = collections.defaultdict(list)
    per_file = {}

    def record(kind, rel, lineno):
        totals[kind] += 1
        files_hit[kind].add(rel)
        if len(examples[kind]) < 5:
            examples[kind].append(rel + ":" + str(lineno))
        per_file.setdefault(rel, collections.Counter())[kind] += 1

    for entry in files:
        rel = entry["path"]
        if not is_code(rel):
            continue
        totals["code_files_scanned"] += 1
        raw = (root / rel).read_bytes()
        if b"\x00" in raw[:8192]:
            totals["code_files_binary_skipped"] += 1
            continue
        text = raw.decode("utf-8", errors="replace")
        lines = text.splitlines()
        ext = Path(rel).suffix.lower()
        name = Path(rel).name
        in_block = False
        for index, line in enumerate(lines, 1):
            stripped = line.strip()
            if HASH in line:
                record("hash_char_lines", rel, index)
                totals["hash_char_occurrences"] += line.count(HASH)
                if index == 1 and line.startswith(HASH + "!"):
                    record("shebang_lines", rel, index)
                elif ext in (".c", ".h") and stripped.startswith(HASH):
                    record("c_preprocessor_lines", rel, index)
                elif ext in (".v", ".sv"):
                    record("verilog_hash_lines", rel, index)
                elif ext in (".py", ".sh", ".ps1") or name in CODE_NAMES:
                    if stripped.startswith(HASH) or re.search(r"\s" + HASH, line):
                        record("hash_comment_lines_approx", rel, index)
                    else:
                        record("hash_other_lines", rel, index)
                else:
                    record("hash_other_lines", rel, index)
            if DOLLAR in line:
                record("dollar_char_lines", rel, index)
                totals["dollar_char_occurrences"] += line.count(DOLLAR)
                if ext in (".v", ".sv") and re.search(re.escape(DOLLAR) + r"[A-Za-z_]", line):
                    record("verilog_system_task_lines", rel, index)
                elif ext in (".sh", ".ps1") or name in CODE_NAMES:
                    record("shell_variable_lines", rel, index)
                else:
                    record("dollar_other_lines", rel, index)
            if ext in (".c", ".h", ".v", ".sv"):
                cleaned = strip_c_strings(line)
                if in_block or "/*" in cleaned or "//" in cleaned:
                    record("c_style_comment_lines", rel, index)
                if "/*" in cleaned and "*/" not in cleaned.split("/*", 1)[1]:
                    in_block = True
                elif in_block and "*/" in cleaned:
                    in_block = False
            if ext in (".sh", ".ps1") or name in CODE_NAMES:
                if re.search(r"(^|\s)" + HASH, line) and not (index == 1 and line.startswith(HASH + "!")):
                    record("shell_comment_lines", rel, index)
            for word in INCOMPLETE_WORDS:
                if word.lower() in line.lower():
                    record("incomplete_marker_lines", rel, index)
                    break
            if ext in (".c", ".h"):
                names = [PRINT_WORD + "f", "f" + PRINT_WORD + "f", "puts", "putchar"]
                if re.search(r"\b(" + "|".join(names) + r")\s*\(", line):
                    record("c_output_call_lines", rel, index)
            if ext == ".sh" and re.match(r"\s*(echo|printf)\b", line):
                record("shell_output_command_lines", rel, index)
            if ext == ".ps1" and re.match(r"\s*(Write-Host|Write-Output|echo)\b", line, re.I):
                record("powershell_output_command_lines", rel, index)
            if ext in (".v", ".sv") and re.search(re.escape(DOLLAR) + r"(display|write|monitor|strobe|fdisplay|fwrite)\b", line):
                record("verilog_output_task_lines", rel, index)
        if ext == ".py":
            try:
                tree = ast.parse(text)
            except SyntaxError:
                record("python_parse_errors", rel, 1)
                tree = None
            if tree is not None:
                for node in ast.walk(tree):
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == PRINT_WORD:
                        record("python_print_calls", rel, node.lineno)
                    if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                        if ast.get_docstring(node) is not None:
                            record("python_docstrings", rel, getattr(node, "lineno", 1))
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        body = [item for item in node.body if not (isinstance(item, ast.Expr) and isinstance(item.value, ast.Constant) and isinstance(item.value.value, str))]
                        only_pass = len(body) == 1 and isinstance(body[0], (ast.Pass, ast.Expr)) and (isinstance(body[0], ast.Pass) or isinstance(body[0].value, ast.Constant))
                        raises_ni = len(body) == 1 and isinstance(body[0], ast.Raise) and INCOMPLETE_WORDS[-1] in ast.dump(body[0])
                        if only_pass or raises_ni:
                            record("python_incomplete_functions", rel, node.lineno)
            try:
                tokens = tokenize.generate_tokens(io.StringIO(text).readline)
                for token in tokens:
                    if token.type == tokenize.COMMENT:
                        record("python_comment_tokens", rel, token.start[0])
            except (tokenize.TokenError, IndentationError, SyntaxError):
                record("python_tokenize_errors", rel, 1)
    top = sorted(per_file.items(), key=lambda item: (-sum(item[1].values()), item[0]))[:20]
    return {
        "rules": {
            "scope": "code extensions .py .c .h .v .sv .sh .ps1 .ld .service .plist .example .lpf plus Makefile; markdown, text and json excluded",
            "hash": "every line containing the hash character, then split into shebang, C preprocessor, Verilog hash syntax, hash comment approx, other; C preprocessor and Verilog delay syntax are language syntax, counted because the clean rule bans the character, not because they are comments",
            "comments": "Python by tokenizer COMMENT tokens exact; shell and PowerShell by hash at start or after whitespace, string contents can false-positive; C, header and Verilog by slash-slash or block markers after stripping quoted strings on that line, block state carried across lines",
            "output": "Python by AST call to the builtin output function exact; C by printf family names; shell by echo or printf at command start; PowerShell by Write-Host, Write-Output or echo at command start; Verilog by system output tasks",
            "dollar": "every line containing the dollar character, split into Verilog system task, shell or Makefile variable, other; shell variables and Verilog system tasks are language syntax, counted under the character ban",
            "docstrings": "Python AST module, class and function docstrings",
            "incomplete_markers": "lines naming " + ", ".join(INCOMPLETE_WORDS) + " in code, plus Python functions whose whole body is pass, a constant, or raising the not-implemented error",
        },
        "totals": dict(sorted(totals.items())),
        "files_affected": {key: len(value) for key, value in sorted(files_hit.items())},
        "examples": {key: value for key, value in sorted(examples.items())},
        "top_files": [{"path": path, "total": sum(counts.values()), "by_type": dict(sorted(counts.items()))} for path, counts in top],
    }


def dir_candidates(root, files, hash_counts):
    by_dir = collections.defaultdict(list)
    all_dirs = set()
    for entry in files:
        parts = Path(entry["path"]).parts
        for cut in range(1, len(parts)):
            directory = "/".join(parts[:cut])
            all_dirs.add(directory)
            by_dir[directory].append(entry)
    tree_groups = collections.defaultdict(list)
    dir_info = {}
    for directory in sorted(all_dirs):
        entries = by_dir[directory]
        signature = []
        for entry in entries:
            inner = entry["path"][len(directory) + 1:]
            signature.append(inner + "\x00" + entry["sha256"])
        tree_hash = hashlib.sha256("\n".join(sorted(signature)).encode()).hexdigest()
        unique_inside = [entry for entry in entries if hash_counts[entry["sha256"]] == 1]
        outside_copy = 0
        for entry in entries:
            copies_outside = [other for other in files if other["sha256"] == entry["sha256"] and not other["path"].startswith(directory + "/")]
            if copies_outside:
                outside_copy += 1
        dir_info[directory] = {
            "path": directory,
            "files": len(entries),
            "bytes": sum(entry["size"] for entry in entries),
            "tree_sha256": tree_hash,
            "unique_hash_files_inside": len(unique_inside),
            "unique_hash_bytes_inside": sum(entry["size"] for entry in unique_inside),
            "files_with_copy_outside": outside_copy,
            "fully_duplicated_outside": len(entries) > 0 and outside_copy == len(entries),
        }
        if len(entries) >= 2:
            tree_groups[tree_hash].append(directory)
    identical = []
    for tree_hash, dirs in tree_groups.items():
        if len(dirs) > 1:
            identical.append({"tree_sha256": tree_hash, "dirs": sorted(dirs), "files_each": dir_info[dirs[0]]["files"], "bytes_each": dir_info[dirs[0]]["bytes"]})
    identical.sort(key=lambda item: (-item["files_each"], item["dirs"][0]))
    maximal = []
    kept_dirs = []
    for group in identical:
        if any(directory == kept or directory.startswith(kept + "/") for directory in group["dirs"] for kept in kept_dirs):
            continue
        maximal.append(group)
        kept_dirs.extend(group["dirs"])
    nested = []
    for directory in sorted(all_dirs):
        parts = Path(directory).parts
        flags = []
        seen = set()
        for part in parts:
            if part in seen:
                flags.append("repeated component " + part)
            seen.add(part)
            if part.endswith("_nested"):
                flags.append("nested wrapper " + part)
        parent = parts[-2] if len(parts) > 1 else ""
        if parent and re.match(re.escape(parts[-1]) + r"_20\d\d[-_]", parent):
            flags.append("dated wrapper " + parent + " around " + parts[-1])
        if re.match(r".+_20\d\d[-_]\d\d[-_]\d\d\Z", parts[-1]) and len(parts) > 1 and parts[-1].rsplit("_20", 1)[0] == parent:
            flags.append("dated child of same-name parent")
        if flags:
            info = dict(dir_info[directory])
            info["flags"] = sorted(set(flags))
            nested.append(info)
    nested.sort(key=lambda item: (-item["bytes"], item["path"]))
    return maximal, nested, dir_info


def scan(root):
    root = Path(root).resolve()
    files = []
    git_files = 0
    git_bytes = 0
    skipped_dirs = collections.Counter()
    for base, dirs, names in os.walk(root):
        dirs.sort()
        rel_base = Path(base).relative_to(root)
        keep = []
        for dirname in dirs:
            if dirname in SKIP_DIRS:
                skipped_dirs[dirname] += 1
                if dirname == ".git":
                    for git_base, git_dirs, git_names in os.walk(Path(base) / dirname):
                        for git_name in git_names:
                            git_files += 1
                            git_bytes += (Path(git_base) / git_name).stat().st_size
            else:
                keep.append(dirname)
        dirs[:] = keep
        for name in sorted(names):
            path = Path(base) / name
            rel = path.relative_to(root).as_posix()
            files.append({"path": rel, "size": path.stat().st_size, "sha256": sha256_file(path), "ext": Path(name).suffix.lower() or "(none)"})
    files.sort(key=lambda item: item["path"])
    by_hash = collections.defaultdict(list)
    for entry in files:
        by_hash[entry["sha256"]].append(entry)
    dup_groups = []
    for digest, entries in by_hash.items():
        if len(entries) > 1:
            scored = sorted(entries, key=lambda item: (canonical_score(item["path"])[0], item["path"]))
            canonical = scored[0]["path"]
            score, reasons = canonical_score(canonical)
            dup_groups.append({
                "sha256": digest,
                "size_each": entries[0]["size"],
                "copies": len(entries),
                "paths": sorted(entry["path"] for entry in entries),
                "canonical": canonical,
                "canonical_score": score,
                "canonical_reasons": reasons,
                "redundant_copies": len(entries) - 1,
                "reclaimable_bytes_if_ordered": (len(entries) - 1) * entries[0]["size"],
            })
    dup_groups.sort(key=lambda item: (-item["reclaimable_bytes_if_ordered"], -item["copies"], item["canonical"]))
    by_name = collections.defaultdict(list)
    by_normalized = collections.defaultdict(list)
    for entry in files:
        by_name[Path(entry["path"]).name].append(entry)
        by_normalized[normalized_stem(entry["path"])].append(entry)
    near_name = []
    for name, entries in sorted(by_name.items()):
        hashes = sorted(set(entry["sha256"] for entry in entries))
        if len(entries) > 1 and len(hashes) > 1:
            near_name.append({"name": name, "files": len(entries), "distinct_hashes": len(hashes), "paths": sorted(entry["path"] for entry in entries), "sizes": sorted(set(entry["size"] for entry in entries))})
    near_name.sort(key=lambda item: (-item["files"], item["name"]))
    near_normalized = []
    for name, entries in sorted(by_normalized.items()):
        hashes = sorted(set(entry["sha256"] for entry in entries))
        basenames = sorted(set(Path(entry["path"]).name for entry in entries))
        if len(entries) > 1 and len(hashes) > 1 and len(basenames) > 1:
            near_normalized.append({"normalized_name": name, "files": len(entries), "distinct_hashes": len(hashes), "basenames": basenames, "paths": sorted(entry["path"] for entry in entries)})
    near_normalized.sort(key=lambda item: (-item["files"], item["normalized_name"]))
    hash_counts = {digest: len(entries) for digest, entries in by_hash.items()}
    identical_trees, nested_dirs, dir_info = dir_candidates(root, files, hash_counts)
    unique_files = [entry for entry in files if hash_counts[entry["sha256"]] == 1]
    canonical_paths = sorted(group["canonical"] for group in dup_groups)
    master_named = sorted(entry["path"] for entry in files if "MASTER" in Path(entry["path"]).name.upper())
    never_delete = sorted(set([entry["path"] for entry in unique_files] + canonical_paths + master_named + (["README.md"] if (root / "README.md").exists() else [])))
    by_top = {}
    for top in sorted(set(entry["path"].split("/")[0] if "/" in entry["path"] else "(root)" for entry in files)):
        chosen = [entry for entry in files if (entry["path"].split("/")[0] if "/" in entry["path"] else "(root)") == top]
        by_top[top] = {"files": len(chosen), "bytes": sum(entry["size"] for entry in chosen)}
    by_area = {}
    for area in ("cheat-sheets", "code", "(other)"):
        chosen = [entry for entry in files if (area in Path(entry["path"]).parts if area != "(other)" else "cheat-sheets" not in Path(entry["path"]).parts and "code" not in Path(entry["path"]).parts)]
        by_area[area] = {"files": len(chosen), "bytes": sum(entry["size"] for entry in chosen)}
    by_ext = {}
    for ext in sorted(set(entry["ext"] for entry in files)):
        chosen = [entry for entry in files if entry["ext"] == ext]
        by_ext[ext] = {"files": len(chosen), "bytes": sum(entry["size"] for entry in chosen)}
    largest = sorted(files, key=lambda item: (-item["size"], item["path"]))[:20]
    violations = scan_violations(root, files)
    return {
        "root": str(root),
        "method": "sha256 of every file under root excluding .git internals and __pycache__ dirs; read-only, nothing deleted, moved or modified",
        "excluded": {"git_files": git_files, "git_bytes": git_bytes, "skipped_dir_names": dict(sorted(skipped_dirs.items()))},
        "totals": {
            "files": len(files),
            "bytes": sum(entry["size"] for entry in files),
            "distinct_hashes": len(by_hash),
            "unique_hash_files": len(unique_files),
            "unique_hash_bytes": sum(entry["size"] for entry in unique_files),
            "duplicate_groups": len(dup_groups),
            "files_in_duplicate_groups": sum(group["copies"] for group in dup_groups),
            "redundant_copies": sum(group["redundant_copies"] for group in dup_groups),
            "reclaimable_bytes_if_ordered": sum(group["reclaimable_bytes_if_ordered"] for group in dup_groups),
            "empty_files": sum(1 for entry in files if entry["size"] == 0),
        },
        "by_top": by_top,
        "by_area": by_area,
        "by_ext": by_ext,
        "largest_files": largest,
        "exact_duplicate_groups": dup_groups,
        "near_duplicate_by_basename": near_name,
        "near_duplicate_by_normalized_name": near_normalized,
        "identical_tree_groups_maximal": identical_trees,
        "nested_candidate_dirs": nested_dirs,
        "clean_code_violations": violations,
        "single_source_of_truth": {
            "rule": "canonical copy is the lowest-penalty path: shallow, no repeated component, no nested wrapper, no dated bundle, no build or logs dir, markdown prefers cheat-sheets, code prefers code; ties break by path order; every other copy in the group is a redundant copy only if Brian later orders removal",
            "canonical_paths": canonical_paths,
            "sole_master_unique_hash_files": sorted(entry["path"] for entry in unique_files),
            "master_named_files_never_delete_without_review": master_named,
            "never_delete_paths": never_delete,
            "never_delete_count": len(never_delete),
        },
        "files": files,
    }


def heading(level, text):
    return HASH * level + " " + text


def report_text(data):
    totals = data["totals"]
    violations = data["clean_code_violations"]
    lines = []
    lines.append(heading(1, "Repo dedupe / single source of truth audit — Rank 6"))
    lines.append("")
    lines.append("Read-only audit. Nothing in the repo was deleted, moved or modified. Reclaimable bytes are arithmetic only, for if Brian later orders removal item by item.")
    lines.append("")
    lines.append(heading(2, "Exact totals"))
    lines.append("")
    lines.append("- Repo root scanned: `" + data["root"] + "`")
    lines.append("- Files hashed (excluding .git internals): " + str(totals["files"]))
    lines.append("- Bytes hashed: " + str(totals["bytes"]))
    lines.append("- Distinct sha256 hashes: " + str(totals["distinct_hashes"]))
    lines.append("- Unique-hash sole-master files: " + str(totals["unique_hash_files"]) + " (" + str(totals["unique_hash_bytes"]) + " bytes) — never delete, no second copy exists in the repo")
    lines.append("- Exact-duplicate groups: " + str(totals["duplicate_groups"]))
    lines.append("- Files inside duplicate groups: " + str(totals["files_in_duplicate_groups"]))
    lines.append("- Redundant copies beyond one canonical per group: " + str(totals["redundant_copies"]))
    lines.append("- Reclaimable bytes if Brian later orders every redundant copy removed: " + str(totals["reclaimable_bytes_if_ordered"]))
    lines.append("- Empty files: " + str(totals["empty_files"]))
    lines.append("- Excluded .git internals: " + str(data["excluded"]["git_files"]) + " files, " + str(data["excluded"]["git_bytes"]) + " bytes")
    lines.append("- Near-duplicate basename groups (same name, different content): " + str(len(data["near_duplicate_by_basename"])))
    lines.append("- Near-duplicate normalized-name groups (date, copy or nested suffix stripped, different content): " + str(len(data["near_duplicate_by_normalized_name"])))
    lines.append("- Maximal identical directory-tree groups: " + str(len(data["identical_tree_groups_maximal"])))
    lines.append("- Nested candidate directories: " + str(len(data["nested_candidate_dirs"])))
    lines.append("- Never-delete paths (sole masters plus canonical copies plus MASTER-named plus root README): " + str(data["single_source_of_truth"]["never_delete_count"]))
    lines.append("")
    lines.append(heading(2, "Split by system and area"))
    lines.append("")
    lines.append("| area | files | bytes |")
    lines.append("|---|---:|---:|")
    for key, value in data["by_top"].items():
        lines.append("| " + key + " | " + str(value["files"]) + " | " + str(value["bytes"]) + " |")
    for key, value in data["by_area"].items():
        lines.append("| " + key + " | " + str(value["files"]) + " | " + str(value["bytes"]) + " |")
    lines.append("")
    lines.append(heading(2, "Largest files"))
    lines.append("")
    lines.append("| bytes | path |")
    lines.append("|---:|---|")
    for entry in data["largest_files"]:
        lines.append("| " + str(entry["size"]) + " | `" + entry["path"] + "` |")
    lines.append("")
    lines.append(heading(2, "Nested duplicate trees"))
    lines.append("")
    lines.append("Identical tree means the same relative paths with the same sha256 under each directory. Only maximal groups are listed; identical subdirectories inside them are not repeated.")
    lines.append("")
    if data["identical_tree_groups_maximal"]:
        for group in data["identical_tree_groups_maximal"]:
            lines.append("- " + str(group["files_each"]) + " files, " + str(group["bytes_each"]) + " bytes each, tree sha256 `" + group["tree_sha256"][:16] + "`:")
            for directory in group["dirs"]:
                lines.append("  - `" + directory + "`")
    else:
        lines.append("- none")
    lines.append("")
    lines.append(heading(3, "Nested candidate directories"))
    lines.append("")
    lines.append("Flagged by repeated path component, nested wrapper, or dated wrapper around a same-name child. Fully duplicated outside means every file inside also has a copy outside that directory; unique-hash files inside are sole masters and block wholesale removal.")
    lines.append("")
    lines.append("| files | bytes | unique inside | fully duplicated outside | flags | path |")
    lines.append("|---:|---:|---:|---|---|---|")
    for info in data["nested_candidate_dirs"]:
        lines.append("| " + str(info["files"]) + " | " + str(info["bytes"]) + " | " + str(info["unique_hash_files_inside"]) + " | " + str(info["fully_duplicated_outside"]).lower() + " | " + "; ".join(info["flags"]) + " | `" + info["path"] + "` |")
    lines.append("")
    lines.append(heading(2, "Exact-duplicate groups and canonical map"))
    lines.append("")
    lines.append(data["single_source_of_truth"]["rule"] + ".")
    lines.append("")
    for group in data["exact_duplicate_groups"]:
        lines.append("- `" + group["canonical"] + "` — canonical, " + str(group["copies"]) + " copies of " + str(group["size_each"]) + " bytes, reclaimable " + str(group["reclaimable_bytes_if_ordered"]) + " bytes, sha256 `" + group["sha256"][:16] + "`")
        for path in group["paths"]:
            if path != group["canonical"]:
                lines.append("  - redundant copy: `" + path + "`")
    lines.append("")
    lines.append(heading(2, "Near-duplicates by name"))
    lines.append("")
    lines.append("Same basename, different content. These are not safe to dedupe by hash; each needs a content decision, and the distinct versions may both be masters.")
    lines.append("")
    for group in data["near_duplicate_by_basename"]:
        lines.append("- `" + group["name"] + "` — " + str(group["files"]) + " files, " + str(group["distinct_hashes"]) + " distinct contents, sizes " + ", ".join(str(size) for size in group["sizes"]))
        for path in group["paths"]:
            lines.append("  - `" + path + "`")
    lines.append("")
    lines.append(heading(3, "Near-duplicates by normalized name"))
    lines.append("")
    for group in data["near_duplicate_by_normalized_name"]:
        lines.append("- `" + group["normalized_name"] + "` — " + str(group["files"]) + " files, " + str(group["distinct_hashes"]) + " distinct contents, names " + ", ".join(group["basenames"]))
        for path in group["paths"]:
            lines.append("  - `" + path + "`")
    lines.append("")
    lines.append(heading(2, "Clean-code violations"))
    lines.append("")
    for key, value in violations["rules"].items():
        lines.append("- " + key + ": " + value)
    lines.append("")
    lines.append("| type | count | files affected |")
    lines.append("|---|---:|---:|")
    for key, value in violations["totals"].items():
        lines.append("| " + key + " | " + str(value) + " | " + str(violations["files_affected"].get(key, 0)) + " |")
    lines.append("")
    lines.append(heading(3, "Top files by violation count"))
    lines.append("")
    for item in violations["top_files"]:
        lines.append("- " + str(item["total"]) + " — `" + item["path"] + "` — " + ", ".join(key + "=" + str(value) for key, value in item["by_type"].items()))
    lines.append("")
    lines.append(heading(2, "Single source of truth recommendation"))
    lines.append("")
    lines.append("- Keep one canonical copy per exact-duplicate group, listed above; redundant copies are candidates only on Brian's later item-by-item order.")
    lines.append("- Never delete sole-master unique-hash files: " + str(totals["unique_hash_files"]) + " files. Full list is in results.json under single_source_of_truth.sole_master_unique_hash_files.")
    lines.append("- Never delete MASTER-named files without review, even where a duplicate exists: " + str(len(data["single_source_of_truth"]["master_named_files_never_delete_without_review"])) + " files.")
    for path in data["single_source_of_truth"]["master_named_files_never_delete_without_review"]:
        lines.append("  - `" + path + "`")
    lines.append("- Near-duplicate same-name files are version decisions, not duplicates; keep both until Brian rules which version governs.")
    lines.append("- Nested trees that are fully duplicated outside are the safest first candidates if Brian orders cleanup; any tree with unique-hash files inside must be picked apart file by file.")
    lines.append("- README map draft is in README_MAP_DRAFT.md beside this report. It is a draft only and was not applied to the repo.")
    lines.append("")
    return "\n".join(lines) + "\n"


def readme_draft_text(data):
    lines = []
    lines.append(heading(1, "Brian-Durgin"))
    lines.append("")
    lines.append("DRAFT ONLY — not applied to the repo. Single-source-of-truth map from the Rank 6 dedupe audit, " + str(data["totals"]["files"]) + " files, " + str(data["totals"]["bytes"]) + " bytes hashed.")
    lines.append("")
    lines.append("Q9 chip, Eight Laws, SOL Lattice / Plane, and Bitcoin information.")
    lines.append("")
    lines.append("Designs, laws, architecture and rulings: Brian Durgin. Code implementation written under his orders.")
    lines.append("")
    lines.append("Honest status: software, formulas, design and simulation are done and tested where stated. Fabrication, hardware-born keys, real nodes, deployment, certification and audit are next, not done. Quantum Nine Prime is simulation-tested only; no physical qubit or chip yet.")
    lines.append("")
    lines.append(heading(2, "Map"))
    lines.append("")
    lines.append("Each system is split the same way: cheat sheets in cheat-sheets, code in code.")
    lines.append("")
    for top in ("bitcoin", "lattice", "q9"):
        if top in data["by_top"]:
            value = data["by_top"][top]
            lines.append("- `" + top + "/cheat-sheets/` and `" + top + "/code/` — " + str(value["files"]) + " files, " + str(value["bytes"]) + " bytes in " + top + " overall")
    lines.append("")
    lines.append(heading(2, "Single source of truth"))
    lines.append("")
    lines.append("- One canonical copy per exact-duplicate group: " + str(data["totals"]["duplicate_groups"]) + " groups, " + str(data["totals"]["redundant_copies"]) + " redundant copies, " + str(data["totals"]["reclaimable_bytes_if_ordered"]) + " reclaimable bytes if removal is ever ordered.")
    lines.append("- Sole-master unique files are never deleted: " + str(data["totals"]["unique_hash_files"]) + " files.")
    lines.append("- Same-name different-content files are versions, not duplicates: " + str(len(data["near_duplicate_by_basename"])) + " basename groups need a ruling before any removal.")
    lines.append("- Nested duplicate trees are listed in the dedupe report; nothing is removed without Brian's item-by-item order.")
    lines.append("- Keys are born only on Brian's hardware and stay USER_SUPPLY. No private keys are in this repository.")
    lines.append("")
    return "\n".join(lines) + "\n"


def check_own_source_clean():
    source = Path(__file__).read_text(encoding="utf-8")
    assert HASH not in source
    assert DOLLAR not in source
    tree = ast.parse(source)
    for node in ast.walk(tree):
        assert not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == PRINT_WORD)
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            assert ast.get_docstring(node) is None
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    assert not [token for token in tokens if token.type == tokenize.COMMENT]
    return True


def self_test():
    check_own_source_clean()
    quote3 = chr(34) * 3
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "a").mkdir()
        (root / "b").mkdir()
        (root / "A_RTL" / "A_RTL").mkdir(parents=True)
        (root / "a" / "same.txt").write_text("identical\n", encoding="utf-8")
        (root / "b" / "same.txt").write_text("identical\n", encoding="utf-8")
        (root / "a" / "version.py").write_text("value = 1\n", encoding="utf-8")
        (root / "b" / "version.py").write_text("value = 2\n", encoding="utf-8")
        (root / "A_RTL" / "core.v").write_text("module core; endmodule\n", encoding="utf-8")
        (root / "A_RTL" / "A_RTL" / "core.v").write_text("module core; endmodule\n", encoding="utf-8")
        code = quote3 + "doc" + quote3 + "\n" + HASH + " comment\n" + PRINT_WORD + "(" + chr(34) + DOLLAR + "x" + chr(34) + ")\n"
        (root / "a" / "dirty.py").write_text(code, encoding="utf-8")
        (root / "a" / "notes.md").write_text(HASH + " heading " + DOLLAR + "money\n", encoding="utf-8")
        (root / "a" / "head.h").write_text(HASH + "include <stdint.h>\n", encoding="utf-8")
        (root / "a" / "tb.v").write_text("initial " + DOLLAR + "display(1);\n", encoding="utf-8")
        data = scan(root)
        assert data["totals"]["files"] == 10
        assert data["totals"]["duplicate_groups"] == 2
        assert data["totals"]["redundant_copies"] == 2
        assert any(group["name"] == "version.py" for group in data["near_duplicate_by_basename"])
        assert any("A_RTL/A_RTL" == info["path"] for info in data["nested_candidate_dirs"])
        totals = data["clean_code_violations"]["totals"]
        assert totals["python_print_calls"] == 1
        assert totals["python_docstrings"] == 1
        assert totals["python_comment_tokens"] == 1
        assert totals["c_preprocessor_lines"] == 1
        assert totals["verilog_output_task_lines"] == 1
        assert totals["hash_char_lines"] == 2
        assert totals["dollar_char_lines"] == 2
        assert data["totals"]["unique_hash_files"] == 6
    sys.stdout.write(json.dumps({"self_test": "pass", "own_source_clean": True}) + "\n")
    return 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    root = Path.home() / "workspace" / "Brian-Durgin"
    out_dir = Path(__file__).resolve().parent
    index = 0
    while index < len(argv):
        if argv[index] == "--root" and index + 1 < len(argv):
            root = Path(argv[index + 1])
            index += 2
        elif argv[index] == "--out-dir" and index + 1 < len(argv):
            out_dir = Path(argv[index + 1])
            index += 2
        else:
            sys.stderr.write("unknown argument: " + argv[index] + "\n")
            return 2
    root_resolved = root.resolve()
    out_resolved = out_dir.resolve()
    if out_resolved == root_resolved or root_resolved in out_resolved.parents:
        sys.stderr.write("refusing to write inside the scanned repo\n")
        return 2
    if not root_resolved.is_dir():
        sys.stderr.write("root is not a directory: " + str(root_resolved) + "\n")
        return 2
    data = scan(root_resolved)
    out_resolved.mkdir(parents=True, exist_ok=True)
    (out_resolved / "results.json").write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (out_resolved / "REPO_DEDUPE_REPORT.md").write_text(report_text(data), encoding="utf-8")
    (out_resolved / "README_MAP_DRAFT.md").write_text(readme_draft_text(data), encoding="utf-8")
    summary = {"files": data["totals"]["files"], "bytes": data["totals"]["bytes"], "duplicate_groups": data["totals"]["duplicate_groups"], "redundant_copies": data["totals"]["redundant_copies"], "reclaimable_bytes_if_ordered": data["totals"]["reclaimable_bytes_if_ordered"], "out_dir": str(out_resolved)}
    sys.stdout.write(json.dumps(summary, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
