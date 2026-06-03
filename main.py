#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
天天跑酷 (Daily Run) — 简化版无尽跑酷游戏
Pygame 大作业项目
=============================================================================

操作说明:
  空格 / ↑ / W  →  跳跃
  ↓ / S         →  滑铲
  ESC           →  暂停 / 返回
  Enter         →  开始 / 重新开始

项目结构:
  main.py         — 入口（本文件）
  settings.py     — 常量与颜色定义
  utils.py        — 音效生成 + 字体加载
  background.py   — 4 层视差滚动背景
  particles.py    — 粒子特效系统
  entities.py     — 玩家、障碍物、金币、道具
  game.py         — 主游戏控制器 + UI + 游戏循环

运行方式:
  python main.py
  或在 IDE 中直接运行
=============================================================================
"""

import pygame
import os
import sys


def main():
    # ── 初始化 Pygame ──────────────────────────────────────────────
    pygame.init()
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

    # ── 确保工作目录正确 ──────────────────────────────────────────
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    # ── 启动游戏 ──────────────────────────────────────────────────
    from game import Game
    game = Game()
    game.run()


if __name__ == '__main__':
    main()
