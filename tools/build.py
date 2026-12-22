"""제조사가 공개한 xacro 를 정적 URDF + 메시로 바꿔 fanuc/ yaskawa/ hyundai/ 를 다시 만든다.

    uv run --with xacrodoc python tools/build.py <원본을 받아 둘 폴더>

원본은 아래 SOURCES 의 커밋으로 고정한다. 6축 직렬 로봇만 넣는다(7축·양팔·5축·포지셔너는 뺀다).
바꾸는 것: xacro 전개, 메시 경로를 상대 경로로, 균형추 같은 곁가지 관절은 고정, 메시에 섞인 조명 제거와
빈 법선 채우기, 아래 표의 값.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import shutil
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from xacrodoc import XacroDoc, packages

ROOT = Path(__file__).resolve().parent.parent
SOURCES = {
    "fanuc_description": ("https://github.com/FANUC-CORPORATION/fanuc_description", "fb40c9803a826ba68c7c8e28ba904a25efa7fcd2", "Apache-2.0"),
    "ros_fanuc": ("https://github.com/ros-industrial/fanuc", "d8f42bd73584b255df87098395512538882caea1", "BSD-3-Clause"),
    "yaskawa_official": ("https://github.com/Yaskawa-Global/motoman_ros2_support_packages", "a77f186048bd3c35fc3bb5142f9d9270dbebe69f", "BSD-3-Clause"),
    "hdr_description": ("https://github.com/hyundai-robotics/hdr_description", "8512ee3a110e9e75967d3e1fda8477d0ba6fcd05", "BSD-3-Clause"),
}
# 시뮬레이터가 이미 쓰는 모델 ID. 저장된 프로필이 이 이름을 가리키므로 유지한다
IDS = {"m10_8_20d": "m10id_8l", "m20_12_23d": "m20id_12l", "m20_25_18d": "m20id_25", "hdr220_26": "hs220"}
NAMES = {"hs220": "HS220", "motomini": "MotoMINI",
         "crx10ia": "CRX-10iA", "crx10ia_l": "CRX-10iA/L", "crx20ia_l": "CRX-20iA/L", "crx30ia": "CRX-30iA", "crx5ia": "CRX-5iA",
         "lrmate200i": "LR Mate 200i", "lrmate200ib": "LR Mate 200iB", "lrmate200ib3l": "LR Mate 200iB/3L",
         "es165": "ES165RD II", "es200_120": "ES200RD II-120", "gp165r_equipped": "GP165R (스폿 용접 하네스)"}
# 공식 fanuc_description 에 같은 기종이 있는 ros-industrial 모델은 공식 것을 쓴다
SAME = {"crx10ial", "m20ib25", "lrmate200id", "lrmate200id4s", "lrmate200id7l", "lrmate200id7lc", "m710ic45m", "m710ic50",
        "r1000ia80f", "r2000ic125l", "r2000ic165f", "r2000ic210f", "r2000ic210l", "r2000ic270f"}
# 주행축(부가축). 제조사 URDF 에는 주행레일이 없어 시뮬레이터의 track 설정으로 넣는다. 범위 [mm], 속도 [m/s]
TRACKS = {"m20id_25": {"min": -2500, "max": 2500, "speed": 1.0, "jog_speed": 0.2, "dir": "+X"},
          "hs220": {"max": 3700, "speed": 1.0, "jog_speed": 0.2}}
EXTRA = {"gp12": {"pulse_per_deg": [1413.533, 2377.997, 1945.597, 1415.33, 1384.462, 645.728]}}
# HS220 매뉴얼의 V축 최고 속도 110°/s (원본은 같은 표의 다른 기종 값 115°/s)
VELOCITY = {("hs220", "j3"): "1.920"}


def run(*cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()


def fetch(src: Path):
    for name, (url, commit, _) in SOURCES.items():
        d = src / name
        if not d.is_dir():
            run("git", "init", "-q", str(d))
            run("git", "-C", str(d), "fetch", "-q", "--depth", "1", url, commit)
            run("git", "-C", str(d), "checkout", "-q", "FETCH_HEAD")
        head = run("git", "-C", str(d), "rev-parse", "HEAD")
        assert head == commit, f"{name}: {head} != {commit}"


def nums(el, key="xyz"):
    return [float(v) for v in el.get(key, "0 0 0").split()] if el is not None else [0.0] * 3


def chain(robot):
    """(베이스 링크, 툴 링크, 베이스 쪽부터의 관절). 이름은 시뮬레이터(crates/urdf)가 찾는 것과 같다"""
    links = [l.get("name") for l in robot.findall("link")]
    by = {j.find("child").get("link"): j for j in robot.findall("joint")}
    base = next((n for n in ("wbase", "base") if n in links), None)
    tip = next((n for n in ("fanuc_flange", "tool0") if n in links), None)
    path, at = [], tip
    while at in by:
        path.insert(0, by[at])
        at = by[at].find("parent").get("link")
    return base, tip, path


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def move(j, q):
    o = j.find("origin")
    (x, y, z), (r, p, w) = nums(o), nums(o, "rpy")
    cr, sr, cp, sp, cw, sw = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(w), math.sin(w)
    t = [[cw * cp, cw * sp * sr - sw * cr, cw * sp * cr + sw * sr, x], [sw * cp, sw * sp * sr + cw * cr, sw * sp * cr - cw * sr, y],
         [-sp, cp * sr, cp * cr, z], [0, 0, 0, 1]]
    if j.get("type") == "fixed":
        return t
    a = nums(j.find("axis"))
    n = math.hypot(*a)
    (x, y, z), c, s = [v / n for v in a], math.cos(q), math.sin(q)
    d = 1 - c
    return mul(t, [[d * x * x + c, d * x * y - s * z, d * x * z + s * y, 0], [d * x * y + s * z, d * y * y + c, d * y * z - s * x, 0],
                   [d * x * z - s * y, d * y * z + s * x, d * z * z + c, 0], [0, 0, 0, 1]])


def reach(path):
    """J1 축에서 손목 중심(J5)까지의 최대 수평 거리 [m]. 제조사가 적는 도달 거리와 같은 뜻"""
    rev = [j for j in path if j.get("type") != "fixed"]
    span = [[float(rev[i].find("limit").get(k)) for k in ("lower", "upper")] for i in (1, 2)]
    grid = [[a + (b - a) * i / 60 for i in range(61)] for a, b in span]
    best = 0.0
    for q2 in grid[0]:
        for q3 in grid[1]:
            q, t = iter([0.0, q2, q3, 0.0, 0.0, 0.0]), [[float(i == j) for j in range(4)] for i in range(4)]
            for j in path:
                if j is rev[0]:
                    origin = mul(t, move(j, 0))
                t = mul(t, move(j, next(q) if j.get("type") != "fixed" else 0))
                if j is rev[4]:
                    break
            best = max(best, math.hypot(t[0][3] - origin[0][3], t[1][3] - origin[1][3]))
    return round(best, 3)


def spdx(repo: str, pkg: Path) -> str:
    lic = SOURCES[repo][2]
    if repo == "yaskawa_official":
        lic = ET.parse(pkg / "package.xml").getroot().findtext("license").strip()
        assert lic in ("BSD-3-Clause", "Apache-2.0"), f"{pkg.name}: {lic}"
    return lic


def licence(src: Path, repo: str, pkg: Path) -> str:
    """모델 폴더에 넣는 라이선스 전문. 모델 하나만 내려받아도 조건이 지켜지게 폴더마다 둔다"""
    url, commit, _ = SOURCES[repo]
    head = f"Source: {url} (commit {commit})\n\n"
    if repo == "fanuc_description":
        return ("Copyright (c) 2025-2026 FANUC America Corporation\nCopyright (c) 2025-2026 FANUC CORPORATION\n" + head
                + (src / repo / "LICENSES/Apache-2.0.txt").read_text())
    if repo == "ros_fanuc":              # 저장소의 LICENSE 에는 TU Delft 만 있다. 패키지의 저작자도 남긴다
        who = ", ".join(" ".join(e.text.split()) for e in ET.parse(pkg / "package.xml").getroot().findall("author"))
        return f"{head}Authors of {pkg.name} (package.xml): {who}\n\n" + (src / repo / "LICENSE").read_text()
    if repo == "hdr_description":
        return head + (src / repo / "LICENSE").read_text()
    # Yaskawa 저장소에는 LICENSE 파일이 없고 package.xml 이 패키지마다 따로 밝힌다. 저작자도 거기서 옮긴다
    x, lic = ET.parse(pkg / "package.xml").getroot(), spdx(repo, pkg)
    who = ", ".join(dict.fromkeys(" ".join(e.text.split()) for t in ("author", "maintainer") for e in x.findall(t)))
    head = f"Copyright (c) Yaskawa and the authors of {pkg.name}: {who}\n{head}" \
           f"The upstream repository has no LICENSE file; {pkg.name}/package.xml declares {lic}.\n" \
           "The copyright line above and the license text below were added by robot-urdf-collection; they are not a notice issued by Yaskawa.\n\n"
    if lic == "Apache-2.0":
        return head + (src / "fanuc_description/LICENSES/Apache-2.0.txt").read_text()
    return head + "BSD 3-Clause License\n\n" + (src / "hdr_description/LICENSE").read_text().split("\n\n", 2)[2]


def title(brand: str, mid: str, stem: str, macro: str, pkg: Path) -> str:
    if mid in NAMES:
        return NAMES[mid]
    if m := re.search(r"<!-- URDF for (.+?) -->", macro):
        return re.sub(r"\s*\(", " (", m[1])
    if brand == "fanuc":                # ros-industrial: package.xml 의 "M-10iA/7L - ..." 중 ID 와 글자가 같은 것
        flat = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
        for li in re.findall(r"<li>([^<]*)", (pkg / "package.xml").read_text()):
            if flat(li.split(" - ")[0]) == flat(stem):
                return li.split(" - ")[0].strip()
        raise ValueError(f"표시 이름을 모른다: {mid}")
    return mid.upper().replace("_", "-")


def mesh(file: Path) -> bytes:
    """메시는 그대로 옮긴다. 화면을 망치는 두 가지만 고친다"""
    b = file.read_bytes()
    if file.suffix == ".dae":            # Blender 가 함께 내보낸 조명(밝기 1000)이 장면 전체를 하얗게 만든다
        out, n = re.subn(rb"\s*<instance_light [^>]*/>|\s*<library_lights>.*?</library_lights>", b"", b, flags=re.S)
        # Apache-2.0 4(b): 고친 파일에는 고쳤다고 적는다
        return re.sub(rb"(<\?xml[^>]*\?>)", rb"\1\n<!-- Modified by robot-urdf-collection: stray Blender light removed -->", out, count=1) if n else b
    n = struct.unpack_from("<I", b, 80)[0]
    assert len(b) == 84 + 50 * n, file
    out = bytearray(b)
    for at in range(84, len(b), 50):     # 법선이 0 인 면은 새까맣게 보인다: 꼭짓점 순서로 구한다
        f = struct.unpack_from("<12f", b, at)
        if not any(f[:3]):
            u, v = [f[6 + i] - f[3 + i] for i in range(3)], [f[9 + i] - f[3 + i] for i in range(3)]
            c = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
            if (k := math.hypot(*c)) > 0:
                struct.pack_into("<3f", out, at, *(x / k for x in c))
    return bytes(out)


def convert(src: Path, repo: str, brand: str, f: Path):
    stem = f.name.split(".")[0]
    pkg = f.parents[1] if repo != "hdr_description" else src / repo
    args = {"joint_velocities_file": str(pkg / "config/joint_velocities_dx200.yaml")} if "motoman_es_" in str(f) else {}
    robot = ET.fromstring(XacroDoc.from_file(str(f), subargs=args, resolve_packages=False).to_urdf_string())
    # FANUC 공식 예제 xacro 가 앞뒤에 붙이는 부착용 링크
    for j in robot.findall("joint"):
        if j.find("parent").get("link") == "world" or j.find("child").get("link") == "ee_link":
            robot.remove(j)
    for l in robot.findall("link"):
        if l.get("name") in ("world", "ee_link"):
            robot.remove(l)
    base, tip, path = chain(robot)
    axes = [j for j in path if j.get("type") in ("revolute", "continuous")]
    if len(axes) != 6:
        return stem, f"{len(axes)}축" if tip else "6축 직렬 아님"
    mid = IDS.get(stem, stem)
    out = ROOT / brand / mid
    (out / "meshes").mkdir(parents=True)
    taken: dict[str, Path] = {}
    froze = []
    for el in list(robot):
        if el.tag in ("transmission", "gazebo", "ros2_control"):
            robot.remove(el)
        if el.tag == "joint" and el.get("type") != "fixed" and el not in axes:   # 균형추·피스톤: 시뮬레이터는 6축만 움직인다
            el.set("type", "fixed")
            froze.append(el.get("name"))
            for drop in [e for t in ("mimic", "limit", "axis", "dynamics") for e in el.findall(t)]:
                el.remove(drop)
        if (mid, el.get("name")) in VELOCITY:
            el.find("limit").set("velocity", VELOCITY[mid, el.get("name")])
        for sub in el.iter():                        # 앞 공백을 NaN 으로 읽는 로더가 있다
            for a, v in sub.attrib.items():
                sub.set(a, " ".join(v.split()))
        solid = {m for c in el.findall("collision") for m in c.iter("mesh")}
        for m in el.iter("mesh"):
            name = re.sub(r"^(package|file)://", "", m.get("filename"))
            file = Path(name) if name.startswith("/") else Path(packages.get_path(name.split("/")[0])) / name.split("/", 1)[1]
            if "motoman_es_support" in str(file) and not file.exists():   # 원본이 메시 이름만 덜 바꿨다: 1 2 3 5 6 = S L U B T
                file = file.with_name({"1": "link_s", "2": "link_l", "3": "link_u", "5": "link_b", "6": "link_t"}[file.stem[-1]] + ".stl")
            if not file.exists() and m in solid:     # GP35L: 원본 URDF 는 link_1.stl, 파일은 link_1_s.stl
                file, = file.parent.glob(f"{file.stem}_*.stl")
            to = file.name
            if m in solid:                           # 충돌 메시는 원본 그대로
                (out / "collision").mkdir(exist_ok=True)
                assert taken.setdefault(f"collision/{to}", file) == file, to
                shutil.copyfile(file, out / "collision" / to)
                m.set("filename", f"collision/{to}")
                continue
            if taken.get(to, file) != file:          # 다른 폴더의 같은 이름
                to = f"{file.parents[1].name}_{to}"
            assert taken.setdefault(to, file) == file, to
            data = mesh(file)
            (out / "meshes" / to).write_bytes(data)
            if data != file.read_bytes():
                print(f"메시 고침 {brand}/{mid}: {to}")
            m.set("filename", f"meshes/{to}")
    if froze:
        print(f"관절 고정 {brand}/{mid}: {' '.join(froze)}")
    robot.set("name", mid)
    mass = [float(m.get("value")) for m in robot.findall("link/inertial/mass")]
    # HYUNDAI 원본은 질량만 적고 무게중심을 거의 다 0 0 0 으로 비워 두었다
    blank = [not any(nums(i.find("origin"))) for i in robot.findall("link/inertial")]
    inertia = None if not mass else "incomplete" if sum(blank) * 2 > len(blank) else "source"
    (url, commit, _), lic = SOURCES[repo], spdx(repo, pkg)
    macro = "".join(p.read_text() for p in (pkg / "urdf").glob(f"{stem}_*macro.xacro")) if repo != "hdr_description" else ""
    name = title(brand, mid, stem, macro, pkg)
    rel = f.relative_to(src / repo)
    ET.indent(robot)
    (out / "robot.urdf").write_text(
        f'<?xml version="1.0"?>\n<!-- SPDX-License-Identifier: {lic} (see LICENSE)\n     {name}: modified from {url} @ {commit[:12]}, {rel}\n'
        "     xacro expanded; mesh paths made relative; joints outside the 6-axis chain fixed;\n     where present, stray lights removed from DAE and missing normals filled in STL"
        f'{"; j3 velocity set to 1.920 rad/s" if mid == "hs220" else ""}'
        f'{"""\n     WARNING: upstream leaves most centers of mass at 0 0 0; do not trust gravity or torque results""" if inertia == "incomplete" else ""} -->\n' + ET.tostring(robot, encoding="unicode") + "\n")
    r = reach(path)
    # 시뮬레이터마다 읽는 키: FANUC name·world_link·tool_link·j23_factor / YASKAWA·HYUNDAI model·urdf
    cfg = {"name": name, "world_link": base, "tool_link": tip, "j23_factor": 1.0} if brand == "fanuc" else {"model": name, "urdf": "robot.urdf"}
    if brand == "yaskawa":
        codes = {c.strip() for n, c in re.findall(r"<li>(\S+)[^<]*? - (YR-[^\s<(]+)", (pkg / "package.xml").read_text()) if n == name}
        if len(codes) == 1 and "*" not in (code := codes.pop()):
            cfg["type"] = code
    if brand == "hyundai":
        cfg |= {"controller": "hi5" if mid == "hs220" else "hi6", "reach": r, "home": [0, 90, 0, 0, -90, 0]}
    cfg |= EXTRA.get(mid, {}) | ({"track": TRACKS[mid]} if mid in TRACKS else {})
    cfg |= {"source": f"{url}@{commit}", "source_file": str(rel), "license": lic}
    (out / "robot.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n")
    (out / "LICENSE").write_text(licence(src, repo, pkg))
    limits = [[round(math.degrees(float(j.find("limit").get(k))), 1) for k in ("lower", "upper", "velocity")] for j in axes]
    return {"brand": brand, "id": mid, "name": name, "reach_m": r, "mass_kg": round(sum(mass), 1) if mass else None, "inertia": inertia, "track": mid in TRACKS, "license": lic, "source": url,
            "joints_deg": limits}, None


def models(robots):
    """기종 표 MODELS.md"""
    rows = [f"# 전체 기종 ({len(robots)}종)", "", "[README](README.md)로 돌아가기. 도달 거리는 J1 축에서 손목 중심까지의 최대 수평 거리입니다. 질량은 URDF 링크 질량의 합이며, \"없음\"은 원본에 질량과 관성이 없는 기종입니다. ※ 는 원본이 무게중심을 비워 둔 기종이라 중력·토크 계산에 쓸 수 없습니다."]
    for brand, head in (("fanuc", "FANUC"), ("yaskawa", "YASKAWA"), ("hyundai", "HD HYUNDAI ROBOTICS")):
        mine = [r for r in robots if r["brand"] == brand]
        rows += [f"\n## {head} ({len(mine)}종)\n", "| | 기종 | 폴더 | 도달 거리 | 질량 | 크기 | 라이선스 |", "|---|---|---|---|---|---|---|"]
        rows += [f'| <img src="{r["thumbnail"]}" width="90"> | {r["name"]}{"<br>주행축 포함" if r["track"] else ""} | [`{brand}/{r["id"]}`]({brand}/{r["id"]}) '
                 f'| {r["reach_m"]:.2f} m | {f"""{r["mass_kg"]:g} kg{" ※" if r["inertia"] == "incomplete" else ""}""" if r["mass_kg"] else "없음"} | {r["size"] / 2**20:.1f} MB | {r["license"]} |' for r in mine]
    (ROOT / "MODELS.md").write_text("\n".join(rows) + "\n")


def main(src: Path):
    src = src.resolve()
    src.mkdir(parents=True, exist_ok=True)
    fetch(src)
    pk = {p.parent.name: str(p.parent) for r in SOURCES for p in (src / r).glob("*/package.xml")}
    packages.update_package_cache(pk | {"hdr_description": str(src / "hdr_description")})
    jobs = [("fanuc_description", "fanuc", f) for f in sorted((src / "fanuc_description").glob("*/robot/*.xacro"))]
    for repo, brand in (("ros_fanuc", "fanuc"), ("yaskawa_official", "yaskawa")):
        jobs += [(repo, brand, f) for f in sorted((src / repo).glob("*/urdf/*.xacro"))
                 if "macro" not in f.name and "_resources" not in str(f) and f.stem not in (SAME if brand == "fanuc" else ())]
    jobs += [("hdr_description", "hyundai", f) for f in sorted((src / "hdr_description/urdf/robots").glob("*/*.xacro"))]
    for brand in ("fanuc", "yaskawa", "hyundai"):
        shutil.rmtree(ROOT / brand, ignore_errors=True)
    robots = []
    for repo, brand, f in jobs:
        item, why = convert(src, repo, brand, f)
        if why:
            print(f"제외 {brand}/{item}: {why}")
            continue
        robots.append(item)
    for r in robots:
        d = ROOT / r["brand"] / r["id"]
        r["files"] = [{"path": str(p.relative_to(d)), "size": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                      for p in sorted(d.rglob("*")) if p.is_file()]
        r["thumbnail"] = f"thumbnails/{r['brand']}-{r['id']}.png"
        r["size"] = sum(f["size"] for f in r["files"])
    robots.sort(key=lambda r: (r["brand"], r["id"]))
    (ROOT / "catalog.json").write_text(json.dumps({"version": 1, "robots": robots}, ensure_ascii=False, indent=1) + "\n")
    models(robots)
    print(len(robots), "종", sum(r["size"] for r in robots) // 2**20, "MB")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
