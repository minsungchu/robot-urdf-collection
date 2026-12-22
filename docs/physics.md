# 물리 시뮬레이션에 쓰기

[README](../README.md)로 돌아가기

`robot.urdf` 의 `collision` 과 `inertial` 은 원본 값 그대로입니다. 기종마다 원본이 주는 정보가 달라 쓸 수 있는 범위도 다릅니다. `catalog.json` 의 `inertia` 로 구분합니다.

| `inertia` | 기종 | 충돌 검사·접촉 | 중력·관절 토크 |
|---|---|:---:|:---:|
| `"source"` | FANUC 71종 | 가능 | 가능 |
| `"incomplete"` | HYUNDAI 9종 | 가능 | **쓸 수 없음** |
| `null` | YASKAWA 42종, FANUC 20종 | 가능 | 질량 없음 |

- **HYUNDAI:** 원본이 링크 질량은 적었지만 무게중심을 거의 다 `0 0 0` 으로 비워 두었습니다. 무게중심이 링크 형상 밖에 있는 경우도 있어 토크가 틀립니다.
- **질량이 없는 62종:** MuJoCo 는 질량이 없으면 충돌 형상의 부피와 기본 밀도로 질량을 만들어 냅니다. 오류가 나지 않으므로 실제 값으로 착각하지 마십시오.

## MuJoCo 예제

FANUC M-20/25-18D 가 중력을 보상하며 자세를 유지하는 예입니다. 저장소 최상위에서 실행합니다.

```python
# hold.py
import sys
from pathlib import Path
import mujoco

folder = Path(sys.argv[1]).resolve()
urdf = (folder / "robot.urdf").read_text().replace("</robot>", f"""
  <mujoco><compiler meshdir="{folder}" strippath="false" discardvisual="true" fusestatic="false"/></mujoco>
</robot>""")
spec = mujoco.MjSpec.from_string(urdf)

# MuJoCo 는 충돌 메시를 볼록하게 감싸므로 베이스와 1축, 손목의 4축과 6축이 늘 겹친다
links = [spec.joints[i].parent.name for i in range(6)]
base = spec.joints[0].parent.parent.name
for a, b in ((base, links[0]), (links[3], links[5])):
    spec.add_exclude(bodyname1=a, bodyname2=b)

model = spec.compile()
data = mujoco.MjData(model)
data.qpos[:] = start = [0, 0.2, 0.2, 0, -1.2, 0]
while data.time < 1:
    mujoco.mj_forward(model, data)
    data.qfrc_applied[:] = data.qfrc_bias      # 중력 보상 토크 [Nm]
    mujoco.mj_step(model, data)
print("토크 [Nm]", data.qfrc_applied.round(1))
print("1초 뒤 움직인 각도 [rad]", abs(data.qpos - start).max())
```

```bash
uv run --with mujoco python hold.py fanuc/m20id_25
```

MuJoCo 는 `.dae` 를 읽지 못해 `discardvisual` 로 화면용 메시를 뺍니다. 화면에는 충돌 형상이 보입니다.

## 원본에 없는 것

- 마찰과 감쇠(`dynamics`)는 142종 모두 없습니다.
- `effort`(토크 한계)는 원본 값이며 실제 모터 사양과 대조하지 않았습니다. 22종은 0 입니다.
- `gp225`, `m900ia260l`, `m900ib700` 은 균형추 관절을 고정해 균형추의 힘이 빠져 있습니다.
- `gp225` 의 `balancer_link_2` 는 원본에 충돌 형상이 연결되어 있지 않습니다.

이 데이터로 모터를 고르거나 실제 장비의 토크를 예측하지 마십시오.
