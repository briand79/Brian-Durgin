import ast
import io
import os
import re
import subprocess
import tokenize

import pytest
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
GRADLE = os.path.join(REPO, "sol-lattice", "galactus255-native-mobile-2026-12-30", "android", "app", "build.gradle")
WORKFLOW = os.path.join(REPO, ".github", "workflows", "build-android-apk.yml")
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
FORBIDDEN = ["mora" + "dib", "quantum" + " 9", "quantum" + "-9", "quantum" + "_9", "six" + "-ring", "six" + " ring"]
SECRET_NAMES = [
    "ANDROID_KEYSTORE_BASE64",
    "ANDROID_KEYSTORE_PASSWORD",
    "ANDROID_KEY_ALIAS",
    "ANDROID_KEY_PASSWORD",
]
ENV_NAMES = [
    "ANDROID_KEYSTORE_PATH",
    "ANDROID_KEYSTORE_PASSWORD",
    "ANDROID_KEY_ALIAS",
    "ANDROID_KEY_PASSWORD",
]


def read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def walk_files(root):
    out = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in (".git", ".gradle", "build", "__pycache__", ".pytest_cache")]
        for name in files:
            out.append(os.path.join(base, name))
    return out


def load_workflow():
    data = yaml.safe_load(read(WORKFLOW))
    triggers = data.get("on", data.get(True))
    return data, triggers


def release_job():
    data, triggers = load_workflow()
    return data, triggers, data["jobs"]["build-android-release-apk"]


def job_runs(job):
    return "\n".join(s.get("run", "") for s in job["steps"])


def git_ls_files():
    proc = subprocess.run(
        ["git", "-C", REPO, "ls-files", "-z"],
        check=True,
        capture_output=True,
    )
    return [p.decode("utf-8") for p in proc.stdout.split(b"\0") if p]


def test_required_package_files_exist():
    for name in [
        "generate_release_keystore.sh",
        "generate_release_keystore.cmd",
        "test_android_release_signing.py",
        "README.md",
        "SHA256SUMS.txt",
    ]:
        path = os.path.join(HERE, name)
        assert os.path.isfile(path), path
        assert os.path.getsize(path) > 0, path


def test_gradle_release_signing_config():
    s = read(GRADLE)
    assert "signingConfigs" in s
    assert "releaseSigningReady" in s
    for name in ENV_NAMES:
        assert 'System.getenv("' + name + '")' in s or 'envValue("' + name + '")' in s
        assert name in s
    assert "storeFile file(releaseKeystorePath)" in s
    assert "storePassword releaseKeystorePassword" in s
    assert "keyAlias releaseKeyAlias" in s
    assert "keyPassword releaseKeyPassword" in s
    assert "signingConfig signingConfigs.release" in s
    assert "minifyEnabled false" in s
    assert "stashAndroidNavReadmes" in s
    assert "restoreAndroidNavReadmes" in s
    assert "README.md" in s
    debug_at = s.find("debug {")
    release_at = s.find("release {", s.find("buildTypes"))
    assert debug_at != -1
    assert release_at != -1
    assert "debuggable true" in s[debug_at:release_at]


def test_gradle_falls_back_when_env_unset():
    s = read(GRADLE)
    assert "if (releaseSigningReady)" in s
    assert "file(releaseKeystorePath).isFile()" in s
    assert "return \"\"" in s or "return ''" in s


def test_debug_workflow_job_preserved():
    data, triggers = load_workflow()
    assert "Sol Lattice AI Omega Prime" in data["name"]
    job = data["jobs"]["build-android-apk"]
    assert job["name"] == "Build Android debug APK"
    runs = job_runs(job)
    assert "gradle assembleDebug" in runs
    assert "app/build/outputs/apk/debug/app-debug.apk" in runs
    assert "android-debug-latest" in runs
    assert "sol-lattice-ai-omega-prime-debug.apk" in runs
    up = [s for s in job["steps"] if s.get("uses") == "actions/upload-artifact@v4"][0]
    assert up["with"]["name"] == "sol-lattice-ai-omega-prime-debug-apk"
    publish = [s for s in job["steps"] if s.get("name") == "Publish debug APK to GitHub Release"][0]
    assert "android-debug-latest" in publish["run"]
    assert data["permissions"]["contents"] == "write"


def test_release_workflow_job_structure():
    data, triggers, job = release_job()
    assert job["name"] == "Build and verify release-signed Android APK"
    assert job["runs-on"] == "ubuntu-latest"
    assert job["defaults"]["run"]["working-directory"] == "sol-lattice/galactus255-native-mobile-2026-12-30/android"
    uses = [s.get("uses", "") for s in job["steps"]]
    assert "actions/checkout@v4" in uses
    assert "actions/setup-java@v4" in uses
    assert "gradle/actions/setup-gradle@v4" in uses
    names = [s.get("name", "") for s in job["steps"]]
    assert "Detect production signing secrets" in names
    assert "Decode production keystore" in names
    assert "Generate ephemeral CI-only keystore" in names
    assert "Assemble release APK" in names
    assert "Verify release APK signature with apksigner" in names
    assert "Compute release APK SHA-256" in names
    assert "Upload production release APK artifact" in names
    assert "Upload CI-test release APK artifact" in names
    assert "Publish release APK to GitHub Release" in names
    assert "Remove temporary keystores" in names
    assert "sol-lattice/galactus255-native-mobile-2026-12-30/**" in triggers["push"]["paths"]
    assert "sol-lattice/galactus255-android-release-signing-2026-12-31/**" in triggers["push"]["paths"]
    assert ".github/workflows/build-android-apk.yml" in triggers["push"]["paths"]


def test_workflow_secret_handling():
    data, triggers, job = release_job()
    blob = yaml.safe_dump(job)
    for name in SECRET_NAMES:
        assert "secrets." + name in blob
    detect = [s for s in job["steps"] if s.get("name") == "Detect production signing secrets"][0]
    for name in SECRET_NAMES:
        expected = chr(36) + "{{ secrets." + name + " }}"
        assert detect["env"][name] == expected
    decode = [s for s in job["steps"] if s.get("name") == "Decode production keystore"][0]
    assert decode["if"] == "steps.signing.outputs.production == 'true'"
    assert "base64 --decode" in decode["run"]
    assert "RUNNER_TEMP" in yaml.safe_dump(job) or "runner.temp" in blob.lower() or "RUNNER_TEMP" in job_runs(job)
    ephemeral = [s for s in job["steps"] if s.get("name") == "Generate ephemeral CI-only keystore"][0]
    assert ephemeral["if"] == "steps.signing.outputs.production != 'true'"
    assert "keytool -genkeypair" in ephemeral["run"]
    assert "/tmp/" in ephemeral["run"] or "/tmp/" in blob
    workflow_text = read(WORKFLOW)
    for name in SECRET_NAMES:
        assert name in workflow_text
    assert "BEGIN " not in workflow_text
    assert "PRIVATE KEY" not in workflow_text


def test_workflow_assemble_verify_and_hashes():
    data, triggers, job = release_job()
    runs = job_runs(job)
    assert "assembleRelease" in runs
    assert "./gradlew assembleRelease" in runs
    assert "gradle assembleRelease" in runs
    assert "apksigner verify --verbose" in runs
    assert "app/build/outputs/apk/release/app-release.apk" in runs
    assert "sha256sum" in runs
    prod = [s for s in job["steps"] if s.get("name") == "Upload production release APK artifact"][0]
    assert prod["if"] == "steps.signing.outputs.production == 'true'"
    assert prod["with"]["name"] == "sol-lattice-ai-omega-prime-release-apk"
    ci = [s for s in job["steps"] if s.get("name") == "Upload CI-test release APK artifact"][0]
    assert ci["if"] == "steps.signing.outputs.production != 'true'"
    assert ci["with"]["name"] == "sol-lattice-ai-omega-prime-release-ci-test-apk"
    publish = [s for s in job["steps"] if s.get("name") == "Publish release APK to GitHub Release"][0]
    assert "android-release-latest" in publish["run"]
    assert "sol-lattice-ai-omega-prime-release.apk" in publish["run"]
    assert ".sha256" in publish["run"]
    assert "steps.signing.outputs.production == 'true'" in publish["if"]
    assert "refs/heads/main" in publish["if"]


def test_workflow_always_cleans_temp_keystore():
    data, triggers, job = release_job()
    cleanup = [s for s in job["steps"] if s.get("name") == "Remove temporary keystores"][0]
    assert cleanup["if"] == "always()"
    assert "shred" in cleanup["run"]
    assert "rm -f" in cleanup["run"]
    assert "keystore" in cleanup["run"]


def test_no_committed_keystore_files():
    tracked = git_ls_files()
    for path in tracked:
        lower = path.lower()
        assert not lower.endswith(".jks"), path
        assert not lower.endswith(".keystore"), path
        assert not lower.endswith(".jks.b64"), path
    for path in walk_files(REPO):
        lower = path.lower()
        if lower.endswith((".jks", ".keystore")):
            rel = os.path.relpath(path, REPO)
            assert rel not in tracked, rel


def test_generator_scripts_support_dry_run():
    sh = read(os.path.join(HERE, "generate_release_keystore.sh"))
    cmd = read(os.path.join(HERE, "generate_release_keystore.cmd"))
    assert "--dry-run" in sh
    assert "--dry-run" in cmd
    assert "keytool" in sh
    assert "keytool" in cmd
    assert "ANDROID_KEYSTORE_BASE64" in sh
    assert "ANDROID_KEYSTORE_PASSWORD" in sh
    assert "ANDROID_KEY_ALIAS" in sh
    assert "ANDROID_KEY_PASSWORD" in sh
    assert "ANDROID_KEYSTORE_BASE64" in cmd
    assert "base64" in sh
    proc = subprocess.run(
        ["bash", os.path.join(HERE, "generate_release_keystore.sh"), "--dry-run"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert "Dry run only" in proc.stdout
    assert "ANDROID_KEYSTORE_BASE64" in proc.stdout
    assert CREDIT in proc.stdout


def test_readme_setup_and_credit():
    text = read(os.path.join(HERE, "README.md"))
    assert CREDIT in text
    for name in SECRET_NAMES:
        assert name in text
    assert "android-release-latest" in text
    assert "apksigner verify --verbose" in text
    assert "--dry-run" in text
    assert "GitHub Actions Secrets" in text or "repository secret" in text.lower() or "New repository secret" in text


def test_sha256sums_match_package_files():
    sums = os.path.join(HERE, "SHA256SUMS.txt")
    listed = {}
    for line in read(sums).splitlines():
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        listed[name.lstrip("*").strip()] = digest
    expected = []
    for path in walk_files(HERE):
        rel = "./" + os.path.relpath(path, HERE).replace(os.sep, "/")
        if os.path.basename(path) == "SHA256SUMS.txt":
            continue
        expected.append(rel)
        assert rel in listed, rel
        proc = subprocess.run(["sha256sum", path], check=True, capture_output=True, text=True)
        assert proc.stdout.split()[0] == listed[rel], rel
    assert set(listed) == set(expected)


def python_files():
    return [p for p in walk_files(HERE) if p.endswith(".py")]


def test_python_files_present():
    names = {os.path.basename(p) for p in python_files()}
    assert "test_android_release_signing.py" in names


@pytest.mark.parametrize("path", python_files())
def test_python_omega_clean(path):
    s = read(path)
    assert chr(35) not in s, path
    assert chr(36) not in s, path
    tree = ast.parse(s)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            assert ast.get_docstring(node, clean=False) is None, path
    for tok in tokenize.generate_tokens(io.StringIO(s).readline):
        assert tok.type != tokenize.COMMENT, (path, tok.start)


def test_no_forbidden_names_in_new_files():
    targets = walk_files(HERE) + [GRADLE, WORKFLOW]
    for p in targets:
        if p.endswith((".png",)):
            continue
        s = read(p).lower()
        for word in FORBIDDEN:
            assert word not in s, (p, word)
        assert not re.search(r"\bq" + "9\b", s), p
        assert "sol lattice " + "a" + "1 omega" not in s, p
