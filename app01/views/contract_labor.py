from django.shortcuts import render, HttpResponse, redirect
import time
import torch
import torch.nn as nn
import json
import tempfile
import cv2
from rapidocr_onnxruntime import RapidOCR
from django.http import JsonResponse
from app01 import models
from app01.models import UploadedZhaopian
from app01 import modelform
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.views.decorators.csrf import csrf_protect, csrf_exempt
import zipfile
import io
from app01.services import export_service
from collections import defaultdict
from app01.jiami import md5
from app01.func import *
from app01.photo import *
from django_filters.views import FilterView
from django.views.generic import ListView
import pandas as pd
from openpyxl import load_workbook
import os
from docx import Document
import sqlite3 as sl
from django.shortcuts import render
from django.apps import apps
from app01.models import ExplosiveInventoryItem
from app01.modelform import ExplosiveInventoryItemForm
from PIL import Image
import io
import os
from django.core.files.base import ContentFile
from openpyxl import Workbook
import time as _time_mod

DESIGN_VER = 'design-v5-nameclean'


def _eval_xlsx_formula(f):
    """把简单 Excel 公式算成数值（ROUND / SUM / 四则）；算不了返回 None。"""
    import re as _rx
    try:
        expr = str(f).lstrip('=').strip()
        m = _rx.fullmatch(r'(?i)ROUND\(\s*(.+?)\s*,\s*(-?\d+)\s*\)', expr)
        if m:
            v = _eval_xlsx_formula('=' + m.group(1))
            return None if v is None else round(float(v), int(m.group(2)))
        m = _rx.fullmatch(r'(?i)SUM\(\s*(.*?)\s*\)', expr)
        if m:
            total = 0.0
            for part in m.group(1).split(','):
                v = _eval_xlsx_formula('=' + part)
                total += float(v or 0)
            return total
        if _rx.fullmatch(r'[\d\.\+\-\*/\(\)\s]+', expr):
            return eval(expr, {'__builtins__': {}}, {})
    except Exception:
        return None
    return None


def _open_xlsx_pair(fobj):
    """返回 (缓存值表, 公式表)：公式单元格优先取缓存值，没有缓存再求值。"""
    import io as _io
    fobj.seek(0)
    raw = fobj.read()
    fobj.seek(0)
    ws_v = load_workbook(_io.BytesIO(raw), data_only=True).worksheets[0]
    ws_f = load_workbook(_io.BytesIO(raw), data_only=False).worksheets[0]
    return ws_v, ws_f


def _cell_value(ws_v, ws_f, r, c):
    v = ws_v.cell(r, c).value
    if v is None:
        fv = ws_f.cell(r, c).value
        if isinstance(fv, str) and fv.strip().startswith('='):
            ev = _eval_xlsx_formula(fv)
            if ev is not None:
                v = ev
            else:
                print('=== 公式未能求值(按空值处理): R%dC%d %r' % (r, c, fv[:100]), flush=True)
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return v
from PIL import Image
from openpyxl.drawing.image import Image as ExcelImage
import base64
from django.core.validators import MinLengthValidator, MaxLengthValidator, RegexValidator
from django.conf import settings
import uuid
import json
import sys
sys.path.insert(0, "/root/django")
import utils
import sys
sys.path.insert(0, "/root/django")
import utils

from openpyxl import Workbook
from django.http import HttpResponse
import io
from datetime import datetime


import zipfile
from io import BytesIO

from aip import AipBodyAnalysis
import base64
import io
from PIL import Image
import os
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework import status
# 百度API配置
APP_ID = '118049497'
API_KEY = 'AmK3oZpZhns9jAm2rJgzRyLq'
SECRET_KEY = 'LbbCCzQyv1FlytQxBHstZ5Yt5i4B7pMw'
client = AipBodyAnalysis(APP_ID, API_KEY, SECRET_KEY)


def contractlabor_add(request):
    title = 'tu'
    if request.method == 'POST':
        # 删除原来的 model_name 获取逻辑
        files = request.FILES.getlist('file')
        for file in files:
            time.sleep(0.1)
            if file.name.endswith('.xlsx'):
                wb = load_workbook(file)
            elif file.name.endswith('.docx'):
                document = Document(file)

        ws = wb.worksheets[0]
        row_No = ws.max_row+1
        col_No = ws.max_column+1
        for table_row in range(2, row_No):
            for file in files:
                if file.name.endswith('.xlsx'):
                    wb = load_workbook(file)
                elif file.name.endswith('.docx'):
                    document = Document(file)

            for table_col in range(1, col_No):
                合同(str(ws.cell(1, table_col).value), cell_text(
                    ws.cell(table_row, table_col).value), document)

            姓名 = str(ws.cell(table_row, 3).value)
            img_io = io.BytesIO()

            document.save(img_io)
            document_bytes = img_io.getvalue()  # 直接获取字节数据

            # 创建模型实例
            models.ContractLabor.objects.create(
                name=str(ws.cell(table_row, 3).value),
                id_number=str(ws.cell(table_row, 7).value),
                contract_file=ContentFile(document_bytes, name=f"{姓名}.docx"),

            )

        return redirect("/home/contractlabor_list")

    else:
        model_names = models.ContractLabor.objects.values_list(
            'name', flat=True).distinct()
        return render(request, 'contractlabor_add.html', {'model_names': model_names})


def contractlabor_delete(request):

    id = request.GET.get('id')
    models.ContractLabor.objects.filter(id=str(id)).delete()
    return redirect("/home/contractlabor_list")


def contractlabor_list(request):
    title = 'contractlabor'
    if request.method == "GET":
        data = models.ContractLabor.objects.values("name", "id_number", "contract_file", "created_at").order_by('-id')[:100]
        model_fields = models.ContractLabor._meta.fields
        cols = [{'verbose_name': field.verbose_name} for field in model_fields if field.attname not in ('id', 'location')]

        # 添加操作列
        cols.append({'verbose_name': '操作'})
        return render(request, 'contractlabor_list.html', {
            "data": data,
            "cols": cols,
            "title": title,
            "export_url": "/home/contractlabor_export_zip"  # 新增导出参数
        })

# 新增合同导出函数


@require_role("爆破工程技术人员", "资料员")
def contractlabor_export_zip(request):
    zip_buffer = export_service.contractlabor_export_zip()
    response = HttpResponse(zip_buffer, content_type='application/zip')
    response['Content-Disposition'] = 'attachment; filename="labor_contracts.zip"'
    return response



def design_list(request):
    """设计批量处理 — 独立列表（不与合同共用）"""
    data = models.DesignDoc.objects.order_by('-id')[:200]
    return render(request, 'design_list.html', {'data': data})


_ZY_FIGNAMES = {'fig1': 'fig1_zhuangyao.png', 'fig2': 'fig2_poumian.png',
                'fig3': 'fig3_zhuankong.png', 'fig4': 'fig4_qibao.png',
                'fig5': 'fig5_jingjie.png'}

def _insert_figs(document, fig_map, total_holes=None):
    """支洞设计文档插图：
    ① 模板里写 {{图1}}~{{图5}}（或 {{图片1}}~{{图片5}}）占位符 → 精确插到该段；
    ② 没写占位符的图位 → 按标题自动定位兜底；
    装药标题合并（删 图1-1~1-4）、图4 孔数替换照旧。"""
    import re as _re
    from docx.oxml.ns import qn as _qn
    from docx.oxml import OxmlElement as _OxmlElement
    from docx.text.paragraph import Paragraph as _Paragraph
    from docx.shared import Pt as _Pt, Mm

    _FIG_CAPTIONS = {
        'fig1': '图1  装药结构示意图',
        'fig2': '图2  掏槽孔刨面图',
        'fig3': '图3  钻孔布置平面图',
        'fig4': '图4  起爆顺序及起爆网络联接图',
        'fig5': '图5  警戒区域示意图',
    }

    # 插图宽度按模板各节实际可用宽度自适应（留 3mm 余量），不超过 160mm
    _fig_mm = 160.0
    try:
        _usable = min(s.page_width.mm - s.left_margin.mm - s.right_margin.mm
                      for s in document.sections)
        _fig_mm = max(80.0, min(160.0, _usable - 3.0))
    except Exception:
        pass
    _fig_w = Mm(_fig_mm)
    print('=== 设计批量 插图宽度: %.1fmm (可用 %.1fmm)' % (_fig_mm, _fig_mm + 3.0), flush=True)

    def _add_caption(p, key):
        """图题并入图片同一段落（换行后居中），避免图与图题被分页拆开。"""
        text = _FIG_CAPTIONS.get(key)
        if not text or p is None:
            return
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_break()          # 段内换行，图题落到图片下方
        r = p.add_run(text)
        r.font.size = _Pt(14)
        r.font.name = '宋体'
        r._element.get_or_add_rPr().rFonts.set(_qn('w:eastAsia'), '宋体')

    ps = document.paragraphs
    has_ph = any('{{图' in p.text or '{{图片' in p.text for p in ps)
    _PROBE = ('{{图', '{{图片', '装药结构图（图1', '掏槽孔刨面图',
              '钻孔布置平面图', '起爆顺序及起爆网络联接图', '警戒区域示意图')
    if not (has_ph or any(any(a in p.text for a in _PROBE) for p in ps)):
        return
    from docx.shared import Mm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    # 0) 占位符优先：{{图1}}~{{图5}} / {{图一}}~{{图五}} / {{图片1}} / {{图片一}} 等
    done = set()
    if has_ph:
        for p in list(ps):
            m = _re.search(r'\{\{(?:图|图片)([1-5一二三四五])\}\}', p.text)
            if not m:
                continue
            label = m.group(1)
            num = {'一': '1', '二': '2', '三': '3', '四': '4', '五': '5'}.get(label, label)
            k = 'fig' + num
            if k not in fig_map:
                continue
            try:
                p.text = ''
                p.paragraph_format.left_indent = Mm(0)
                p.paragraph_format.first_line_indent = Mm(0)
                p.paragraph_format.keep_with_next = True   # 图与下方图题同页
                p.add_run().add_picture(fig_map[k], width=_fig_w)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                _add_caption(p, k)
                done.add(k)
            except Exception as e:
                print('=== 设计批量 占位符插图失败:', label, repr(e), flush=True)
    # 1) 装药标题合并：删 图1-1~1-4
    for p in list(ps):
        t = p.text.strip()
        if t.startswith('装药结构图（图1-'):
            p._element.getparent().remove(p._element)
    # 2) 图4 孔数
    if total_holes:
        for p in ps:
            if '共88孔' in p.text:
                for r in p.runs:
                    r.text = r.text.replace('共88孔', '共%d孔' % total_holes)
                if '共88孔' in p.text:
                    p.text = p.text.replace('共88孔', '共%d孔' % total_holes)
    # 3) 未用占位符的图位：按标题定位兜底
    keys = [('装药结构图（图1）', 'fig1'),
            ('掏槽孔刨面图（图2）', 'fig2'),
            ('钻孔布置平面图（图3）', 'fig3'),
            ('起爆顺序及起爆网络联接图', 'fig4'),
            ('警戒区域示意图（图5）', 'fig5')]
    for anchor, k in keys:
        if k in done:
            continue
        data = fig_map.get(k)
        if not data:
            continue
        idx = next((i for i, p in enumerate(ps) if anchor in p.text), None)
        if idx is None:
            print('=== 设计批量 未找到图位:', anchor, flush=True)
            continue
        target = None
        for j in range(idx + 1, min(idx + 4, len(ps))):
            if not ps[j].text.strip():
                target = ps[j]
                break
        if target is None:
            target = ps[idx].insert_paragraph_before('')
        target.paragraph_format.left_indent = Mm(0)
        target.paragraph_format.first_line_indent = Mm(0)
        target.paragraph_format.keep_with_next = True   # 图与下方图题同页
        run = target.add_run()
        try:
            run.add_picture(data, width=_fig_w)
            target.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _add_caption(target, k)
            done.add(k)

        except Exception as e:
            print('=== 设计批量 插图失败:', anchor, repr(e), flush=True)


def design_upload(request):
    """设计批量处理 — 按行出（每行 x 每个模板各一份）；
    第二个 Excel（爆破参数设计表）整表插入模板的 {{table}} 位置。"""
    import re as _re

    def read_table_xlsx(fobj):
        ws_, ws_f_ = _open_xlsx_pair(fobj)
        ncol_ = ws_.max_column

        def row_vals(r):
            return [cell_text(_cell_value(ws_, ws_f_, r, c)) for c in range(1, ncol_ + 1)]

        # 第 1 行若只有 1 个非空格 -> 视为大标题行，表头在第 2 行
        first = row_vals(1)
        filled = [i for i, v in enumerate(first) if str(v).strip()]
        if len(filled) == 1:
            title_ = str(first[filled[0]]).strip()
            headers_ = row_vals(2)
            start_ = 3
        else:
            title_ = None
            headers_ = first
            start_ = 2
        rows_ = []
        for r in range(start_, ws_.max_row + 1):
            vals = row_vals(r)
            if any(str(v).strip() for v in vals):
                rows_.append(vals)
        return title_, headers_, rows_

    if request.method == 'POST':
        # ==== 手填（网页表单）优先；没填则回退到上传的 Excel ====
        import json as _mf_json
        _MF_HEADERS = ['编号', '单位工程名称', '分部工程名称', '桩号', '单元工程名称', '单元工程量',
                       '日期', '岩体地质特征', '开挖尺寸', '钻孔直径', '药卷直径',
                       '主爆孔角度（°）', '主爆孔钻孔深度（m）', '主爆孔孔数（个）', '主爆孔单孔药量（kg）',
                       '掏槽孔角度', '掏槽孔钻孔深度', '掏槽孔孔数', '掏槽孔单孔药量',
                       '辅助孔间排距', '辅助孔钻孔深度', '辅助孔孔数', '辅助孔单孔药量',
                       '周边孔间距', '周边孔钻孔深度', '周边孔孔数', '周边孔单孔药量',
                       '堵塞长度', '炮孔总数', '最大单响药量', '单位耗药量',
                       '导爆索', '数码电子雷管', '总装药量']
        _mf = {}
        for _k, _v in request.POST.items():
            if _k.startswith('mf_') and str(_v).strip():
                _mf[_k[3:]] = str(_v).strip()
        _pt_headers = ['编号', '名称', '孔径', '孔深（m）', '单孔药量（kg）', '总药量（kg）', '孔数', '药卷直径']
        _pt_rows = []
        try:
            _ptj = _mf_json.loads(request.POST.get('pt_json') or '{}')
        except Exception as _e:
            print('=== 设计批量 pt_json 解析失败:', repr(_e), flush=True)
            _ptj = {}
        if isinstance(_ptj, dict):
            _h = _ptj.get('headers') or []
            if len(_h) == 8:
                _pt_headers = [str(x) for x in _h]
            for _r in (_ptj.get('rows') or []):
                if isinstance(_r, list):
                    _rv = ['' if x is None else str(x).strip() for x in _r]
                    if any(_rv):
                        _pt_rows.append(_rv)
        if _mf or _pt_rows:
            print('=== 设计批量 手填: 数据%d项 参数表%d行' % (len(_mf), len(_pt_rows)), flush=True)
        data_files = [f for f in request.FILES.getlist('file_data')
                      if f.name.lower().endswith('.xlsx')]
        table_files = [f for f in request.FILES.getlist('file_table')
                       if f.name.lower().endswith('.xlsx')]
        tpls = [f for f in request.FILES.getlist('file')
                if f.name.lower().endswith('.docx')]
        # 兼容旧表单：xlsx 全塞在 file 里 → 第 1 个当数据、第 2 个当表格
        if not data_files:
            allx = [f for f in request.FILES.getlist('file')
                    if f.name.lower().endswith('.xlsx')]
            data_files = allx[:1]
            if not table_files:
                table_files = allx[1:2]
        if (not data_files and not _mf) or not tpls:
            return render(request, 'kztqhp.html',
                          {'error': '请在网页上填写数据面板，或上传 1 个数据 Excel(.xlsx)；并至少选 1 个 Word 模板(.docx)'})
        # 上传指纹：用于核对"这次到底用了哪份文件/哪个进程的代码"
        import hashlib as _hl
        if data_files:
            _db = data_files[0].read()
            data_files[0].seek(0)
            _tb = table_files[0].read() if table_files else b''
            if table_files:
                table_files[0].seek(0)
            print('=== 设计批量 上传: ver=%s pid=%d data=%s(%dB,md5=%s) table=%s(%dB,md5=%s) tpls=%s'
                  % (DESIGN_VER, os.getpid(), data_files[0].name, len(_db), _hl.md5(_db).hexdigest()[:10],
                     table_files[0].name if table_files else '-', len(_tb), _hl.md5(_tb).hexdigest()[:10],
                     [f.name for f in tpls]), flush=True)
        else:
            print('=== 设计批量 手填(无上传Excel): data=- tpls=%s' % [f.name for f in tpls], flush=True)
        if data_files:
            ws, ws_f = _open_xlsx_pair(data_files[0])
        else:
            ws, ws_f = None, None
        # —— 手填合并：手填优先，空项回退到上传 Excel 的最后一行 ——
        if _mf:
            _heads, _base = [], {}
            if ws is not None:
                for _c in range(1, ws.max_column + 1):
                    _h = _cell_value(ws, ws_f, 1, _c)
                    if _h is not None and str(_h).strip():
                        _heads.append(str(_h).strip())
                _lr = None
                for _r in range(2, ws.max_row + 1):
                    if any(str(_cell_value(ws, ws_f, _r, _c) or '').strip() for _c in range(1, ws.max_column + 1)):
                        _lr = _r
                if _lr:
                    for _i, _h in enumerate(_heads, 1):
                        _v = _cell_value(ws, ws_f, _lr, _i)
                        if _v is not None and str(_v).strip():
                            _base[_h] = cell_text(_v)
            for _h in _MF_HEADERS:
                if _h not in _heads:
                    _heads.append(_h)
            _wb = Workbook()
            _ws2 = _wb.active
            _ws2.title = 'Sheet1'
            for _i, _h in enumerate(_heads, 1):
                _ws2.cell(1, _i, _h)
            for _i, _h in enumerate(_heads, 1):
                _v = _mf.get(_h) or _base.get(_h) or ''
                if str(_v).strip() == '':
                    continue
                _ev = _v
                if _re.fullmatch(r'-?\d+(\.\d+)?', str(_v).strip()):
                    try:
                        _f = float(_v)
                        _ev = int(_f) if _f.is_integer() else _f
                    except Exception:
                        _ev = _v
                _ws2.cell(2, _i, _ev)
            ws, ws_f = _ws2, _ws2
            print('=== 设计批量 手填合成: %d 列(手填%d项/Excel兜底%d项)' % (len(_heads), len(_mf), len(_base)), flush=True)
        # 编号列：表头含「编号」优先，否则第3列（合同姓名位；实测该列即 45m3/100m3）
        code_col = 3
        for c in range(1, ws.max_column + 1):
            v = _cell_value(ws, ws_f, 1, c)
            if v and '编号' in str(v):
                code_col = c
                break
        # 表格 Excel：整表（含表头）插入 {{table}}
        table_title = None
        table_headers = None
        table_rows = None
        if _pt_rows:
            table_title = '爆破参数设计表'
            table_headers = _pt_headers
            table_rows = list(_pt_rows)
            # 末行自动补「合计」（除非用户自己写了合计行）
            if not any('合计' in str(c) for c in table_rows[-1]):
                _sq, _sn = 0.0, 0.0
                for _r in table_rows:
                    try:
                        _sq += float(str(_r[5]).replace(',', '')) if str(_r[5]).strip() else 0.0
                    except Exception:
                        pass
                    try:
                        _sn += float(str(_r[6]).replace(',', '')) if str(_r[6]).strip() else 0.0
                    except Exception:
                        pass
                table_rows.append(['', '合计', '', '', '',
                                   str(round(_sq, 2)), str(int(round(_sn))), ''])
            print('=== 设计批量 手填参数表: %d 行(含合计)' % len(table_rows), flush=True)
        elif table_files:
            table_title, table_headers, table_rows = read_table_xlsx(table_files[0])
        tpl_data = []
        for tf in tpls:
            tpl_data.append((tf.name, tf.read()))
        made = 0
        # v4：只取数据区最后一条非空行生成文档（其余逻辑不变）
        _last_row = None
        for _r in range(2, ws.max_row + 1):
            _rv = _cell_value(ws, ws_f, _r, code_col)
            _cv = '' if _rv is None else str(_rv).strip()
            if _cv and _cv.lower() != 'none':
                _last_row = _r
        # ---- 支洞插图准备：上传优先，否则图库默认（_last_row 已确定） ----
        import re as _zy_re
        fig_bytes = {}
        for _k in ['fig1', 'fig2', 'fig3', 'fig4', 'fig5']:
            _f = request.FILES.get('file_' + _k)
            fig_bytes[_k] = _f.read() if _f else None
        _lib = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), '设计图库')
        grade = 'Ⅲ类'
        _gcol = None
        for _c in range(1, ws.max_column + 1):
            _hv = _cell_value(ws, ws_f, 1, _c)
            if _hv and '岩体地质特征' in str(_hv):
                _gcol = _c
                break
        if _gcol and _last_row:
            _gv = str(_cell_value(ws, ws_f, _last_row, _gcol) or '')
            _gm = _zy_re.search(r'[ⅡⅢⅣⅤ]', _gv)
            if _gm:
                grade = {'Ⅱ': 'Ⅱ类', 'Ⅲ': 'Ⅲ类', 'Ⅳ': 'Ⅳ类', 'Ⅴ': 'Ⅴ类'}[_gm.group()]
        total_holes = None
        for _c in range(1, ws.max_column + 1):
            _hv = _cell_value(ws, ws_f, 1, _c)
            if _hv and '炮孔总数' in str(_hv):
                _rv = str(_cell_value(ws, ws_f, _last_row, _c) or '').strip()
                if _rv.isdigit():
                    total_holes = int(_rv)
                break
        if not total_holes:
            total_holes = {'Ⅱ类': 132, 'Ⅲ类': 110, 'Ⅳ类': 146, 'Ⅴ类': 80}[grade]
        fig_map = {}
        for _k in ['fig1', 'fig2', 'fig3', 'fig4', 'fig5']:
            if fig_bytes.get(_k):
                fig_map[_k] = io.BytesIO(fig_bytes[_k])
            else:
                _p = os.path.join(_lib, grade, _ZY_FIGNAMES[_k])
                if os.path.exists(_p):
                    fig_map[_k] = _p
                else:
                    print('=== 设计批量 无图可插:', _p, flush=True)
        print('=== 设计批量 图: grade=%s holes=%s figs=%s' % (grade, total_holes, sorted(fig_map)), flush=True)
        for row in ([_last_row] if _last_row else []):
            raw = _cell_value(ws, ws_f, row, code_col)
            code = '' if raw is None else str(raw).strip()
            if not code or code.lower() == 'none':
                continue  # 空行跳过，不出 None.docx
            for tname, tbytes in tpl_data:
                document = Document(io.BytesIO(tbytes))
                for col in range(1, ws.max_column + 1):
                    h = _cell_value(ws, ws_f, 1, col)
                    if h is None:
                        continue
                    val = _cell_value(ws, ws_f, row, col)
                    sval = cell_text(val)  # 空值不写成字面 None；日期只留纯日期
                    合同('{{%s}}' % str(h).strip(), sval, document)
                # 表格插入（模板里必须有独占一段的 {{table}}）
                if table_headers:
                    try:
                        if not replace_table_placeholder(document, table_headers, table_rows,
                                                        title=table_title or '爆破参数设计表'):
                            print('=== 设计批量 {{table}} 未命中:', code, tname, flush=True)
                    except Exception as e:
                        print('=== 设计批量 {{table}} 失败:', code, tname, repr(e), flush=True)
                # 未命中检测 -> pm2 日志
                residual = set()
                for p in document.paragraphs:
                    residual.update(_re.findall(r'\{\{[^}]+\}\}', p.text))
                for t in document.tables:
                    for r in t.rows:
                        for c in r.cells:
                            residual.update(_re.findall(r'\{\{[^}]+\}\}', c.text))
                if residual:
                    # {{取整}}：数据 Excel 没有这一列时，从「总装药量」单元格取数字四舍五入
                    if '{{取整}}' in residual:
                        total_col = None
                        for c in range(1, ws.max_column + 1):
                            hv = _cell_value(ws, ws_f, 1, c)
                            if hv and '总装药量' in str(hv):
                                total_col = c
                                break
                        if total_col:
                            raw_total = cell_text(_cell_value(ws, ws_f, row, total_col))
                            m = _re.search(r'\d+(?:\.\d+)?', raw_total)
                            if m:
                                合同('{{取整}}', str(int(round(float(m.group())))), document)
                                residual.discard('{{取整}}')
                if residual:
                    print('=== 设计批量 未命中:', code, tname, sorted(residual), flush=True)
                _insert_figs(document, fig_map, total_holes)
                # —— 封面断页：正文标题段段前分页，封面独占第一页 ——
                try:
                    _ck = ('#1施工支洞爆破作业设计书', '#1 施工支洞爆破作业设计书',
                           '#1施工支洞爆破方案作业设计书', '施工支洞爆破作业设计书')
                    for _p in document.paragraphs:
                        _pt = _p.text.strip()
                        if any(_c in _pt for _c in _ck):
                            _p.paragraph_format.page_break_before = True
                            break
                except Exception as _e:
                    print('=== 设计批量 封面断页失败:', repr(_e), flush=True)
                # —— 附表独立成页：爆破作业安全交底记录 ——
                try:
                    from docx.oxml.ns import qn as _qn
                    from lxml import etree as _et
                    _jt = None
                    _bk = list(document.element.body)
                    for _i, _el in enumerate(_bk):
                        if _el.tag.split('}')[-1] == 'p' and '爆破作业安全交底记录' in ''.join(_el.itertext()):
                            _jt = _i
                            break
                    if _jt is not None:
                        _empty = []
                        for _i in range(_jt - 1, 0, -1):
                            _el = _bk[_i]
                            if _el.tag.split('}')[-1] == 'p' and not ''.join(_el.itertext()).strip():
                                _empty.insert(0, _i)
                            else:
                                break
                        for _i in _empty:
                            _el = _bk[_i]
                            _pr = _el.find(_qn('w:pPr'))
                            if _pr is None:
                                _pr = _et.SubElement(_el, _qn('w:pPr'))
                                _el.insert(0, _pr)
                            for _sp in _pr.findall(_qn('w:spacing')):
                                _pr.remove(_sp)
                            _sp = _et.SubElement(_pr, _qn('w:spacing'))
                            _sp.set(_qn('w:before'), '0')
                            _sp.set(_qn('w:after'), '0')
                            _sp.set(_qn('w:line'), '10')
                            _sp.set(_qn('w:lineRule'), 'exact')
                            _rp = _pr.find(_qn('w:rPr'))
                            if _rp is None:
                                _rp = _et.SubElement(_pr, _qn('w:rPr'))
                            _sz = _rp.find(_qn('w:sz'))
                            if _sz is None:
                                _sz = _et.SubElement(_rp, _qn('w:sz'))
                            _sz.set(_qn('w:val'), '2')
                        for _p in document.paragraphs:
                            if _p._element is _bk[_jt]:
                                _p.paragraph_format.page_break_before = True
                                _p.paragraph_format.keep_with_next = True
                                break
                        for _el in _bk[_jt + 1:]:
                            if _el.tag.split('}')[-1] == 'tbl':
                                for _tr in _el.findall(_qn('w:tr')):
                                    _trp = _tr.find(_qn('w:trPr'))
                                    if _trp is None:
                                        _trp = _et.SubElement(_tr, _qn('w:trPr'))
                                        _tr.insert(0, _trp)
                                    if _trp.find(_qn('w:cantSplit')) is None:
                                        _et.SubElement(_trp, _qn('w:cantSplit'))
                                break
                except Exception as _e:
                    print('=== 设计批量 交底独立成页失败:', repr(_e), flush=True)
                buf = io.BytesIO()
                document.save(buf)
                stem = tname.rsplit('.', 1)[0]
                # 生成命名去掉模板名前缀「模板-」/「模板_」/「模板」
                stem_out = _re.sub(r'^模板[\-_－—\s]*', '', stem).strip() or stem
                fname = '%s_%s_%s.docx' % (code, stem_out, _time_mod.strftime('%m%d_%H%M%S'))
                models.DesignDoc.objects.create(
                    code=code, template_name=stem,
                    file=ContentFile(buf.getvalue(), name=fname))
                made += 1
        print('=== 设计批量 完成: %d 份 (编号列=%d)' % (made, code_col), flush=True)
        return redirect('/home/kztqhp/')
    return render(request, 'kztqhp.html', {'error': None})


def design_delete(request):
    rid = request.GET.get('id')
    try:
        obj = models.DesignDoc.objects.get(id=rid)
        if obj.file:
            obj.file.delete(save=False)
        obj.delete()
    except models.DesignDoc.DoesNotExist:
        pass
    return redirect('/home/kztqhp/')


def design_export(request):
    """导出全部设计方案为 ZIP（参照合同 contractlabor_export_zip）"""
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zipf:
        for obj in models.DesignDoc.objects.all():
            f = obj.file
            if f and f.storage.exists(f.name):
                base = f.name.rsplit("/", 1)[-1]
                zipf.writestr("%s/%s" % (obj.code, base), f.read())
    zip_buffer.seek(0)
    response = HttpResponse(zip_buffer, content_type="application/zip")
    response["Content-Disposition"] = 'attachment; filename="design_docs.zip"'
    return response
