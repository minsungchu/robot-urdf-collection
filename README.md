# Robot URDF Collection

FANUC, YASKAWA, HD HYUNDAI ROBOTICS 의 6축 산업용 로봇 142종을 URDF(로봇의 관절과 모양을 적은 파일)로 모았습니다. 모델마다 폴더 하나이고, ROS 없이 바로 열립니다. 제조사와 관계없는 비공식 저장소입니다.

*142 six-axis industrial robots as plain URDF folders. No ROS or xacro needed. Unofficial, converted from public ROS packages.*

> 142종 모두 화면용 형상과 충돌 형상이 있습니다. 중력과 토크까지 계산할 수 있는 기종은 FANUC 71종입니다. [물리 시뮬레이션에 쓰기](docs/physics.md)를 보십시오.
>
> 상업적 사용과 재배포가 가능합니다. 조건은 [라이선스](#라이선스)를 보십시오.

| <img src="thumbnails/fanuc-m20id_25.png" width="120"> | <img src="thumbnails/fanuc-crx10ia_l.png" width="120"> | <img src="thumbnails/fanuc-r2000ic_210f.png" width="120"> | <img src="thumbnails/yaskawa-gp7.png" width="120"> | <img src="thumbnails/yaskawa-gp225.png" width="120"> | <img src="thumbnails/hyundai-hs220.png" width="120"> |
|:---:|:---:|:---:|:---:|:---:|:---:|
| M-20/25-18D | CRX-10iA/L | R-2000iC/210F | GP7 | GP225 | HS220 |

**[전체 기종 보기](MODELS.md)** (FANUC 91, YASKAWA 42, HYUNDAI 9)

## 빠른 시작

전체는 687MB 입니다. 필요한 모델만 받으십시오. 아래는 YASKAWA GP7(4.2MB)을 받는 예입니다.

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/minsungchu/robot-urdf-collection
cd robot-urdf-collection
git sparse-checkout set yaskawa/gp7
```

[uv](https://docs.astral.sh/uv/)를 설치한 뒤 아래 명령을 실행하면 로봇이 보이는 3D 창이 열립니다. 처음에는 패키지를 받느라 조금 걸립니다.

```bash
uv run --with yourdfpy --with pycollada --with 'pyglet<2' yourdfpy yaskawa/gp7/robot.urdf
```

끌면 회전하고, 휠로 확대하고, `q` 로 닫습니다. 끝에 `--animate` 를 붙이면 관절이 움직입니다.

다른 모델은 `git sparse-checkout add fanuc/m20id_25` 처럼 더합니다. 폴더 이름은 [MODELS.md](MODELS.md)에 있습니다.

### AI 에이전트에게 맡기기

`<기종>`만 바꿔서 붙여 넣으십시오.

```text
https://github.com/minsungchu/robot-urdf-collection 에서 <기종>의 URDF 를 이 프로젝트에 넣어 줘.
catalog.json 의 name 으로 모델을 찾고, 그 모델의 files 에 있는 파일만
https://raw.githubusercontent.com/minsungchu/robot-urdf-collection/main/<brand>/<id>/<path> 에서 받아 sha256 을 확인해.
받은 커밋 해시를 기록해 둬.
```

## 폴더 구성

```text
catalog.json            전체 목록 (프로그램에서 읽는 용도)
<브랜드>/<모델 ID>/
├── robot.urdf          메시 경로는 이 폴더 기준 상대 경로
├── robot.json          표시 이름, 툴 링크, 원본 출처
├── meshes/             화면용 메시 (.dae, .stl)
├── collision/          충돌용 메시 (.stl)
└── LICENSE             이 모델의 라이선스
```

`catalog.json` 의 `robots[]` 항목:

| 키 | 내용 |
|---|---|
| `brand`, `id`, `name` | 폴더 경로와 표시 이름 |
| `reach_m` | URDF 로 계산한 J1 축에서 손목 중심까지의 최대 수평 거리 [m] |
| `mass_kg` | 링크 질량의 합 [kg]. 원본에 없으면 `null` |
| `inertia` | `"source"`: 원본의 질량·무게중심·관성, `"incomplete"`: 원본이 무게중심을 비워 둠, `null`: 없음 |
| `joints_deg` | J1~J6 의 `[하한, 상한, 최고 속도]` [deg, deg, deg/s] |
| `license`, `source` | SPDX 라이선스 이름과 원본 저장소 |
| `track` | `robot.json` 에 주행축 설정이 있으면 `true` |
| `thumbnail` | 썸네일 경로(저장소 최상위 기준) |
| `files`, `size` | 파일별 경로·크기·SHA-256, 합계 크기 [byte] |

## 왜 만들었나

제조사는 URDF 를 xacro(ROS 도구로 펼쳐야 URDF 가 되는 형식)로 공개하고, 저장소마다 폴더 구조가 다릅니다. 여기서는 xacro 를 미리 펼치고 모델마다 폴더 하나로 맞췄습니다.

원본에서 바꾼 주요 내용입니다. 전체는 [`tools/build.py`](tools/build.py)에 있습니다.

- `transmission`, `gazebo`, `ros2_control` 태그와 부착용 `world`, `ee_link` 링크를 뺐습니다.
- 로봇 이름을 폴더 이름과 같게 했습니다. 원본과 다른 이름을 쓰는 모델은 `m10id_8l`, `m20id_12l`, `m20id_25`, `hs220` 입니다.
- 균형추처럼 6축 밖에서 따라 움직이는 관절을 고정했습니다: `gp225`, `m900ia260l`, `m900ib700`
- 화면이 깨지는 메시 7개를 고쳤습니다.
  - DAE 에 섞인 조명 제거: `crx10ia_lp/j1.dae`, `m20_35_18d/j2.dae`
  - STL 의 빈 법선 채우기: `m10ia/link_4.stl`, `gp110` 과 `mh110` 의 `link_1.stl`, `link_3.stl`
- `gp35l` 의 충돌 메시도 원본이 파일 이름을 다르게 적어 실제 파일로 연결했습니다.
- `es165`, `es200_120` 은 원본이 없는 메시 파일을 가리켜, 같은 폴더의 해당 축 메시로 연결했습니다.
- `hs220` 의 J3 최고 속도를 제조사 매뉴얼 값인 110°/s 로 바꿨습니다(원본은 115°/s).

7축, 양팔, 5축 로봇과 포지셔너는 넣지 않았습니다.

## 쓰기 전에

- 관절 한계와 속도는 원본 URDF 의 값이며 실제 장비의 옵션에 따라 다를 수 있습니다. **실제 장비의 안전 판단에 쓰지 마십시오.**
- 제품에 넣을 때는 `main` 대신 커밋 해시로 고정해 받으십시오.
- Robot Simulator(이 형식을 읽는 3사 로봇 컨트롤러 시뮬레이터)에서 쓰는 법, 주행축과 펄스 설정은 [docs/robot-simulator.md](docs/robot-simulator.md)에 있습니다.

## 다시 만들기

원본 커밋은 `tools/build.py` 에 고정되어 있습니다. 이 명령은 모델 폴더와 `catalog.json`, `MODELS.md` 를 지우고 다시 만듭니다. 저장소에 반영할 변경은 `tools/build.py` 에 하십시오.

```bash
uv run --with xacrodoc python tools/build.py <원본을 받아 둘 폴더>
```

썸네일은 `three`, `urdf-loader`, `@playwright/test` 가 설치된 폴더를 주고 만듭니다. 열리지 않는 모델이 있으면 실패합니다.

```bash
node tools/thumbnails.mjs <그 폴더>
```

## 라이선스

모델마다 원본의 라이선스를 따릅니다. `robot.json` 과 썸네일도 그 모델의 라이선스를 따릅니다. 정확한 조건은 각 모델 폴더의 `LICENSE` 에 있습니다.

| 대상 | 라이선스 | 원본 |
|---|---|---|
| FANUC 71종 | Apache-2.0 | [FANUC-CORPORATION/fanuc_description](https://github.com/FANUC-CORPORATION/fanuc_description) |
| FANUC 20종 | BSD-3-Clause | [ros-industrial/fanuc](https://github.com/ros-industrial/fanuc) |
| YASKAWA 39종 | BSD-3-Clause | [Yaskawa-Global/motoman_ros2_support_packages](https://github.com/Yaskawa-Global/motoman_ros2_support_packages) |
| YASKAWA 3종 (`es165`, `es200_120`, `mh12`) | Apache-2.0 | 위와 같음 |
| HYUNDAI 9종 | BSD-3-Clause | [hyundai-robotics/hdr_description](https://github.com/hyundai-robotics/hdr_description) |
| 도구, `catalog.json`, 문서 | Apache-2.0 | 이 저장소 |

두 라이선스 모두 상업적 사용, 수정, 재배포를 허용합니다. 대신 다음을 지켜야 합니다.

- **모델 파일을 배포할 때:** 모델 폴더의 `LICENSE` 를 함께 둡니다. 과제 제출이나 공개 저장소도 마찬가지입니다.
- **프로그램에 넣어 배포할 때:** 쓴 모델의 `LICENSE` 내용을 제품 문서나 오픈소스 고지에 넣습니다.
- **Apache-2.0 모델을 고쳐 배포할 때:** 고친 파일에 그 사실을 적습니다.
- **이름과 상표:** BSD-3-Clause 는 저작권자의 이름을 허락 없이 홍보에 쓰는 것을 금지하고, Apache-2.0 은 상표 사용권을 주지 않습니다. 제조사 이름과 제품명은 각 회사의 상표입니다.

**YASKAWA 모델의 고지.** 원본 저장소에는 LICENSE 파일과 저작권 문구가 없고, 패키지마다 `package.xml` 에 라이선스 이름만 있습니다. 모델 폴더 `LICENSE` 의 저작권 줄과 전문은 그 선언과 저작자 목록을 바탕으로 이 저장소가 채운 것입니다. 판매하는 제품에 넣기 전에는 Yaskawa 에 확인하십시오.

전문: [Apache-2.0](LICENSE), [BSD-3-Clause](LICENSE-BSD-3-Clause)
