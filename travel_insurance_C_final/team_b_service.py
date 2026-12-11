# team_b_service.py
# B 模块：保险产品数据 + 订单接口
# 与 A 模块的保险类型词汇表完全对齐

from __future__ import annotations
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime


# A 规定的 9 个保险类型（必须完全一致）
ALL_TYPES = [
    "航班延误险",
    "航班取消险",
    "航空意外险",
    "行李延误险",
    "综合意外险",
    "旅行医疗险",
    "滑雪专项险",
    "水上运动险",
    "户外运动险",
]


PRODUCTS: List[Dict[str, Any]] = [
    # ---------- 1. 航班延误险 ----------
    {
        "id": "FLY-DELAY-01",
        "company": "中国人保",
        "name": "航班延误无忧基础版",
        "type": "航班延误险",
        "price": 12.0,
        "medical_coverage": 0,
        "death_coverage": 0,
        "deductible": "延误 2 小时起赔",
        "coverage": ["航班延误津贴"],
        "exclusions": ["旅客自身原因导致的延误"],
        "claim_conditions": ["登机牌或电子行程单", "航空公司延误证明"],
        "effective_time": "起飞前 24 小时生效",
        "scenarios": ["飞机"],
        "coverage_options": [
            {"label": "津贴 300 元", "price": 12},
            {"label": "津贴 500 元", "price": 20},
        ],
    },
    {
        "id": "FLY-DELAY-02",
        "company": "平安保险",
        "name": "航班延误中端版",
        "type": "航班延误险",
        "price": 25.0,
        "medical_coverage": 0,
        "death_coverage": 0,
        "deductible": "延误 2 小时起赔",
        "coverage": ["航班延误津贴", "取消航班补偿"],
        "exclusions": ["已提前知晓的航班调整"],
        "claim_conditions": ["登机牌", "航空公司证明"],
        "effective_time": "起飞前 24 小时生效",
        "scenarios": ["飞机"],
        "coverage_options": [
            {"label": "津贴 500 元", "price": 25},
            {"label": "津贴 1000 元", "price": 42},
        ],
    },

    # ---------- 2. 航班取消险 ----------
    {
        "id": "FLY-CANCEL-01",
        "company": "华泰保险",
        "name": "航班取消保障",
        "type": "航班取消险",
        "price": 18.0,
        "medical_coverage": 0,
        "death_coverage": 0,
        "deductible": "无",
        "coverage": ["航班取消导致的改签/住宿损失"],
        "exclusions": ["旅客自身原因取消"],
        "claim_conditions": ["航空公司取消证明", "已支付费用凭证"],
        "effective_time": "投保成功后立即生效",
        "scenarios": ["飞机"],
        "coverage_options": [
            {"label": "最高补偿 1000 元", "price": 18},
            {"label": "最高补偿 3000 元", "price": 35},
        ],
    },

    # ---------- 3. 航空意外险 ----------
    {
        "id": "FLY-ACC-01",
        "company": "中国人保",
        "name": "航空意外基础版",
        "type": "航空意外险",
        "price": 15.0,
        "medical_coverage": 0,
        "death_coverage": 500000,
        "deductible": "无",
        "coverage": ["航空意外身故", "航空意外伤残"],
        "exclusions": ["战争、恐怖活动除外"],
        "claim_conditions": ["死亡证明或伤残鉴定"],
        "effective_time": "登机后生效",
        "scenarios": ["飞机"],
    },
    {
        "id": "FLY-ACC-02",
        "company": "平安保险",
        "name": "航空意外中端版",
        "type": "航空意外险",
        "price": 28.0,
        "medical_coverage": 0,
        "death_coverage": 1000000,
        "deductible": "无",
        "coverage": ["航空意外身故", "航空意外伤残"],
        "exclusions": ["战争、恐怖活动除外"],
        "claim_conditions": ["死亡证明或伤残鉴定"],
        "effective_time": "登机后生效",
        "scenarios": ["飞机"],
    },

    # ---------- 4. 行李延误险 ----------
    {
        "id": "BAG-01",
        "company": "大地保险",
        "name": "行李延误丢失基础版",
        "type": "行李延误险",
        "price": 15.0,
        "medical_coverage": 0,
        "death_coverage": 0,
        "deductible": "200 元",
        "coverage": ["托运行李延误", "托运行李丢失"],
        "exclusions": ["现金、证件、贵重物品除外"],
        "claim_conditions": ["航空公司行李事故证明"],
        "effective_time": "出行当天生效",
        "scenarios": ["飞机"],
        "coverage_options": [
            {"label": "保额 3000 元", "price": 15},
            {"label": "保额 5000 元", "price": 25},
        ],
    },
    {
        "id": "BAG-02",
        "company": "华泰保险",
        "name": "行李延误中端版",
        "type": "行李延误险",
        "price": 28.0,
        "medical_coverage": 0,
        "death_coverage": 0,
        "deductible": "100 元",
        "coverage": ["托运行李延误", "托运行李丢失", "随身物品被盗"],
        "exclusions": ["贵重物品需单独申报"],
        "claim_conditions": ["行李事故证明", "报警回执"],
        "effective_time": "出行当天生效",
        "scenarios": ["飞机"],
    },

    # ---------- 5. 综合意外险 ----------
    {
        "id": "GEN-ACC-01",
        "company": "阳光保险",
        "name": "综合意外基础版",
        "type": "综合意外险",
        "price": 18.0,
        "medical_coverage": 20000,
        "death_coverage": 200000,
        "deductible": "100 元",
        "coverage": ["意外身故", "意外伤残", "意外医疗"],
        "exclusions": ["高风险运动除外", "既往症除外"],
        "claim_conditions": ["医院诊断证明", "伤残鉴定（如需要）"],
        "effective_time": "次日零时生效",
        "scenarios": ["普通旅行", "飞机", "高铁", "自驾"],
    },
    {
        "id": "GEN-ACC-02",
        "company": "平安保险",
        "name": "综合意外中端版",
        "type": "综合意外险",
        "price": 32.0,
        "medical_coverage": 50000,
        "death_coverage": 500000,
        "deductible": "0 元",
        "coverage": ["意外身故", "意外伤残", "意外医疗", "烧伤"],
        "exclusions": ["高风险运动除外"],
        "claim_conditions": ["医院诊断证明", "伤残鉴定"],
        "effective_time": "次日零时生效",
        "scenarios": ["普通旅行", "飞机", "自驾"],
    },

    # ---------- 6. 旅行医疗险 ----------
    {
        "id": "MED-01",
        "company": "泰康在线",
        "name": "旅行医疗基础版",
        "type": "旅行医疗险",
        "price": 20.0,
        "medical_coverage": 50000,
        "death_coverage": 100000,
        "deductible": "100 元",
        "coverage": ["意外医疗", "急性病医疗", "门诊住院"],
        "exclusions": ["既往症除外", "高风险运动除外"],
        "claim_conditions": ["医院诊断证明", "费用清单"],
        "effective_time": "次日零时生效",
        "scenarios": ["普通旅行", "城市观光"],
        "coverage_options": [
            {"label": "医疗 5 万", "medical_coverage": 50000, "price": 20},
            {"label": "医疗 10 万", "medical_coverage": 100000, "price": 32},
        ],
    },
    {
        "id": "MED-02",
        "company": "众安保险",
        "name": "旅行医疗中端版",
        "type": "旅行医疗险",
        "price": 35.0,
        "medical_coverage": 200000,
        "death_coverage": 300000,
        "deductible": "0 元",
        "coverage": ["意外医疗", "急性病医疗", "住院津贴"],
        "exclusions": ["既往症除外", "妊娠相关除外"],
        "claim_conditions": ["医院诊断证明", "费用发票"],
        "effective_time": "次日零时生效",
        "scenarios": ["普通旅行", "徒步"],
        "coverage_options": [
            {"label": "医疗 20 万", "medical_coverage": 200000, "price": 35},
            {"label": "医疗 50 万", "medical_coverage": 500000, "price": 58},
        ],
    },

    # ---------- 7. 滑雪专项险 ----------
    {
        "id": "SKI-01",
        "company": "阳光保险",
        "name": "滑雪运动意外险基础版",
        "type": "滑雪专项险",
        "price": 22.0,
        "medical_coverage": 50000,
        "death_coverage": 200000,
        "deductible": "100 元",
        "coverage": ["滑雪意外医疗", "骨折津贴"],
        "exclusions": ["专业竞赛除外", "酒后滑雪除外"],
        "claim_conditions": ["医院诊断证明", "事故证明"],
        "effective_time": "次日零时生效",
        "scenarios": ["滑雪", "滑冰", "雪地摩托"],
        "coverage_options": [
            {"label": "医疗 5 万", "medical_coverage": 50000, "price": 22},
            {"label": "医疗 10 万", "medical_coverage": 100000, "price": 38},
        ],
    },
    {
        "id": "SKI-02",
        "company": "平安保险",
        "name": "高端滑雪保障计划",
        "type": "滑雪专项险",
        "price": 48.0,
        "medical_coverage": 100000,
        "death_coverage": 500000,
        "deductible": "0 元",
        "coverage": ["滑雪意外医疗", "意外身故/伤残", "紧急医疗转运", "雪具损坏"],
        "exclusions": ["专业竞赛除外"],
        "claim_conditions": ["医院诊断证明", "雪具购买凭证"],
        "effective_time": "投保成功后立即生效",
        "scenarios": ["滑雪", "雪场活动"],
        "coverage_options": [
            {"label": "医疗 10 万", "medical_coverage": 100000, "price": 48},
            {"label": "医疗 30 万", "medical_coverage": 300000, "price": 88},
        ],
    },

    # ---------- 8. 水上运动险 ----------
    {
        "id": "WATER-01",
        "company": "众安保险",
        "name": "水上运动意外险",
        "type": "水上运动险",
        "price": 28.0,
        "medical_coverage": 80000,
        "death_coverage": 300000,
        "deductible": "100 元",
        "coverage": ["水上运动意外医疗", "意外身故/伤残"],
        "exclusions": ["专业竞赛除外", "无资质教练指导除外"],
        "claim_conditions": ["医院诊断证明", "活动证明"],
        "effective_time": "次日零时生效",
        "scenarios": ["潜水", "冲浪", "游泳", "漂流"],
    },

    # ---------- 9. 户外运动险 ----------
    {
        "id": "OUTDOOR-01",
        "company": "安联保险",
        "name": "户外运动意外险",
        "type": "户外运动险",
        "price": 25.0,
        "medical_coverage": 50000,
        "death_coverage": 300000,
        "deductible": "100 元",
        "coverage": ["户外运动意外医疗", "意外身故/伤残", "紧急救援"],
        "exclusions": ["专业竞赛除外", "无资质教练指导除外"],
        "claim_conditions": ["医院诊断证明", "活动证明"],
        "effective_time": "次日零时生效",
        "scenarios": ["登山", "徒步", "攀岩", "蹦极", "骑行", "露营"],
    },
]


def get_products(required_types: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """
    产品查询接口
    - required_types: 可选，按保险类型筛选（必须与 A 的 needs 使用完全相同的名称）
    """
    if not required_types:
        return [p.copy() for p in PRODUCTS]
    return [p.copy() for p in PRODUCTS if p.get("type") in required_types]


def create_order(selected_products: List[Dict[str, Any]], trip_info: Dict[str, Any]) -> Dict[str, Any]:
    """
    订单创建接口（Demo 模拟）
    必须返回：order_id, policy_id, status, total_price, start_date, end_date, products
    """
    if not selected_products:
        raise ValueError("selected_products 不能为空")

    total = 0.0
    for p in selected_products:
        try:
            total += float(p.get("price", 0))
        except (TypeError, ValueError):
            pass

    ts = datetime.now().strftime("%Y%m%d%H%M%S")
    order_id = f"ORD-{ts}-{uuid.uuid4().hex[:6].upper()}"
    policy_id = f"POL-{ts}-{uuid.uuid4().hex[:6].upper()}"

    return {
        "order_id": order_id,
        "policy_id": policy_id,
        "status": "待支付",
        "total_price": round(total, 2),
        "start_date": trip_info.get("start_date"),
        "end_date": trip_info.get("end_date"),
        "products": selected_products,
    }


# ====================== 本地快速自测 ======================
if __name__ == "__main__":
    print(f"产品总数: {len(PRODUCTS)}")
    types = sorted({p["type"] for p in PRODUCTS})
    print(f"覆盖类型 ({len(types)}): {types}")
    print("是否覆盖全部 9 类:", set(types) == set(ALL_TYPES))

    print("\n=== 飞机相关 4 类 ===")
    plane = get_products(["航班延误险", "航班取消险", "航空意外险", "行李延误险"])
    print(f"筛选到 {len(plane)} 款")

    print("\n=== 模拟下单（预算约 100 元）===")
    demo_trip = {
        "start_date": "2027-01-01",
        "end_date": "2027-01-05",
        "transport": ["飞机"],
        "activities": ["滑雪"],
    }
    selected = [
        PRODUCTS[0],   # 延误 12
        PRODUCTS[2],   # 取消 18
        PRODUCTS[3],   # 航空意外 15
        PRODUCTS[5],   # 行李 15
        PRODUCTS[7],   # 综合意外 18
        PRODUCTS[9],   # 医疗 20
        PRODUCTS[11],  # 滑雪 22
    ]
    order = create_order(selected, demo_trip)
    print(f"总价: {order['total_price']} 元")
    print(order)