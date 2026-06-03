# -*- coding: utf-8 -*-
"""
============================================================================
音效生成 + 字体加载
============================================================================
"""

import pygame
import random
import math
import os
import array


# ============================================================================
# 音效生成（程序化合成，无需外部音频文件）
# ============================================================================

def generate_sound(frequency, duration, volume=0.3, wave='square'):
    """用数学波形生成简单音效"""
    try:
        sample_rate = 22050
        n = int(sample_rate * duration)
        buf = array.array('h', [0] * n)
        for i in range(n):
            t = float(i) / sample_rate
            if wave == 'sine':
                val = math.sin(2 * math.pi * frequency * t)
            elif wave == 'square':
                val = 1.0 if math.sin(2 * math.pi * frequency * t) >= 0 else -1.0
            elif wave == 'triangle':
                p = t * frequency
                val = 2.0 * abs(2.0 * (p - math.floor(p + 0.5))) - 1.0
            elif wave == 'sweep':
                f = frequency * (1.0 + 3.0 * (1.0 - t / duration))
                val = math.sin(2 * math.pi * f * t)
            else:
                val = random.uniform(-1, 1)
            envelope = max(0, 1.0 - t / duration)
            buf[i] = int(volume * 32767 * val * envelope)
        return pygame.mixer.Sound(buffer=buf)
    except Exception:
        return None


def generate_music():
    """生成欢快的 8 秒循环背景音乐（程序化合成）"""
    try:
        sample_rate = 22050
        duration = 8.0
        n = int(sample_rate * duration)
        buf = array.array('h', [0] * n)

        beat = 60.0 / 140.0   # BPM=140，每拍秒数

        # ── C 大调五声音阶 ──────────────────────────────
        C3, E3, G3 = 131, 165, 196
        A2, F2, G2 = 110, 87, 98
        C4, D4, E4, G4, A4 = 262, 294, 330, 392, 440
        C5 = 523

        # ── 低音线（和弦根音 C→Am→F→G，每 2 拍一个） ──
        bass = [
            (C3, 0, 2), (G2, 2, 2), (A2, 4, 2), (E3, 6, 2),
            (F2, 8, 2), (C3, 10, 2), (G2, 12, 2), (C3, 14, 2),
        ]

        # ── 主旋律（五声音阶，跳跃轻快） ─────────────────
        melody = [
            (E4, 0, 1), (G4, 1, 1), (C5, 2, 1.5), (A4, 3.5, 0.5),
            (G4, 4, 1), (E4, 5, 1), (D4, 6, 1.5), (E4, 7.5, 0.5),
            (C4, 8, 1), (D4, 9, 1), (E4, 10, 1), (G4, 11, 0.5), (E4, 11.5, 0.5),
            (D4, 12, 1), (C4, 13, 0.5), (D4, 13.5, 0.5), (E4, 14, 1.5), (G4, 15.5, 0.5),
        ]

        for i in range(n):
            t = float(i) / sample_rate
            val = 0.0

            for freq, start_beat, length_beats in bass:
                st = start_beat * beat
                et = st + length_beats * beat
                if st <= t < et:
                    lt = t - st
                    env = max(0.0, 1.0 - lt / (length_beats * beat))
                    p = lt * freq
                    tri = 2.0 * abs(2.0 * (p - math.floor(p + 0.5))) - 1.0
                    val += 0.18 * tri * env

            for freq, start_beat, length_beats in melody:
                st = start_beat * beat
                et = st + length_beats * beat
                if st <= t < et:
                    lt = t - st
                    env = max(0.0, 1.0 - lt / (length_beats * beat))
                    # 短音符用较快衰减，模拟拨弦质感
                    if length_beats <= 0.5:
                        env = max(0.0, 1.0 - lt / 0.08) * max(0.0, 1.0 - lt / (length_beats * beat))
                    val += 0.10 * math.sin(2 * math.pi * freq * lt) * env

            val = max(-0.95, min(0.95, val))
            buf[i] = int(val * 32767 * 0.38)

        return pygame.mixer.Sound(buffer=buf)
    except Exception:
        return None


def load_all_sounds():
    """加载所有游戏音效"""
    s = {}
    s['jump']        = generate_sound(350, 0.10, 0.22, 'square')
    s['slide']       = generate_sound(140, 0.07, 0.15, 'triangle')
    s['coin']        = generate_sound(880, 0.05, 0.28, 'sine')
    s['coin2']       = generate_sound(1100, 0.05, 0.25, 'sine')
    s['powerup']     = generate_sound(520, 0.14, 0.28, 'sweep')
    s['hit']         = generate_sound(60, 0.30, 0.40, 'noise')
    s['shield_hit']  = generate_sound(250, 0.15, 0.30, 'triangle')
    s['button']      = generate_sound(600, 0.06, 0.20, 'sine')
    return s


# ============================================================================
# 字体加载（直接使用字体文件路径，绕过 pygame 2.6.1 的 SysFont bug）
# ============================================================================

_CN_FONT_PATHS = [
    'C:/Windows/Fonts/msyh.ttc',     # 微软雅黑 (最佳)
    'C:/Windows/Fonts/msyhbd.ttc',   # 微软雅黑 粗体
    'C:/Windows/Fonts/simhei.ttf',   # 黑体
    'C:/Windows/Fonts/simkai.ttf',   # 楷体
    'C:/Windows/Fonts/simsun.ttc',   # 宋体
    'C:/Windows/Fonts/STKAITI.TTF',  # 华文楷体
    'C:/Windows/Fonts/Deng.ttf',     # 等线
]
_CN_FONT_PATH = None


def _find_cn_font():
    """查找系统中可用的中文字体文件"""
    global _CN_FONT_PATH
    if _CN_FONT_PATH:
        return _CN_FONT_PATH
    for fp in _CN_FONT_PATHS:
        if os.path.exists(fp):
            _CN_FONT_PATH = fp
            return fp
    return None


def get_font(size, bold=False):
    """获取字体，优先使用系统字体文件（绕过 pygame 2.6.1 SysFont bug）"""
    fp = _find_cn_font()
    if fp:
        try:
            font = pygame.font.Font(fp, size)
            font.set_bold(bold)
            return font
        except Exception:
            pass
    font = pygame.font.Font(None, size)
    font.set_bold(bold)
    return font


# 全局字体对象（由 init_fonts() 初始化）
TITLE_FONT = None
FONT_LARGE = None
FONT_MEDIUM = None
FONT_SMALL = None


def init_fonts():
    """初始化全局字体对象"""
    global TITLE_FONT, FONT_LARGE, FONT_MEDIUM, FONT_SMALL
    _find_cn_font()
    TITLE_FONT  = get_font(56, bold=True)
    FONT_LARGE  = get_font(40, bold=True)
    FONT_MEDIUM = get_font(28, bold=True)
    FONT_SMALL  = get_font(18)
