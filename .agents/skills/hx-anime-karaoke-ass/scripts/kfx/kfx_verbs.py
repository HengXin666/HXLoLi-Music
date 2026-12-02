"""kfx verbs: the verb table (design word -> function), line exits. Verb bodies live in kfx_verbs_cut / kfx_verbs_body."""
import math, random
from kfx_core import kf, ev, bgr, mix, WHITE, BLACK, hexrgb
from kfx_draw import *
from kfx_draw import _shift
from kfx_hit import *
from kfx_glyph import hp_poly
from kfx_core import Track
from kfx_verbs_cut import *
from kfx_verbs_body import *
from kfx_verbs_stage import *
from kfx_verbs_pop import POP_VERBS
from kfx_verbs_gc import GC_VERBS
from kfx_verbs_form import FORM_VERBS
from kfx_verbs_ice import ICE_VERBS
from kfx_verbs_ice_ridge import RIDGE_VERBS
from kfx_verbs_ice_glass import GLASS_VERBS
from kfx_verbs_sea import SEA_VERBS
from kfx_verbs_light import LIGHT_VERBS
from kfx_verbs_life import LIFE_VERBS
from kfx_verbs_gene import GENE_VERBS
from kfx_verbs_mvact import MVACT_VERBS
from kfx_verbs_mvcrys import MVCRYS_VERBS
from kfx_verbs_mvscene import SCENE_VERBS
from kfx_verbs_hope import HOPE_VERBS
from kfx_verbs_mvclimax import CLIMAX_VERBS
from kfx_verbs_glyphfx import GLYPHFX_VERBS
from kfx_verbs_flare import FLARE_VERBS
from kfx_verbs_wind import WIND_VERBS
from kfx_verbs_magic import MAGIC_VERBS
from kfx_verbs_magic2 import MAGIC2_VERBS
from kfx_verbs_mv import MV_VERBS
from kfx_verbs_mv2 import MV2_VERBS
from kfx_verbs_gensokyo import GENSOKYO_VERBS
from kfx_verbs_gensokyo2 import GENSOKYO2_VERBS
from kfx_verbs_ink import INK_VERBS
from kfx_verbs_mvfield import MVFIELD_VERBS
from kfx_verbs_ripple import RIPPLE_VERBS
from kfx_verbs_memory import MEMORY_VERBS
from kfx_verbs_memory2 import MEMORY2_VERBS
from kfx_verbs_memory3 import MEMORY3_VERBS
from kfx_verbs_memory4 import MEMORY4_VERBS
from kfx_verbs_memory5 import MEMORY5_VERBS
from kfx_verbs_kalei import KALEI_VERBS
from kfx_verbs_laundry import LAUNDRY_VERBS
from kfx_verbs_fizz import FIZZ_VERBS
from kfx_verbs_sagiri import SAGIRI_VERBS
from kfx_verbs_mvsync import MVSYNC_VERBS
from kfx_verbs_kachou import KACHOU_VERBS
from kfx_verbs_fuugetsu import FUUGETSU_VERBS
from kfx_verbs_eiki import EIKI_VERBS
from kfx_verbs_judge import JUDGE_VERBS
from kfx_verbs_kachou2 import KACHOU2_VERBS
from kfx_verbs_kachou3 import KACHOU3_VERBS
from kfx_verbs_kachou4 import KACHOU4_VERBS
from kfx_verbs_kachou5 import KACHOU5_VERBS
from kfx_verbs_kachou6 import KACHOU6_VERBS
from kfx_verbs_ngnl import NGNL_VERBS
from kfx_verbs_ngnl2 import NGNL2_VERBS
from kfx_verbs_ngnl3 import NGNL3_VERBS
from kfx_verbs_ngnl4 import NGNL4_VERBS
from kfx_verbs_ngnl5 import NGNL5_VERBS
from kfx_verbs_ngnl6 import NGNL6_VERBS
from kfx_verbs_ngnl7 import NGNL7_VERBS
from kfx_verbs_ngnl8 import NGNL8_VERBS
from kfx_draw import Ctx
from kfx_motif import V_burst

VERBS = {
    '斩': V_cut, '大斩': V_bigcut, '撕': V_tear, '裂': V_crack, '顿': V_jolt, '亮': V_highlight, '盖': V_cover,
    '擦': V_erase, '缚': V_bind, '抱': V_embrace, '护': V_ward, '伸': V_reach, '落': V_fall, '溢': V_overflow,
    '飘': V_drift, '照': V_glow, '余韵': V_echo, '踮': V_tiptoe, '跳': V_dance, '星': V_star,
    '推': V_shove, '拉': V_pull, '压': V_press, '弹': V_bounce, '坠': V_drop, '起': V_lift, '握': V_grip, '刺': V_pierce,
    '敲': V_knock, '吹': V_blow, '冻': V_freeze, '融': V_melt, '心跳': V_heart, '倾': V_tilt, '拂': V_sweep, '牵': V_link,
    '印': V_stamp,
    '蹦': V_hop, '拳': V_punch, '礼': V_curtsy, '碰': V_clink, '映': V_tune, '猜拳': V_janken, '齐舞': V_chorus, '迸': V_burst,
    **POP_VERBS, **GC_VERBS, **FORM_VERBS, **ICE_VERBS, **RIDGE_VERBS, **GLASS_VERBS,
    **SEA_VERBS, **LIGHT_VERBS, **LIFE_VERBS, **GENE_VERBS, **MVACT_VERBS, **MVCRYS_VERBS, **SCENE_VERBS, **HOPE_VERBS, **CLIMAX_VERBS, **GLYPHFX_VERBS, **FLARE_VERBS, **WIND_VERBS, **MAGIC_VERBS, **MAGIC2_VERBS, **MV_VERBS, **MV2_VERBS, **GENSOKYO_VERBS, **GENSOKYO2_VERBS, **INK_VERBS, **MVFIELD_VERBS, **RIPPLE_VERBS, **MEMORY_VERBS, **MEMORY2_VERBS, **MEMORY3_VERBS, **MEMORY4_VERBS, **MEMORY5_VERBS, **KALEI_VERBS, **LAUNDRY_VERBS, **FIZZ_VERBS, **SAGIRI_VERBS, **MVSYNC_VERBS, **KACHOU_VERBS, **FUUGETSU_VERBS, **EIKI_VERBS, **JUDGE_VERBS, **KACHOU2_VERBS, **KACHOU3_VERBS, **KACHOU4_VERBS, **KACHOU5_VERBS, **KACHOU6_VERBS, **NGNL_VERBS, **NGNL2_VERBS, **NGNL3_VERBS, **NGNL4_VERBS, **NGNL5_VERBS, **NGNL6_VERBS, **NGNL7_VERBS, **NGNL8_VERBS,
}
ATMOS = {'照', '星', '飘', '迸'}
WEAK = ATMOS | {'亮'}           # do not count toward the per-line minimum          # no subject: never the only thing on a line

# ---------------------------------------------------------------- exits (five)

def exit_line(line, kind, rnd):
    n = len(line.glyphs)
    for k, g in enumerate(line.glyphs):
        t0, t1 = g.t_out, g.t_end
        if kind == '升':
            g.tracks.append(kf((t0, {}), (t1, dict(dy=-26, sy=0.25, sx=-0.1, am=-1, bl=3))))
        elif kind == '沉':
            g.tracks.append(kf((t0, {}), (t1, dict(dy=22, sy=-0.35, sx=0.1, am=-1, bl=2))))
        elif kind == '散':
            ang = rnd.uniform(0, 2 * math.pi)
            g.tracks.append(kf((t0, {}), (t1, dict(dx=math.cos(ang) * 30, dy=math.sin(ang) * 18, am=-1, bl=5, sx=0.2, sy=0.2))))
        elif kind == '碎':
            if not g.pieces:
                up, lo = cut_planes(rnd.uniform(-15, 15), 0)
                g.pieces = [piece(t0, [up], [], ruby_planes=[up]), piece(t0, [lo], [])]
            for j, pc in enumerate(g.pieces):
                s = -1 if j % 2 == 0 else 1
                pc['trs'].append(kf((t0, {}), (t1, dict(dx=s * rnd.uniform(8, 18), dy=rnd.uniform(-10, 30), rz=s * rnd.uniform(6, 18)))))
            g.tracks.append(kf((t0, {}), (t1, dict(am=-1, bl=1.5))))
        elif kind == '像':                   # 皮肤 像: the glyph goes off in three steps, its rows closing to a line (a CRT off)
            d = t1 - t0
            g.tracks.append(kf((t0, {}), (t0 + d / 3 - 0.001, {}), (t0 + d / 3, dict(am=-0.35, sy=-0.45)),
                               (t0 + 2 * d / 3 - 0.001, dict(am=-0.35, sy=-0.45)), (t0 + 2 * d / 3, dict(am=-0.7, sy=-0.85, sx=0.15)),
                               (t1, dict(am=-1, sy=-0.95, sx=0.2))))
        elif kind == '化':
            g.tracks.append(kf((t0, {}), (t1, dict(sx=0.35, sy=0.35, am=-1, bl=8))))
        else:
            g.tracks.append(kf((t0, {}), (t1, dict(am=-1))))


EXITS = {'升', '沉', '散', '碎', '化', '像', '括'}   # 括 lives in kfx_bracket (entrance too)


if __name__ == '__main__':
    import sys
    if '--list' in sys.argv:
        for k, f in VERBS.items():
            print(f'{k}\t' + ' '.join((f.__doc__ or '').split()))
        print('出场\t' + ' '.join(sorted(EXITS)))
