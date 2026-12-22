# robot-urdf-collection

FANUC · YASKAWA · HD HYUNDAI ROBOTICS 의 **6축 산업용 로봇 142종**을 같은 형식의 정적 URDF 로 모은 저장소입니다.
제조사와 ROS-Industrial 이 공개한 xacro 를 변환했고, 모델마다 폴더 하나만 내려받으면 바로 쓸 수 있습니다.

*142 six-axis industrial robots converted from the vendors' public ROS packages into self-contained static URDF folders. Unofficial; not affiliated with or endorsed by the manufacturers.*

```text
<브랜드>/<모델 ID>/
├── robot.urdf     정적 URDF (메시는 상대 경로)
├── robot.json     시뮬레이터 설정(표시 이름, 툴 링크, 주행축 …)과 출처
├── meshes/        시각 메시 (.dae / .stl)
└── LICENSE        이 모델의 저작권 표시와 라이선스 전문
catalog.json       전체 목록: 이름, 도달 거리, 관절 한계[deg]·속도[deg/s], 파일별 크기와 SHA-256
```

## 쓰는 법

- **일반 URDF 도구**(three.js `urdf-loader` 등): 모델 폴더를 통째로 받아 `robot.urdf` 를 엽니다. `package://` 경로가 없어 ROS 가 필요 없습니다.
- **Robot Simulator**: 모델 폴더를 프로필 안 로봇의 `robots/` 에 넣고 다시 실행하면 기종 목록에 나옵니다.

  ```text
  ~/.robot-simulator/profiles/<프로필>/<로봇>/robots/<모델 ID>/
  ```
- 충돌 형상과 관성은 없습니다. 동역학 시뮬레이션에는 원본 저장소를 쓰십시오.

## 라이선스

이 저장소에는 **Apache-2.0 과 BSD-3-Clause 가 섞여 있습니다.** 모델마다 원본의 라이선스를 그대로 따르고, 정확한 조건은 **그 모델 폴더의 `LICENSE`** 에 있습니다.

| 대상 | 라이선스 | 원본의 저작권자 |
|---|---|---|
| FANUC 71종 — [FANUC-CORPORATION/fanuc_description](https://github.com/FANUC-CORPORATION/fanuc_description) | Apache-2.0 | FANUC America Corporation, FANUC CORPORATION |
| FANUC 20종(위 저장소에 없는 기종) — [ros-industrial/fanuc](https://github.com/ros-industrial/fanuc) | BSD-3-Clause | TU Delft Robotics Institute (CR-7iA · CR-7iA/L 은 Dave Niewinski, R-2000iB/210F 는 Ademola Oridate 작성) |
| YASKAWA 39종 — [Yaskawa-Global/motoman_ros2_support_packages](https://github.com/Yaskawa-Global/motoman_ros2_support_packages) | BSD-3-Clause | 원본에 저작권 문구 없음 ※ |
| YASKAWA 3종(ES165RD II, ES200RD II-120, MH12) — 같은 저장소 | Apache-2.0 | 원본에 저작권 문구 없음 ※ |
| HYUNDAI 9종 — [hyundai-robotics/hdr_description](https://github.com/hyundai-robotics/hdr_description) | BSD-3-Clause | HD HYUNDAI ROBOTICS |
| 이 저장소에서 만든 것: `tools/`, `robot.json`, `catalog.json`, 문서 | Apache-2.0 | 이 저장소의 저작자 |

※ Yaskawa 저장소에는 LICENSE 파일과 저작권 문구가 없습니다. 라이선스는 패키지마다 `package.xml` 에 적힌 것을, 저작자는 같은 파일의 author·maintainer 를 옮겼습니다.

라이선스 전문: [`LICENSE`](LICENSE)(Apache-2.0), [`LICENSE-BSD-3-Clause`](LICENSE-BSD-3-Clause). 썸네일은 해당 모델의 라이선스를 따릅니다.

**할 수 있는 것** — 두 라이선스 모두 상업적 사용, 수정, 재배포가 됩니다.

**지켜야 할 것**

- 다시 배포할 때(프로그램에 넣어 배포할 때도) 모델 폴더의 `LICENSE` 를 함께 둡니다.
- Apache-2.0 모델을 고쳐서 배포하면 고친 파일에 고쳤다고 적습니다.
- 저작권자의 이름을 보증이나 홍보에 쓰지 않습니다. 제조사 이름과 제품명은 각 회사의 상표이며 여기서는 기종을 가리키는 데만 씁니다.
- 보증은 없습니다. 이 저장소는 제조사와 관계가 없는 비공식 모음입니다.

*License: a mix of Apache-2.0 (74 models, tools and metadata) and BSD-3-Clause (68 models). The `LICENSE` file inside each model folder is authoritative; keep it with the model when you redistribute. Trademarks belong to their owners.*

## 원본에서 바꾼 것

- xacro 를 펼치고 `collision`·`inertial` 을 뺐습니다. 메시 경로는 상대 경로입니다.
- 균형추처럼 6축 사슬 밖에서 따라 움직이는 관절은 고정했습니다(GP225, M-900iA/260L, M-900iB/700).
- 메시는 아래 7개만 고쳤고 나머지는 원본과 같습니다.
  - DAE 에 섞여 있던 Blender 조명 제거: `crx10ia_lp/j1.dae`, `m20_35_18d/j2.dae`
  - STL 의 빈 법선 채우기: `m10ia/link_4.stl`, `gp110`·`mh110` 의 `link_1.stl` · `link_3.stl`
- ES165RD II · ES200RD II-120 은 원본 xacro 가 없는 메시 이름을 가리켜, 같은 폴더의 해당 축 메시로 이었습니다.
- HS220(= HDR220-26)의 J3 최고 속도를 제조사 매뉴얼의 110°/s 로 맞췄습니다(원본 115°/s).

## 주행축(주행레일)

제조사 URDF 에는 주행레일 모델이 없습니다. 대신 `robot.json` 의 `track` 으로 로봇 전체를 직선으로 움직이는 부가축을 줍니다.
`hyundai/hs220` 과 `fanuc/m20id_25` 에 예시 값이 들어 있고, FANUC 과 HYUNDAI 의 다른 기종에도 같은 항목을 더하면 됩니다. **YASKAWA 시뮬레이터는 주행축을 지원하지 않습니다.** 범위와 속도는 설비에 맞게 고치십시오.

```json
"track": { "min": -2500, "max": 2500, "speed": 1.0, "jog_speed": 0.2, "dir": "+X" }
```

`min`·`max` 는 mm, `speed`·`jog_speed` 는 m/s 입니다. `min` 과 `dir`(+X, -X, +Y, -Y)은 FANUC 에서만 쓰고, HYUNDAI 는 0 부터 `max` 까지 +X 로 움직입니다.

## 쓰기 전에 알아 둘 것

- **실제 장비의 안전 판단에 쓰지 마십시오.** 관절 한계와 속도는 원본 URDF 의 값이며 옵션·펌웨어에 따라 다를 수 있습니다.
- YASKAWA 의 펄스 환산값(`pulse_per_deg`)은 원본에 없습니다. `gp12` 에만 있고, 나머지는 실제 장비의 값을 넣어야 펄스가 맞습니다.
- FANUC 선반 설치형(R-2000iC/100P · 100PH · 165R · 210R · 270R)은 영점에서 상완이 수평이고, M-430iA/2P 는 J2·J3 의 관계가 다릅니다.
  이 6종은 자세 문자(UP/DOWN, FRONT/BACK)나 J3 표기가 실제 컨트롤러와 다를 수 있습니다.
- 7축(SIA), 양팔(SDA·CSDA), 5축(LR Mate 200iC/5F · 5H · 5HS, 200iD/4SH · 7H, M-430iA/2F), 포지셔너(MotoPos)는 넣지 않았습니다.

## 다시 만들기

원본 커밋은 `tools/build.py` 에 고정되어 있습니다.

```bash
uv run --with xacrodoc python tools/build.py <원본을 받아 둘 폴더>
```

썸네일은 `three`, `urdf-loader`, `@playwright/test` 가 설치된 폴더를 주고 `node tools/thumbnails.mjs <그 폴더>` 로 만듭니다.

## 기종

<!-- 기종 표 -->

### FANUC (91종)

| | 기종 | 폴더 | 도달 거리 | 크기 | 라이선스 |
|---|---|---|---|---|---|
| <img src="thumbnails/fanuc-cr35ia.png" width="90"> | CR-35iA | [`fanuc/cr35ia`](fanuc/cr35ia) | 1.81 m | 2.6 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-cr7ia.png" width="90"> | CR-7iA | [`fanuc/cr7ia`](fanuc/cr7ia) | 0.72 m | 0.1 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-cr7ial.png" width="90"> | CR-7iA/L | [`fanuc/cr7ial`](fanuc/cr7ial) | 0.91 m | 0.1 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-cr_50f_16b.png" width="90"> | CR/50F-16B (CR-35iB) | [`fanuc/cr_50f_16b`](fanuc/cr_50f_16b) | 1.83 m | 13.8 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-crx10ia.png" width="90"> | CRX-10iA | [`fanuc/crx10ia`](fanuc/crx10ia) | 1.08 m | 5.7 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-crx10ia_l.png" width="90"> | CRX-10iA/L | [`fanuc/crx10ia_l`](fanuc/crx10ia_l) | 1.25 m | 6.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-crx10ia_lp.png" width="90"> | CRX-10iA/L Paint | [`fanuc/crx10ia_lp`](fanuc/crx10ia_lp) | 1.25 m | 8.2 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-crx20ia_l.png" width="90"> | CRX-20iA/L | [`fanuc/crx20ia_l`](fanuc/crx20ia_l) | 1.25 m | 6.8 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-crx30ia.png" width="90"> | CRX-30iA | [`fanuc/crx30ia`](fanuc/crx30ia) | 1.70 m | 6.4 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-crx3ia.png" width="90"> | CRX-3iA | [`fanuc/crx3ia`](fanuc/crx3ia) | 0.56 m | 4.8 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-crx5ia.png" width="90"> | CRX-5iA | [`fanuc/crx5ia`](fanuc/crx5ia) | 0.84 m | 6.9 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-er4ia.png" width="90"> | LR Mate/4-6D Entry (ER-4iA) | [`fanuc/er4ia`](fanuc/er4ia) | 0.55 m | 7.2 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-lrmate10_11a.png" width="90"> | LR Mate/10-11A (LR-10iA/10) | [`fanuc/lrmate10_11a`](fanuc/lrmate10_11a) | 1.10 m | 5.1 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-lrmate10_11afc.png" width="90"> | LR Mate/10-11A Food/Clean | [`fanuc/lrmate10_11afc`](fanuc/lrmate10_11afc) | 1.10 m | 5.2 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-lrmate200i.png" width="90"> | LR Mate 200i | [`fanuc/lrmate200i`](fanuc/lrmate200i) | 0.70 m | 0.2 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-lrmate200ib.png" width="90"> | LR Mate 200iB | [`fanuc/lrmate200ib`](fanuc/lrmate200ib) | 0.70 m | 1.2 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-lrmate200ib3l.png" width="90"> | LR Mate 200iB/3L | [`fanuc/lrmate200ib3l`](fanuc/lrmate200ib3l) | 0.86 m | 1.2 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-lrmate200ic.png" width="90"> | LR Mate 200iC | [`fanuc/lrmate200ic`](fanuc/lrmate200ic) | 0.70 m | 1.0 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-lrmate200ic5l.png" width="90"> | LR Mate 200iC/5L | [`fanuc/lrmate200ic5l`](fanuc/lrmate200ic5l) | 0.89 m | 0.6 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-lrmate200id.png" width="90"> | LR Mate/7-7D (LR Mate 200iD) | [`fanuc/lrmate200id`](fanuc/lrmate200id) | 0.72 m | 6.7 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-lrmate200id4s.png" width="90"> | LR Mate/4-6D (LR Mate 200iD/4S) | [`fanuc/lrmate200id4s`](fanuc/lrmate200id4s) | 0.55 m | 7.2 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-lrmate200id4sc.png" width="90"> | LR Mate 200iD/4SC | [`fanuc/lrmate200id4sc`](fanuc/lrmate200id4sc) | 0.55 m | 0.7 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-lrmate200id7c.png" width="90"> | LR Mate/7-7D Food/Clean (LR Mate 200iD/7C) | [`fanuc/lrmate200id7c`](fanuc/lrmate200id7c) | 0.72 m | 6.7 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-lrmate200id7l.png" width="90"> | LR Mate/7-9D (LR Mate 200iD/7L) | [`fanuc/lrmate200id7l`](fanuc/lrmate200id7l) | 0.91 m | 6.5 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-lrmate200id7lc.png" width="90"> | LR Mate/7-9D Food/Clean (LR Mate 200iD/7LC) | [`fanuc/lrmate200id7lc`](fanuc/lrmate200id7lc) | 0.91 m | 6.5 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-lrmate200id7we.png" width="90"> | LR Mate/7-7D Wash (LR Mate 200iD/7WE) | [`fanuc/lrmate200id7we`](fanuc/lrmate200id7we) | 0.72 m | 6.8 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-lrmate25_19a.png" width="90"> | LR Mate/25-19A (M-20iB/25) | [`fanuc/lrmate25_19a`](fanuc/lrmate25_19a) | 1.85 m | 13.5 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-lrmate25_19afc.png" width="90"> | LR Mate/25-19A Food/Clean (M-20iB/25C) | [`fanuc/lrmate25_19afc`](fanuc/lrmate25_19afc) | 1.85 m | 13.6 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-lrmate35_14a.png" width="90"> | LR Mate/35-14A (M-20iB/35S) | [`fanuc/lrmate35_14a`](fanuc/lrmate35_14a) | 1.44 m | 11.9 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m10_10_16d.png" width="90"> | M-10/10-16D (M-10iD/10L) | [`fanuc/m10_10_16d`](fanuc/m10_10_16d) | 1.64 m | 5.8 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m10_12_14d.png" width="90"> | M-10/12-14D (M-10iD/12) | [`fanuc/m10_12_14d`](fanuc/m10_12_14d) | 1.44 m | 5.5 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m10_16_11d.png" width="90"> | M-10/16-11D (M-10iD/16S) | [`fanuc/m10_16_11d`](fanuc/m10_16_11d) | 1.10 m | 8.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m10ia.png" width="90"> | M-10iA | [`fanuc/m10ia`](fanuc/m10ia) | 1.42 m | 0.3 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-m10ia7l.png" width="90"> | M-10iA/7L | [`fanuc/m10ia7l`](fanuc/m10ia7l) | 1.63 m | 0.2 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-m10id_8l.png" width="90"> | M-10/8-20D (M-10iD/8L) | [`fanuc/m10id_8l`](fanuc/m10id_8l) | 2.03 m | 6.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m16ib20.png" width="90"> | M-16iB/20 | [`fanuc/m16ib20`](fanuc/m16ib20) | 1.67 m | 0.3 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-m20_35_18d.png" width="90"> | M-20/35-18D (M-20iD/35) | [`fanuc/m20_35_18d`](fanuc/m20_35_18d) | 1.83 m | 9.8 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m20ia.png" width="90"> | M-20iA | [`fanuc/m20ia`](fanuc/m20ia) | 1.81 m | 0.6 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-m20ia10l.png" width="90"> | M-20iA/10L | [`fanuc/m20ia10l`](fanuc/m20ia10l) | 2.01 m | 0.2 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-m20id_12l.png" width="90"> | M-20/12-23D (M-20iD/12L) | [`fanuc/m20id_12l`](fanuc/m20id_12l) | 2.27 m | 9.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m20id_25.png" width="90"> | M-20/25-18D (M-20iD/25) · 주행축 | [`fanuc/m20id_25`](fanuc/m20id_25) | 1.83 m | 9.7 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m430ia2p.png" width="90"> | M-430iA/2P | [`fanuc/m430ia2p`](fanuc/m430ia2p) | 0.70 m | 0.4 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-m6ib.png" width="90"> | M-6iB | [`fanuc/m6ib`](fanuc/m6ib) | 1.37 m | 0.1 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-m6ib6s.png" width="90"> | M-6iB/6S | [`fanuc/m6ib6s`](fanuc/m6ib6s) | 0.95 m | 0.1 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-m710ic_12l.png" width="90"> | M-710/12-31C (M-710iC/12L) | [`fanuc/m710ic_12l`](fanuc/m710ic_12l) | 3.12 m | 2.8 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m710ic_20l.png" width="90"> | M-710/20-31C (M-710iC/20L) | [`fanuc/m710ic_20l`](fanuc/m710ic_20l) | 3.11 m | 2.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m710ic_20m.png" width="90"> | M-710/20-26C (M-710iC/20M) | [`fanuc/m710ic_20m`](fanuc/m710ic_20m) | 2.58 m | 2.4 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m710ic_45m.png" width="90"> | M-710iC/45M | [`fanuc/m710ic_45m`](fanuc/m710ic_45m) | 2.61 m | 3.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m710ic_50.png" width="90"> | M-710iC/50 | [`fanuc/m710ic_50`](fanuc/m710ic_50) | 2.05 m | 3.0 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m710ic_50e.png" width="90"> | M-710iC/50E | [`fanuc/m710ic_50e`](fanuc/m710ic_50e) | 2.05 m | 4.4 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m710ic_50s.png" width="90"> | M-710iC/50S | [`fanuc/m710ic_50s`](fanuc/m710ic_50s) | 1.36 m | 2.5 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m710ic_70.png" width="90"> | M-710/70-21C (M-710iC/70) | [`fanuc/m710ic_70`](fanuc/m710ic_70) | 2.05 m | 3.0 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m710id_50m.png" width="90"> | M-710/50-26D (M-710iD/50M) | [`fanuc/m710id_50m`](fanuc/m710id_50m) | 2.61 m | 5.4 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m710id_70.png" width="90"> | M-710/70-21D (M-710iD/70) | [`fanuc/m710id_70`](fanuc/m710id_70) | 2.10 m | 7.4 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m800_60_20b.png" width="90"> | M800/60-20B (M-800iB/60) | [`fanuc/m800_60_20b`](fanuc/m800_60_20b) | 2.04 m | 5.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m810_190_20b.png" width="90"> | M-810/190-20B | [`fanuc/m810_190_20b`](fanuc/m810_190_20b) | 2.04 m | 9.4 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m810_270_27b.png" width="90"> | M-810/270-27B | [`fanuc/m810_270_27b`](fanuc/m810_270_27b) | 2.69 m | 9.6 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-m900ia260l.png" width="90"> | M-900iA/260L | [`fanuc/m900ia260l`](fanuc/m900ia260l) | 3.10 m | 0.2 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-m900ib700.png" width="90"> | M-900iB/700 | [`fanuc/m900ib700`](fanuc/m900ib700) | 2.62 m | 0.2 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-p350ia_45_lh.png" width="90"> | P-350iA/45 (Left Hand) | [`fanuc/p350ia_45_lh`](fanuc/p350ia_45_lh) | 2.61 m | 2.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-p350ia_45_rh.png" width="90"> | P-350iA/45 (Right Hand) | [`fanuc/p350ia_45_rh`](fanuc/p350ia_45_rh) | 2.61 m | 2.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r1000ia_100f.png" width="90"> | R-1000/100F-22A (R-1000iA/100F) | [`fanuc/r1000ia_100f`](fanuc/r1000ia_100f) | 2.23 m | 6.7 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r1000ia_130f.png" width="90"> | R-1000/130F-22A (R-1000iA/130F) | [`fanuc/r1000ia_130f`](fanuc/r1000ia_130f) | 2.23 m | 6.2 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r1000ia_80f.png" width="90"> | R-1000/80-22A (R-1000iA/80F) | [`fanuc/r1000ia_80f`](fanuc/r1000ia_80f) | 2.23 m | 6.7 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000_120r_39e.png" width="90"> | R-2000/120R-39E | [`fanuc/r2000_120r_39e`](fanuc/r2000_120r_39e) | 3.90 m | 13.7 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000_125f_31e.png" width="90"> | R-2000/125F-31E | [`fanuc/r2000_125f_31e`](fanuc/r2000_125f_31e) | 3.10 m | 4.4 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000_180f_27e.png" width="90"> | R-2000/180F-27E | [`fanuc/r2000_180f_27e`](fanuc/r2000_180f_27e) | 2.65 m | 4.4 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000_210f_31e.png" width="90"> | R-2000/210F-31E | [`fanuc/r2000_210f_31e`](fanuc/r2000_210f_31e) | 3.10 m | 10.4 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000_210r_31e.png" width="90"> | R-2000/210R-31E | [`fanuc/r2000_210r_31e`](fanuc/r2000_210r_31e) | 3.10 m | 13.9 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000_225f_27e.png" width="90"> | R-2000/225F-27E | [`fanuc/r2000_225f_27e`](fanuc/r2000_225f_27e) | 2.65 m | 4.4 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000_270r_31e.png" width="90"> | R-2000/270R-31E | [`fanuc/r2000_270r_31e`](fanuc/r2000_270r_31e) | 3.10 m | 17.5 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000_300f_27e.png" width="90"> | R-2000/300F-27E | [`fanuc/r2000_300f_27e`](fanuc/r2000_300f_27e) | 2.65 m | 13.9 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ib210f.png" width="90"> | R-2000iB/210F | [`fanuc/r2000ib210f`](fanuc/r2000ib210f) | 2.65 m | 0.1 MB | BSD-3-Clause |
| <img src="thumbnails/fanuc-r2000ic_100p.png" width="90"> | R-2000iC/100P | [`fanuc/r2000ic_100p`](fanuc/r2000ic_100p) | 3.54 m | 5.8 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_100ph.png" width="90"> | R-2000/100R-35C (R-2000iC/100PH) | [`fanuc/r2000ic_100ph`](fanuc/r2000ic_100ph) | 3.54 m | 5.8 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_125l.png" width="90"> | R-2000/125F-31C (R-2000iC/125L) | [`fanuc/r2000ic_125l`](fanuc/r2000ic_125l) | 3.10 m | 5.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_165f.png" width="90"> | R-2000/165F-27C (R-2000iC/165F) | [`fanuc/r2000ic_165f`](fanuc/r2000ic_165f) | 2.65 m | 5.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_165r.png" width="90"> | R-2000/165R-31C (R-2000iC/165R) | [`fanuc/r2000ic_165r`](fanuc/r2000ic_165r) | 3.10 m | 5.6 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_190s.png" width="90"> | R-2000/190-20C (R-2000iC/190S) | [`fanuc/r2000ic_190s`](fanuc/r2000ic_190s) | 2.04 m | 7.1 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_190u.png" width="90"> | R-2000iC/190U | [`fanuc/r2000ic_190u`](fanuc/r2000ic_190u) | 3.10 m | 6.2 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_210f.png" width="90"> | R-2000/210F-27C (R-2000iC/210F) | [`fanuc/r2000ic_210f`](fanuc/r2000ic_210f) | 2.65 m | 5.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_210l.png" width="90"> | R-2000/210F-31C (R-2000iC/210L) | [`fanuc/r2000ic_210l`](fanuc/r2000ic_210l) | 3.10 m | 6.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_210r.png" width="90"> | R-2000/210R-31C (R-2000iC/210R) | [`fanuc/r2000ic_210r`](fanuc/r2000ic_210r) | 3.10 m | 5.6 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_210we.png" width="90"> | R-2000/210F-25C Wash (R-2000iC/210WE) | [`fanuc/r2000ic_210we`](fanuc/r2000ic_210we) | 2.77 m | 6.0 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_220u.png" width="90"> | R-2000/220U-25C (R-2000iC/220U) | [`fanuc/r2000ic_220u`](fanuc/r2000ic_220u) | 2.65 m | 4.9 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_240f.png" width="90"> | R-2000/240F-27C (R-2000iC/240F) | [`fanuc/r2000ic_240f`](fanuc/r2000ic_240f) | 2.65 m | 5.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_270f.png" width="90"> | R-2000/270F-27C (R-2000iC/270F) | [`fanuc/r2000ic_270f`](fanuc/r2000ic_270f) | 2.65 m | 6.3 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000ic_270r.png" width="90"> | R-2000/270R-31C (R-2000iC/270R) | [`fanuc/r2000ic_270r`](fanuc/r2000ic_270r) | 3.10 m | 6.8 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000id_100fh.png" width="90"> | R-2000/100F-26D Hollow (R-2000iD/100FH) | [`fanuc/r2000id_100fh`](fanuc/r2000id_100fh) | 2.60 m | 6.1 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000id_165fh.png" width="90"> | R-2000/165F-26D Hollow (R-2000iD/165FH) | [`fanuc/r2000id_165fh`](fanuc/r2000id_165fh) | 2.60 m | 6.1 MB | Apache-2.0 |
| <img src="thumbnails/fanuc-r2000id_210fh.png" width="90"> | R-2000/210F-26D Hollow (R-2000iD/210FH) | [`fanuc/r2000id_210fh`](fanuc/r2000id_210fh) | 2.60 m | 6.1 MB | Apache-2.0 |

### YASKAWA (42종)

| | 기종 | 폴더 | 도달 거리 | 크기 | 라이선스 |
|---|---|---|---|---|---|
| <img src="thumbnails/yaskawa-ar2010.png" width="90"> | AR2010 | [`yaskawa/ar2010`](yaskawa/ar2010) | 2.01 m | 1.6 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-es165.png" width="90"> | ES165RD II | [`yaskawa/es165`](yaskawa/es165) | 3.14 m | 2.3 MB | Apache-2.0 |
| <img src="thumbnails/yaskawa-es200_120.png" width="90"> | ES200RD II-120 | [`yaskawa/es200_120`](yaskawa/es200_120) | 4.00 m | 2.4 MB | Apache-2.0 |
| <img src="thumbnails/yaskawa-gp110.png" width="90"> | GP110 | [`yaskawa/gp110`](yaskawa/gp110) | 2.24 m | 2.6 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp12.png" width="90"> | GP12 | [`yaskawa/gp12`](yaskawa/gp12) | 1.44 m | 3.8 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp165r.png" width="90"> | GP165R | [`yaskawa/gp165r`](yaskawa/gp165r) | 3.14 m | 2.4 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp165r_equipped.png" width="90"> | GP165R (스폿 용접 하네스) | [`yaskawa/gp165r_equipped`](yaskawa/gp165r_equipped) | 3.14 m | 2.4 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp180.png" width="90"> | GP180 | [`yaskawa/gp180`](yaskawa/gp180) | 2.70 m | 3.6 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp180_120.png" width="90"> | GP180-120 | [`yaskawa/gp180_120`](yaskawa/gp180_120) | 3.06 m | 4.0 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp200r.png" width="90"> | GP200R | [`yaskawa/gp200r`](yaskawa/gp200r) | 3.14 m | 2.7 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp20hl.png" width="90"> | GP20HL | [`yaskawa/gp20hl`](yaskawa/gp20hl) | 3.12 m | 3.0 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp215.png" width="90"> | GP215 | [`yaskawa/gp215`](yaskawa/gp215) | 2.91 m | 0.9 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp225.png" width="90"> | GP225 | [`yaskawa/gp225`](yaskawa/gp225) | 2.70 m | 2.5 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp25.png" width="90"> | GP25 | [`yaskawa/gp25`](yaskawa/gp25) | 1.73 m | 3.3 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp250.png" width="90"> | GP250 | [`yaskawa/gp250`](yaskawa/gp250) | 2.71 m | 1.2 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp25_12.png" width="90"> | GP25-12 | [`yaskawa/gp25_12`](yaskawa/gp25_12) | 2.01 m | 3.1 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp25_20.png" width="90"> | GP25-20 | [`yaskawa/gp25_20`](yaskawa/gp25_20) | 1.80 m | 2.7 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp35l.png" width="90"> | GP35L | [`yaskawa/gp35l`](yaskawa/gp35l) | 2.54 m | 2.3 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp4.png" width="90"> | GP4 | [`yaskawa/gp4`](yaskawa/gp4) | 0.55 m | 2.6 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp50.png" width="90"> | GP50 | [`yaskawa/gp50`](yaskawa/gp50) | 2.06 m | 3.3 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp7.png" width="90"> | GP7 | [`yaskawa/gp7`](yaskawa/gp7) | 0.93 m | 3.7 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp70l.png" width="90"> | GP70L | [`yaskawa/gp70l`](yaskawa/gp70l) | 2.73 m | 2.6 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp8.png" width="90"> | GP8 | [`yaskawa/gp8`](yaskawa/gp8) | 0.73 m | 3.5 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp88.png" width="90"> | GP88 | [`yaskawa/gp88`](yaskawa/gp88) | 2.24 m | 6.2 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-gp8l.png" width="90"> | GP8L | [`yaskawa/gp8l`](yaskawa/gp8l) | 1.64 m | 3.0 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-hc10.png" width="90"> | HC10 | [`yaskawa/hc10`](yaskawa/hc10) | 1.21 m | 2.7 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-hc10dt.png" width="90"> | HC10DT | [`yaskawa/hc10dt`](yaskawa/hc10dt) | 1.21 m | 3.0 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-hc10dt_b10.png" width="90"> | HC10DT-B10 | [`yaskawa/hc10dt_b10`](yaskawa/hc10dt_b10) | 1.21 m | 2.0 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-hc10dtp_b00.png" width="90"> | HC10DTP-B00 | [`yaskawa/hc10dtp_b00`](yaskawa/hc10dtp_b00) | 1.21 m | 2.0 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-hc20dt.png" width="90"> | HC20DT | [`yaskawa/hc20dt`](yaskawa/hc20dt) | 1.70 m | 2.7 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-hc20dtp.png" width="90"> | HC20DTP | [`yaskawa/hc20dtp`](yaskawa/hc20dtp) | 1.70 m | 2.7 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-hc30pl.png" width="90"> | HC30PL | [`yaskawa/hc30pl`](yaskawa/hc30pl) | 1.70 m | 2.7 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-ma2010.png" width="90"> | MA2010 | [`yaskawa/ma2010`](yaskawa/ma2010) | 2.01 m | 1.3 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-mh110.png" width="90"> | MH110 | [`yaskawa/mh110`](yaskawa/mh110) | 2.24 m | 2.6 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-mh12.png" width="90"> | MH12 | [`yaskawa/mh12`](yaskawa/mh12) | 1.44 m | 4.0 MB | Apache-2.0 |
| <img src="thumbnails/yaskawa-mh5.png" width="90"> | MH5 | [`yaskawa/mh5`](yaskawa/mh5) | 0.71 m | 1.7 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-mh50.png" width="90"> | MH50 | [`yaskawa/mh50`](yaskawa/mh50) | 2.06 m | 2.7 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-mh5l.png" width="90"> | MH5L | [`yaskawa/mh5l`](yaskawa/mh5l) | 0.90 m | 2.4 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-motomini.png" width="90"> | MotoMINI | [`yaskawa/motomini`](yaskawa/motomini) | 0.35 m | 0.9 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-mpx1950.png" width="90"> | MPX1950 | [`yaskawa/mpx1950`](yaskawa/mpx1950) | 1.45 m | 2.5 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-ms210.png" width="90"> | MS210 | [`yaskawa/ms210`](yaskawa/ms210) | 2.70 m | 2.5 MB | BSD-3-Clause |
| <img src="thumbnails/yaskawa-up50n_35.png" width="90"> | UP50N-35 | [`yaskawa/up50n_35`](yaskawa/up50n_35) | 2.52 m | 0.4 MB | BSD-3-Clause |

### HD HYUNDAI ROBOTICS (9종)

| | 기종 | 폴더 | 도달 거리 | 크기 | 라이선스 |
|---|---|---|---|---|---|
| <img src="thumbnails/hyundai-ha006b.png" width="90"> | HA006B | [`hyundai/ha006b`](hyundai/ha006b) | 1.43 m | 1.7 MB | BSD-3-Clause |
| <img src="thumbnails/hyundai-hdf7_9.png" width="90"> | HDF7-9 | [`hyundai/hdf7_9`](hyundai/hdf7_9) | 0.93 m | 2.0 MB | BSD-3-Clause |
| <img src="thumbnails/hyundai-hdf8_8.png" width="90"> | HDF8-8 | [`hyundai/hdf8_8`](hyundai/hdf8_8) | 0.83 m | 1.8 MB | BSD-3-Clause |
| <img src="thumbnails/hyundai-hdr10l_19.png" width="90"> | HDR10L-19 | [`hyundai/hdr10l_19`](hyundai/hdr10l_19) | 1.99 m | 8.4 MB | BSD-3-Clause |
| <img src="thumbnails/hyundai-hdr20_17.png" width="90"> | HDR20-17 | [`hyundai/hdr20_17`](hyundai/hdr20_17) | 1.74 m | 2.6 MB | BSD-3-Clause |
| <img src="thumbnails/hyundai-hdr35_20.png" width="90"> | HDR35-20 | [`hyundai/hdr35_20`](hyundai/hdr35_20) | 2.06 m | 2.0 MB | BSD-3-Clause |
| <img src="thumbnails/hyundai-hdr50_22.png" width="90"> | HDR50-22 | [`hyundai/hdr50_22`](hyundai/hdr50_22) | 2.24 m | 2.1 MB | BSD-3-Clause |
| <img src="thumbnails/hyundai-hh020.png" width="90"> | HH020 | [`hyundai/hh020`](hyundai/hh020) | 1.74 m | 5.7 MB | BSD-3-Clause |
| <img src="thumbnails/hyundai-hs220.png" width="90"> | HS220 · 주행축 | [`hyundai/hs220`](hyundai/hs220) | 2.67 m | 1.4 MB | BSD-3-Clause |

<!-- 기종 표 끝 -->
