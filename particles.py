# -*- coding: utf-8 -*-
"""
============================================================================
粒子特效系统（尘土 / 火花 / 爆炸 / 收集闪光）
============================================================================
"""

import pygame
import random
import math
from collections import deque


class Particle:
    """单个粒子"""

    def __init__(self, x, y, vx, vy, color, life, size=3):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life
        self.max_life = life
        self.size = size

    def update(self):
        self.x += self.vx
        self.vy += 0.15       # 粒子重力
        self.y += self.vy
        self.life -= 1

    @property
    def alive(self):
        return self.life > 0

    @property
    def alpha(self):
        return max(0, int(255 * self.life / self.max_life))

    def draw(self, screen):
        alpha = self.alpha
        s = max(1, int(self.size * self.life / self.max_life))
        c = self.color
        surf = pygame.Surface((s * 2, s * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*c, alpha), (s, s), s)
        screen.blit(surf, (int(self.x - s), int(self.y - s)))


class ParticleSystem:
    """粒子系统管理器"""

    def __init__(self):
        self.particles = deque()

    def emit(self, x, y, count, color, spread=3, life_range=(8, 20), size=3):
        """在 (x, y) 发射一批粒子"""
        for _ in range(count):
            vx = random.uniform(-spread, spread)
            vy = random.uniform(-spread - 2, 0)
            life = random.randint(*life_range)
            self.particles.append(Particle(x, y, vx, vy, color, life, size))

    def update(self):
        for p in list(self.particles):
            p.update()
            if not p.alive:
                self.particles.remove(p)

    def draw(self, screen):
        for p in self.particles:
            p.draw(screen)

    def clear(self):
        self.particles.clear()
