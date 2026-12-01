# 架构图 — 直接用固定文件 serve
from django.http import FileResponse, JsonResponse
import os
import json

from django.views.decorators.csrf import ensure_csrf_cookie
def architecture_diagram_view(request):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "architecture_diagram.html")
    return FileResponse(open(path, "rb"), content_type="text/html")
# 企业督办看板 — test 页面
def kanban_view(request):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kanban.html")
    return FileResponse(open(path, "rb"), content_type="text/html")

# 矿山安全生产数字化管理清单
def mine_safety_checklist_view(request):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'mine_safety_checklist.html')
    return FileResponse(open(path, 'rb'), content_type='text/html')
# 装药结构示意图工具
def zhuangyao_structure_view(request):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "装药结构图工具.html")
    return FileResponse(open(path, "rb"), content_type="text/html")

# 变电站机房东炮 · 爆破土方三维分析
def tufang3d_view(request):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "变电站_机房东炮_土方三维.html")
    return FileResponse(open(path, "rb"), content_type="text/html")

# 装药结构示意图工具 · 水平孔
def zhuangyao_horizontal_view(request):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "装药结构图工具_水平孔.html")
    return FileResponse(open(path, "rb"), content_type="text/html")
# 钻孔布置图工具
def drill_layout_view(request):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "钻孔布置图工具.html")
    return FileResponse(open(path, "rb"), content_type="text/html")

# 装药结构图 · 三段合一（掏槽 / 辅助 / 周边）
def zhuangyao_three_view(request):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "装药结构图工具_三段.html")
    return FileResponse(open(path, "rb"), content_type="text/html")


# 孔距排距计算
def kongju_view(request):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "孔距排距计算.html")
    return FileResponse(open(path, "rb"), content_type="text/html")

# 隧道开挖立体图（靖宇1#施工支洞，v18）
@ensure_csrf_cookie
def tunnel3d_view(request):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "隧道开挖立体图.html")
    return FileResponse(open(path, "rb"), content_type="text/html")


DESIGNS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tunnel_designs.json")
DESIGN_KEYS = ("id", "code", "date", "upZ", "upH", "lZ", "lH", "rZ", "rH",
               "s1W", "s1Z", "s1H", "s2W", "s2Z", "s2H", "s3W", "s3Z", "s3H",
               "rockLen", "qK")


def tunnel_designs_view(request):
    """隧道设计编号库：GET 读 JSON；POST 覆盖写 JSON（先写 .tmp 再 os.replace 原子替换）"""
    if request.method == "GET":
        if os.path.exists(DESIGNS_FILE):
            try:
                with open(DESIGNS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    return JsonResponse(data)
            except Exception:
                pass
        return JsonResponse({"rows": [], "selected": ""})
    if request.method == "POST":
        try:
            payload = json.loads(request.body.decode("utf-8") or "{}")
            rows = payload.get("rows") or []
            if not isinstance(rows, list):
                raise ValueError("rows 必须是数组")
            clean = []
            for r in rows[:500]:
                if isinstance(r, dict):
                    clean.append({k: r.get(k, "") for k in DESIGN_KEYS})
            data = {"rows": clean, "selected": payload.get("selected", "")}
            tmp = DESIGNS_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
            os.replace(tmp, DESIGNS_FILE)
            return JsonResponse({"ok": True, "count": len(clean)})
        except Exception as e:
            return JsonResponse({"ok": False, "error": str(e)}, status=400)
    return JsonResponse({"ok": False, "error": "method not allowed"}, status=405)
