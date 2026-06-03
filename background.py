# -*- coding: utf-8 -*-
"""
============================================================================
4 层视差滚动背景系统（天空 / 山脉 / 城市建筑 / 路面）
============================================================================
"""

import pygame
import random
from settings import *


class Background:
    """管理所有背景层次，渲染视差滚动效果"""

    def __init__(self):
        self.create_sky()
        self.create_mountains()
        self.create_buildings()
        self.create_ground()

        self.offset_mountain_far = 0.0
        self.offset_mountain_mid = 0.0
        self.offset_buildings = 0.0
        self.offset_ground = 0.0

    # ------------------------------------------------------------------
    # 天空
    # ------------------------------------------------------------------
    def create_sky(self):
        self.sky = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * ratio)
            g = int(SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * ratio)
            b = int(SKY_TOP[2] + (SKY_BOTTOM[2] - SKY_TOP[2]) * ratio)
            pygame.draw.line(self.sky, (r, g, b), (0, y), (SCREEN_WIDTH, y))

        for _ in range(8):
            cx = random.randint(50, SCREEN_WIDTH - 50)
            cy = random.randint(30, 180)
            cloud_color = (255, 255, 255, 180)
            radius = random.randint(25, 55)
            for dx, dy, r in [
                (0, 0, radius),
                (int(radius * 0.7), -int(radius * 0.3), int(radius * 0.6)),
                (-int(radius * 0.7), int(radius * 0.1), int(radius * 0.55)),
                (int(radius * 0.3), -int(radius * 0.5), int(radius * 0.5)),
            ]:
                pygame.draw.circle(self.sky, cloud_color[:3],
                                   (cx + dx, cy + dy), r)
                pygame.draw.circle(self.sky, (245, 245, 250),
                                   (cx + dx, cy + dy), r, 1)

    # ------------------------------------------------------------------
    # 山脉（远山 + 近山）
    # ------------------------------------------------------------------
    def create_mountains(self):
        w = SCREEN_WIDTH + 400
        h = 160

        # 远山（浅色，较高）
        self.mountain_far = pygame.Surface((w, h), pygame.SRCALPHA)
        points_far = [(0, h)]
        x = 0
        while x < w:
            peak_h = random.randint(60, 130)
            width = random.randint(140, 280)
            points_far.append((x + width // 2, h - peak_h))
            points_far.append((x + width, h))
            x += width
        if len(points_far) >= 3:
            pygame.draw.polygon(self.mountain_far, MOUNTAIN_FAR, points_far)
        bright_points = [(p[0] + 2, p[1] + 2) for p in points_far]
        pygame.draw.polygon(self.mountain_far,
                            (MOUNTAIN_FAR[0] + 20, MOUNTAIN_FAR[1] + 20, MOUNTAIN_FAR[2] + 20),
                            bright_points)

        # 近山（深色，较矮）
        self.mountain_near = pygame.Surface((w, h), pygame.SRCALPHA)
        points_near = [(0, h)]
        x = 0
        while x < w:
            peak_h = random.randint(30, 80)
            width = random.randint(100, 200)
            points_near.append((x + width // 2, h - peak_h))
            points_near.append((x + width, h))
            x += width
        if len(points_near) >= 3:
            pygame.draw.polygon(self.mountain_near, MOUNTAIN_NEAR, points_near)

        self.mountain_h = h

    # ------------------------------------------------------------------
    # 城市建筑
    # ------------------------------------------------------------------
    def create_buildings(self):
        w = SCREEN_WIDTH + 600
        h = 180
        self.buildings = pygame.Surface((w, h), pygame.SRCALPHA)

        x = 0
        while x < w:
            bw = random.randint(55, 110)
            bh = random.randint(70, 170)
            color = random.choice(BUILDING_COLORS)

            pygame.draw.rect(self.buildings, color, (x, h - bh, bw, bh))
            pygame.draw.rect(self.buildings, (25, 25, 35), (x, h - bh, bw, bh), 2)
            # 顶部反光边
            pygame.draw.rect(self.buildings, (color[0] + 15, color[1] + 15, color[2] + 20),
                             (x - 2, h - bh, bw + 4, 4))
            # 不再画窗户，保持建筑为纯剪影，确保前景障碍物清晰可见

            gap = random.randint(8, 30)
            x += bw + gap

        self.building_h = h

    # ------------------------------------------------------------------
    # 地面与路面
    # ------------------------------------------------------------------
    def create_ground(self):
        w = SCREEN_WIDTH + 200
        h = SCREEN_HEIGHT - GROUND_Y + 20
        self.ground = pygame.Surface((w, h))

        pygame.draw.rect(self.ground, DIRT_COLOR, (0, 0, w, h))
        road_top = 15
        road_bottom = h - 30
        pygame.draw.rect(self.ground, ROAD_COLOR, (0, road_top, w, road_bottom - road_top))
        pygame.draw.rect(self.ground, SIDEWALK_COLOR, (0, road_top - 3, w, 6))
        pygame.draw.rect(self.ground, SIDEWALK_COLOR, (0, road_bottom - 3, w, 6))

        dash_length = 40
        gap_length = 30
        for dx in range(0, w, dash_length + gap_length):
            pygame.draw.rect(self.ground, ROAD_LINE,
                             (dx, (road_top + road_bottom) // 2 - 1,
                              dash_length, 3))
        grass_h = 4
        pygame.draw.rect(self.ground, GRASS_COLOR, (0, road_top - 6, w, grass_h))
        for _ in range(30):
            sx = random.randint(0, w)
            sy = random.randint(road_bottom + 5, h - 2)
            pygame.draw.circle(self.ground, (120, 80, 40), (sx, sy), random.randint(2, 5))

        self.ground_h = h

    # ------------------------------------------------------------------
    # 滚动更新与绘制
    # ------------------------------------------------------------------
    def update(self, speed):
        self.offset_mountain_far = (self.offset_mountain_far + speed * 0.15) % (SCREEN_WIDTH + 400)
        self.offset_mountain_mid = (self.offset_mountain_mid + speed * 0.35) % (SCREEN_WIDTH + 400)
        self.offset_buildings = (self.offset_buildings + speed * 0.6) % (SCREEN_WIDTH + 600)
        self.offset_ground = (self.offset_ground + speed) % (SCREEN_WIDTH + 200)

    def draw(self, screen):
        # 1. 天空（静态）
        screen.blit(self.sky, (0, 0))

        # 2. 远山（视差 0.15x）
        w = SCREEN_WIDTH + 400
        ox = -int(self.offset_mountain_far)
        screen.blit(self.mountain_far, (ox, GROUND_Y - self.mountain_h))
        screen.blit(self.mountain_far, (ox + w, GROUND_Y - self.mountain_h))

        # 3. 近山（视差 0.35x）
        ox = -int(self.offset_mountain_mid)
        screen.blit(self.mountain_near, (ox, GROUND_Y - self.mountain_h))
        screen.blit(self.mountain_near, (ox + w, GROUND_Y - self.mountain_h))

        # 4. 城市建筑（视差 0.6x）
        bw = SCREEN_WIDTH + 600
        ox = -int(self.offset_buildings)
        screen.blit(self.buildings, (ox, GROUND_Y - self.building_h))
        screen.blit(self.buildings, (ox + bw, GROUND_Y - self.building_h))

        # 5. 地面（全速滚动）
        gw = SCREEN_WIDTH + 200
        ox = -int(self.offset_ground)
        screen.blit(self.ground, (ox, GROUND_Y))
        screen.blit(self.ground, (ox + gw, GROUND_Y))
