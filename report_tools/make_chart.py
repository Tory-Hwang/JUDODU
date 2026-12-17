#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""주도주·후보 주봉 40주 패널 차트.
사용법: python3 make_chart.py <수집기준일 YYYY-MM-DD> <출력 png>
2026-12: 판정일 기준으로 통일 (패널 순서·제목의 경과 주수·세로선 = 판정일). 리포트 표의 경과와 같은 기준이다."""
import sys, json, math, datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter

font_manager.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
font_manager.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
plt.rcParams['axes.unicode_minus'] = False

COLLECT = sys.argv[1]
OUT = sys.argv[2]
STATE = sys.argv[3] if len(sys.argv) > 3 else '/home/claude/jododu/state_today.json'
d = json.load(open(STATE, encoding='utf-8'))
collect_dt = datetime.datetime.strptime(COLLECT.replace('-', ''), '%Y%m%d')


def pd(s): return datetime.datetime.strptime(s, '%Y%m%d')
def fd(s): return datetime.datetime.strptime(s.replace('-', ''), '%Y%m%d') if s else None


def jkey(s):
    return (s.get('judged_date') or '99999999', s.get('name') or '')


leaders = sorted([s for s in d['stocks'].values() if s['status'] == '주도주'], key=jkey)
cands = sorted([s for s in d['stocks'].values() if s['status'] == '후보'], key=jkey)
panels = [('L', s) for s in leaders] + [('C', s) for s in cands]
fmt = FuncFormatter(lambda x, _: f'{int(x):,}')


def cand_reason(s):
    note = s.get('watch_note') or ''
    if '준비기간' in note:
        return '준비기간 미달'
    if '산출 불가' in note:
        return '실적 자료 없음'
    return '실적 미가속'


def draw(out, cols, width, panel_h, fs):
    n = len(panels)
    rows = max(1, math.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(width, panel_h * rows + 0.9), squeeze=False)
    axes = axes.flatten()
    for ax, (kind, s) in zip(axes, panels):
        m = s['metrics']
        ser = list(reversed(m.get('series') or []))[-40:]
        xs = [pd(r['d']) for r in ser]
        ax.plot(xs, [r['c'] for r in ser], color='#9A9A9A', lw=1.0, label='종가')
        ax.plot(xs, [r['m4'] for r in ser], color='#E0322B', lw=1.8, label='4주')
        ax.plot(xs, [r['m13'] for r in ser], color='#F39C12', lw=1.6, label='13주')
        ax.plot(xs, [r['m26'] for r in ser], color='#1F6FC5', lw=1.6, label='26주')
        ax.plot(xs, [r['m52'] for r in ser], color='#6B7B8C', lw=1.5, label='52주')
        name = s['name']
        jd = fd(s.get('judged_date'))
        if kind == 'L':
            if jd and xs and jd >= xs[0]:
                ax.axvline(jd, color='#1E7A3C', ls='--', lw=1.2)
                ax.text(jd, ax.get_ylim()[0], ' 판정', color='#1E7A3C', fontsize=fs['small'], va='bottom')
            wk = (collect_dt - jd).days // 7 if jd else None
            if m.get('aligned'):
                title = f"{name} · 주도주 {wk if wk is not None else '-'}주"; col = '#1F3864'
            else:
                title = f"{name} · 정배열 이탈"; col = '#C0392B'
        else:
            if jd and xs and jd >= xs[0]:
                ax.axvline(jd, color='#7A4FA3', ls='--', lw=1.2)
                ax.text(jd, ax.get_ylim()[0], ' 판정', color='#7A4FA3', fontsize=fs['small'], va='bottom')
            title = f"{name} · 후보 ({cand_reason(s)})"; col = '#7A4FA3'
        ax.set_title(title, loc='left', fontsize=fs['title'], color=col, fontweight='bold')
        ax.yaxis.set_major_formatter(fmt)
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=fs['month']))
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%y.%m'))
        ax.tick_params(labelsize=fs['tick'])
        ax.grid(alpha=0.25)
        ax.legend(loc='upper left', fontsize=fs['legend'], ncol=5 if cols == 1 else 2, frameon=True)
    for ax in axes[n:]:
        ax.axis('off')
    head = '주도주·후보' if cands else '주도주'
    fig.suptitle(f'{head} 주봉 이동평균 (최근 40주) — 수집 {COLLECT}',
                 fontsize=fs['sup'], fontweight='bold', y=0.998)
    fig.tight_layout(rect=[0, 0, 1, 0.99])
    fig.savefig(out, dpi=fs['dpi'], facecolor='white')
    plt.close(fig)


draw(OUT, 2, 15, 3.45, dict(title=11, small=8, tick=7.5, legend=7, sup=13, dpi=110, month=1))
print('saved', OUT, 'panels:', len(panels))
