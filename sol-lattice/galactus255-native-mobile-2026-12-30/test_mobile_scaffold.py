import ast
import hashlib
import json
import os
import plistlib
import re
import struct
import xml.etree.ElementTree as ET

import pytest
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ANDROID = os.path.join(HERE, "android")
IOS = os.path.join(HERE, "ios")
WORKFLOW = os.path.join(HERE, "workflow", "build-android-apk.yml")
IOS_WORKFLOW = os.path.join(HERE, "workflow", "build-ios.yml")
ACTIVE_IOS_WORKFLOW = os.path.join(REPO_ROOT, ".github", "workflows", "build-ios.yml")
APP = os.path.join(ANDROID, "app")
MAIN = os.path.join(APP, "src", "main")
IOSAPP = os.path.join(IOS, "SolLatticeOmegaPrime")
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
PWA_SOURCE = os.path.join(
    REPO_ROOT, "sol-lattice", "sol-lattice-phone-simulator-pwa-2026-12-30"
)
FORBIDDEN = ["mora" + "dib", "quantum" + " 9", "quantum" + "-9", "quantum" + "_9", "six" + "-ring", "six" + " ring"]


def read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", path
    assert head[12:16] == b"IHDR", path
    w, h = struct.unpack(">II", head[16:24])
    return w, h


def walk_files(root):
    out = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in (".gradle", "build", "__pycache__", ".pytest_cache")]
        for name in files:
            out.append(os.path.join(base, name))
    return out


@pytest.mark.parametrize("rel", [
    "settings.gradle",
    "build.gradle",
    "gradle.properties",
    "app/build.gradle",
    "app/src/main/AndroidManifest.xml",
    "app/src/main/java/com/sollattice/omegaprime/MainActivity.java",
    "app/src/main/res/values/strings.xml",
    "app/src/main/res/values/styles.xml",
    "app/src/main/res/values/colors.xml",
])
def test_android_required_files_exist(rel):
    p = os.path.join(ANDROID, rel)
    assert os.path.isfile(p), p
    assert os.path.getsize(p) > 0, p


def test_settings_gradle():
    s = read(os.path.join(ANDROID, "settings.gradle"))
    assert 'include ":app"' in s
    assert "google()" in s
    assert "mavenCentral()" in s
    assert "SolLatticeOmegaPrime" in s


def test_root_build_gradle_pins_agp():
    s = read(os.path.join(ANDROID, "build.gradle"))
    assert re.search(r'id "com\.android\.application" version "\d+\.\d+\.\d+" apply false', s)


def test_app_build_gradle():
    s = read(os.path.join(APP, "build.gradle"))
    assert 'id "com.android.application"' in s
    assert 'namespace "com.sollattice.omegaprime"' in s
    assert 'applicationId "com.sollattice.omegaprime"' in s
    assert re.search(r"compileSdk \d+", s)
    assert re.search(r"minSdk (2[4-9]|[3-9]\d)", s)
    assert "JavaVersion.VERSION_17" in s


def test_gradle_properties():
    s = read(os.path.join(ANDROID, "gradle.properties"))
    assert "org.gradle.jvmargs" in s


def balanced(text, open_ch, close_ch):
    depth = 0
    for ch in text:
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


@pytest.mark.parametrize("rel", ["settings.gradle", "build.gradle", "app/build.gradle"])
def test_gradle_braces_balanced(rel):
    s = read(os.path.join(ANDROID, rel))
    assert balanced(s, "{", "}")
    assert balanced(s, "(", ")")


def test_android_manifest():
    root = ET.parse(os.path.join(MAIN, "AndroidManifest.xml")).getroot()
    assert root.tag == "manifest"
    assert root.find("uses-permission") is None
    app = root.find("application")
    assert app is not None
    assert app.get(ANDROID_NS + "icon") == "@mipmap/ic_launcher"
    assert app.get(ANDROID_NS + "label") == "@string/app_name"
    acts = app.findall("activity")
    assert len(acts) == 1
    act = acts[0]
    assert act.get(ANDROID_NS + "name") == ".MainActivity"
    assert act.get(ANDROID_NS + "exported") == "true"
    actions = [a.get(ANDROID_NS + "name") for a in act.findall("intent-filter/action")]
    cats = [c.get(ANDROID_NS + "name") for c in act.findall("intent-filter/category")]
    assert "android.intent.action.MAIN" in actions
    assert "android.intent.category.LAUNCHER" in cats


def test_android_resources_xml():
    strings = ET.parse(os.path.join(MAIN, "res", "values", "strings.xml")).getroot()
    names = {s.get("name"): s.text for s in strings.findall("string")}
    assert names["app_name"] == "Sol Lattice AI Omega Prime"
    styles = ET.parse(os.path.join(MAIN, "res", "values", "styles.xml")).getroot()
    style = styles.find("style")
    items = {i.get("name"): i.text for i in style.findall("item")}
    assert items["android:statusBarColor"] == "@color/lattice_background"
    colors = ET.parse(os.path.join(MAIN, "res", "values", "colors.xml")).getroot()
    assert {c.get("name"): c.text for c in colors.findall("color")}["lattice_background"] == "#071020"


def test_main_activity_webview_shell():
    s = read(os.path.join(MAIN, "java", "com", "sollattice", "omegaprime", "MainActivity.java"))
    assert s.startswith("package com.sollattice.omegaprime;")
    assert "extends Activity" in s
    assert "file:///android_asset/www/index.html" in s
    assert "setJavaScriptEnabled(true)" in s
    assert "setDomStorageEnabled(true)" in s
    assert "setStatusBarColor" in s
    assert "onBackPressed" in s
    assert "canGoBack()" in s
    assert "goBack()" in s
    assert "super.onBackPressed()" in s
    assert "http://" not in s
    assert "https://" not in s
    assert balanced(s, "{", "}")
    assert balanced(s, "(", ")")


@pytest.mark.parametrize("density,size", [("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)])
@pytest.mark.parametrize("name", ["ic_launcher.png", "ic_launcher_round.png"])
def test_android_icon_dimensions(density, size, name):
    p = os.path.join(MAIN, "res", "mipmap-" + density, name)
    assert os.path.isfile(p), p
    assert png_size(p) == (size, size)


@pytest.mark.parametrize("platform", ["android", "ios"])
def test_bundled_www_complete(platform):
    www = os.path.join(MAIN, "assets", "www") if platform == "android" else os.path.join(IOSAPP, "www")
    for rel in ["index.html", "phone_simulator_omega_prime.html", "manifest.webmanifest", "sw.js",
                "icons/icon-192.png", "icons/icon-512.png", "icons/apple-touch-icon.png"]:
        p = os.path.join(www, rel)
        assert os.path.isfile(p), p
        assert os.path.getsize(p) > 0, p
    assert sha256(os.path.join(www, "index.html")) == sha256(os.path.join(www, "phone_simulator_omega_prime.html"))


@pytest.mark.parametrize("platform", ["android", "ios"])
def test_bundled_index_is_omega_prime_simulator(platform):
    www = os.path.join(MAIN, "assets", "www") if platform == "android" else os.path.join(IOSAPP, "www")
    html = read(os.path.join(www, "index.html"))
    assert "<title>Sol Lattice AI Omega Prime Phone Simulator</title>" in html
    assert html.rstrip().endswith("</html>")
    assert html.lower().count("<script") == html.lower().count("</script>")
    for ref in re.findall(r'(?:src|href)="(\./[^"]+)"', html):
        assert os.path.isfile(os.path.join(www, ref[2:])), ref
    manifest = json.loads(read(os.path.join(www, "manifest.webmanifest")))
    assert manifest["name"] == "Sol Lattice AI Omega Prime"


def test_bundled_assets_match_phone_simulator_source():
    assert os.path.isdir(PWA_SOURCE), f"phone simulator source folder missing: {PWA_SOURCE}"
    pairs = [
        ("phone_simulator_omega_prime.html", "index.html"),
        ("manifest.webmanifest", "manifest.webmanifest"),
        ("sw.js", "sw.js"),
        ("icons/icon-192.png", "icons/icon-192.png"),
        ("icons/icon-512.png", "icons/icon-512.png"),
        ("icons/apple-touch-icon.png", "icons/apple-touch-icon.png"),
    ]
    for src_rel, dst_rel in pairs:
        src = os.path.join(PWA_SOURCE, src_rel)
        for www in (os.path.join(MAIN, "assets", "www"), os.path.join(IOSAPP, "www")):
            assert sha256(src) == sha256(os.path.join(www, dst_rel)), dst_rel


def test_android_and_ios_bundle_identical_web_app():
    a = os.path.join(MAIN, "assets", "www")
    i = os.path.join(IOSAPP, "www")
    fa = sorted(os.path.relpath(p, a) for p in walk_files(a))
    fi = sorted(os.path.relpath(p, i) for p in walk_files(i))
    assert fa == fi
    for rel in fa:
        assert sha256(os.path.join(a, rel)) == sha256(os.path.join(i, rel)), rel


@pytest.mark.parametrize("rel", [
    "SolLatticeOmegaPrime/Info.plist",
    "SolLatticeOmegaPrime/AppDelegate.swift",
    "SolLatticeOmegaPrime/ViewController.swift",
    "SolLatticeOmegaPrime.xcodeproj/project.pbxproj",
    "SolLatticeOmegaPrime/Assets.xcassets/AppIcon.appiconset/Contents.json",
])
def test_ios_required_files_exist(rel):
    p = os.path.join(IOS, rel)
    assert os.path.isfile(p), p
    assert os.path.getsize(p) > 0, p


def test_ios_info_plist():
    with open(os.path.join(IOSAPP, "Info.plist"), "rb") as f:
        info = plistlib.load(f)
    assert info["CFBundleDisplayName"] == "Sol Lattice"
    assert info["CFBundleName"] == "Sol Lattice AI Omega Prime"
    assert info["CFBundleIdentifier"] == chr(36) + "(PRODUCT_BUNDLE_IDENTIFIER)"
    assert info["LSRequiresIPhoneOS"] is True
    assert "UILaunchScreen" in info


def test_ios_app_delegate():
    s = read(os.path.join(IOSAPP, "AppDelegate.swift"))
    assert "@main" in s
    assert "UIApplicationDelegate" in s
    assert "ViewController()" in s
    assert "makeKeyAndVisible()" in s


def test_ios_view_controller_wkwebview():
    s = read(os.path.join(IOSAPP, "ViewController.swift"))
    assert "import WebKit" in s
    assert "WKWebView" in s
    assert 'forResource: "www"' in s
    assert 'appendingPathComponent("index.html")' in s
    assert "loadFileURL(index, allowingReadAccessTo: www)" in s
    assert "allowsContentJavaScript = true" in s
    assert "http://" not in s
    assert "https://" not in s
    assert balanced(s, "{", "}")


def pbx_ids(text):
    return set(re.findall(r"\b[0-9A-F]{24}\b", text))


def test_ios_pbxproj_structure():
    s = read(os.path.join(IOS, "SolLatticeOmegaPrime.xcodeproj", "project.pbxproj"))
    assert s.startswith("// !" + chr(36) + "*UTF8*" + chr(36) + "!")
    assert balanced(s, "{", "}")
    assert balanced(s, "(", ")")
    root = re.search(r"rootObject = ([0-9A-F]{24})", s)
    assert root
    defined = set(re.findall(r"^\t\t([0-9A-F]{24}) ", s, re.M))
    assert root.group(1) in defined
    referenced = pbx_ids(s)
    assert referenced <= defined, referenced - defined
    for needle in ["AppDelegate.swift in Sources", "ViewController.swift in Sources",
                   "Assets.xcassets in Resources", "www in Resources",
                   "lastKnownFileType = folder; path = www;",
                   "INFOPLIST_FILE = SolLatticeOmegaPrime/Info.plist;",
                   "PRODUCT_BUNDLE_IDENTIFIER = com.sollattice.omegaprime;",
                   "ASSETCATALOG_COMPILER_APPICON_NAME = AppIcon;"]:
        assert needle in s, needle
    assert s.count("isa = PBXNativeTarget;") == 1


def test_ios_appicon_contents():
    iconset = os.path.join(IOSAPP, "Assets.xcassets", "AppIcon.appiconset")
    data = json.loads(read(os.path.join(iconset, "Contents.json")))
    images = data["images"]
    assert len(images) >= 18
    listed = set()
    for img in images:
        listed.add(img["filename"])
        base = float(img["size"].split("x")[0])
        scale = int(img["scale"].rstrip("x"))
        px = int(round(base * scale))
        p = os.path.join(iconset, img["filename"])
        assert os.path.isfile(p), p
        assert png_size(p) == (px, px), (p, png_size(p), px)
    on_disk = {n for n in os.listdir(iconset) if n.endswith(".png")}
    assert on_disk == listed
    marketing = [i for i in images if i["idiom"] == "ios-marketing"]
    assert len(marketing) == 1
    assert png_size(os.path.join(iconset, marketing[0]["filename"])) == (1024, 1024)
    for idiom in ("iphone", "ipad"):
        assert any(i["idiom"] == idiom for i in images)


def load_workflow():
    data = yaml.safe_load(read(WORKFLOW))
    triggers = data.get("on", data.get(True))
    return data, triggers


def test_workflow_yaml_structure():
    data, triggers = load_workflow()
    assert "Sol Lattice AI Omega Prime" in data["name"]
    assert set(triggers) == {"push", "pull_request", "workflow_dispatch"}
    assert triggers["push"]["branches"] == ["main"]
    assert "sol-lattice/sol-lattice-mobile-app-2026-12-30/**" in triggers["push"]["paths"]
    job = data["jobs"]["build-android-apk"]
    assert job["runs-on"] == "ubuntu-latest"
    assert job["defaults"]["run"]["working-directory"] == "sol-lattice/sol-lattice-mobile-app-2026-12-30/android"
    uses = [s.get("uses", "") for s in job["steps"]]
    assert "actions/checkout@v4" in uses
    assert "actions/setup-java@v4" in uses
    assert "gradle/actions/setup-gradle@v4" in uses
    assert "actions/upload-artifact@v4" in uses
    java = [s for s in job["steps"] if s.get("uses") == "actions/setup-java@v4"][0]
    assert str(java["with"]["java-version"]) == "17"
    runs = "\n".join(s.get("run", "") for s in job["steps"])
    assert "gradle assembleDebug" in runs
    assert "app/build/outputs/apk/debug/app-debug.apk" in runs
    assert "-s" in runs
    up = [s for s in job["steps"] if s.get("uses") == "actions/upload-artifact@v4"][0]
    assert up["with"]["name"] == "sol-lattice-ai-omega-prime-debug-apk"
    assert up["with"]["path"] == "sol-lattice/sol-lattice-mobile-app-2026-12-30/android/app/build/outputs/apk/debug/app-debug.apk"
    assert up["with"]["if-no-files-found"] == "error"
    assert data["permissions"]["contents"] == "read"


def test_ios_build_workflow_is_active_and_unsigned():
    template = read(IOS_WORKFLOW)
    active = read(ACTIVE_IOS_WORKFLOW)
    assert active == template
    data = yaml.safe_load(active)
    triggers = data.get("on", data.get(True))
    assert set(triggers) == {"push", "pull_request", "workflow_dispatch"}
    assert triggers["push"]["branches"] == ["main"]
    assert "sol-lattice/sol-lattice-phone-simulator-pwa-2026-12-30/**" in triggers["push"]["paths"]
    job = data["jobs"]["build-ios"]
    assert job["runs-on"] == "macos-15"
    assert job["defaults"]["run"]["working-directory"] == "sol-lattice/galactus255-native-mobile-2026-12-30/ios"
    runs = "\n".join(step.get("run", "") for step in job["steps"])
    assert "xcodebuild build" in runs
    assert "-sdk iphonesimulator" in runs
    assert "CODE_SIGNING_ALLOWED=NO" in runs
    assert "SolLatticeOmegaPrime.app was not produced" in runs
    assert 'SYMROOT="' + chr(36) + 'RUNNER_TEMP/ios-build"' in runs
    assert "-derivedDataPath" not in runs
    upload = next(step for step in job["steps"] if step.get("uses") == "actions/upload-artifact@v4")
    assert upload["with"]["path"].endswith("/ios-build/Debug-iphonesimulator/SolLatticeOmegaPrime.app")
    assert upload["with"]["if-no-files-found"] == "error"


def python_files():
    return [p for p in walk_files(HERE) if p.endswith(".py")]


def test_python_files_present():
    names = {os.path.basename(p) for p in python_files()}
    assert "test_mobile_scaffold.py" in names


@pytest.mark.parametrize("path", python_files())
def test_python_omega_clean(path):
    s = read(path)
    assert chr(36) not in s, path
    tree = ast.parse(s)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            assert ast.get_docstring(node, clean=False) is None, path
    import io
    import tokenize
    for tok in tokenize.generate_tokens(io.StringIO(s).readline):
        assert tok.type != tokenize.COMMENT, (path, tok.start)


def test_no_forbidden_names_in_text_files():
    for p in walk_files(HERE):
        if p.endswith((".png", ".jar")):
            continue
        s = read(p).lower()
        for word in FORBIDDEN:
            assert word not in s, (p, word)
        assert not re.search(r"q" + "9", s), p
        assert "sol lattice " + "a" + "1 omega" not in s, p


def test_readme_credit_when_present():
    p = os.path.join(HERE, "README.md")
    if not os.path.isfile(p):
        pytest.skip("README not beside tests")
    assert CREDIT in read(p)
