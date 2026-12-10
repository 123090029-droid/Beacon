"""理赔演示记录：只保存材料文件名，不保存上传文件内容。"""

from datetime import datetime
from uuid import uuid4


def create_claim(policy_id, claim_type, description, event_date, location,
                 materials, mode="辅助理赔"):
    # 生成演示理赔编号；正式理赔由保险公司系统处理。
    return {
        "claim_id": f"CLM-{datetime.now():%Y%m%d}-{uuid4().hex[:6].upper()}",
        "policy_id": policy_id,
        "claim_type": claim_type,
        "description": description,
        "event_date": str(event_date),
        "location": location,
        "materials": materials,
        "mode": mode,
        "status": "待保险公司审核（模拟）",
        "submitted_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
