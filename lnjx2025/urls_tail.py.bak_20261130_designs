# 架构图 — 直接用固定文件 serve
from django.http import FileResponse
import os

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
def tunnel3d_view(request):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "隧道开挖立体图.html")
    return FileResponse(open(path, "rb"), content_type="text/html")
