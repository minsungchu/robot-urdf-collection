# Robot Simulator 에서 쓰기

Robot Simulator 를 쓰는 경우에만 필요한 내용입니다. [README](../README.md)로 돌아가기

모델 폴더를 아래 위치에 넣고 다시 실행하면 기종 목록에 나옵니다.

```text
~/.robot-simulator/profiles/<프로필>/<로봇>/robots/<모델 ID>/
```

## 주행축(주행레일)

제조사 자료에 레일 모델은 없습니다. 대신 `robot.json` 의 `track` 이 로봇 전체를 직선으로 움직입니다. `m20id_25` 와 `hs220` 에 들어 있고, FANUC 과 HYUNDAI 의 다른 기종에도 더할 수 있습니다. 시뮬레이터에 넣은 복사본의 `robot.json` 을 고치십시오. YASKAWA 는 지원하지 않습니다.

```json
"track": { "min": -2500, "max": 2500, "speed": 1.0, "jog_speed": 0.2, "dir": "+X" }
```

| 키 | 단위 | 설명 |
|---|---|---|
| `min`, `max` | mm | 이동 범위. HYUNDAI 는 `min` 없이 0 부터 시작 |
| `speed`, `jog_speed` | m/s | 최고 속도, 조그 속도 |
| `dir` | | `+X`, `-X`, `+Y`, `-Y`. FANUC 전용이며 HYUNDAI 는 항상 +X |

## 실제 컨트롤러와 다를 수 있는 값

- YASKAWA 의 `pulse_per_deg` 는 `gp12` 에만 있습니다. 나머지는 시뮬레이터가 1도를 1000펄스로 가정하므로, 실제 장비의 값을 넣어야 펄스가 맞습니다.
- `r2000ic_100p`, `r2000ic_100ph`, `r2000ic_165r`, `r2000ic_210r`, `r2000ic_270r`, `m430ia2p` 는 영점 자세나 J2·J3 관계가 다른 FANUC 기종과 달라, 자세 표기와 J3 값이 어긋날 수 있습니다.
