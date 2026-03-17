# PipeLab

PipeLab 是一个面向管材工艺工程师的轻量级后端原型，用于记录材料调试与成品测试，并快速判断批次是否通过。

## 功能

- 记录一次试验（材料、工艺参数、测试结果）
- 根据阈值规则自动判定 `pass / review / fail`
- 统计试验通过率
- 提供 REST API 便于后续接入前端系统

## 快速启动

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

启动后访问：

- API 文档：`http://127.0.0.1:8000/docs`

## 运行测试

```bash
pytest -q
```

## 示例请求

```bash
curl -X POST http://127.0.0.1:8000/trials \
  -H "Content-Type: application/json" \
  -d '{
    "material_code": "PE100-A",
    "process": {
      "zone_temp_c": [185, 190, 195, 200],
      "screw_speed_rpm": 42,
      "vacuum_kpa": -0.06,
      "haul_off_speed_mpm": 2.8
    },
    "tests": {
      "ring_stiffness_kn_m2": 9.1,
      "hydrostatic_test_h": 170,
      "impact_pass_rate": 0.95,
      "wall_thickness_mm": 12.2,
      "target_wall_thickness_mm": 12.0
    }
  }'
```
