# -*- coding: utf-8 -*-
"""
============================================================================
游戏实体类：玩家、障碍物、金币、道具
============================================================================
"""

import pygame
import random
import math
from settings import *


# ============================================================================
# 玩家
# ============================================================================

class Player:
    """玩家角色：奔跑、跳跃、滑铲"""

    def __init__(self):
        self.reset()

    def reset(self):
        self.x = PLAYER_X
        self.y = GROUND_Y - PLAYER_HEIGHT
        self.vy = 0.0
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        self.on_ground = True
        self.sliding = False
        self.slide_timer = 0
        self.slide_cooldown = 0
        self.anim_frame = 0
        self.anim_timer = 0
        self.facing_right = True

    def jump(self):
        if self.on_ground and not self.sliding:
            self.vy = JUMP_VELOCITY
            self.on_ground = False

    def slide(self):
        if self.on_ground and self.slide_cooldown <= 0:
            self.sliding = True
            self.slide_timer = SLIDE_DURATION
            self.slide_cooldown = SLIDE_DURATION + SLIDE_COOLDOWN

    def update(self, sounds):
        # 重力
        if not self.on_ground:
            self.vy += GRAVITY
            self.y += self.vy
            if self.y >= GROUND_Y - self.height:
                self.y = GROUND_Y - self.height
                self.vy = 0.0
                self.on_ground = True

        # 滑铲计时
        if self.sliding:
            self.slide_timer -= 1
            if self.slide_timer <= 0:
                self.sliding = False
        if self.slide_cooldown > 0:
            self.slide_cooldown -= 1

        # 动画帧
        self.anim_timer += 1
        if self.anim_timer >= 6:
            self.anim_timer = 0
            self.anim_frame = (self.anim_frame + 1) % 4

    def get_hitbox(self):
        """返回缩小后的碰撞箱（宽容判定）"""
        if self.sliding:
            h = SLIDE_HEIGHT
            return pygame.Rect(
                self.x + HITBOX_SHRINK,
                GROUND_Y - h,
                self.width - HITBOX_SHRINK * 2,
                h - 4
            )
        else:
            return pygame.Rect(
                self.x + HITBOX_SHRINK,
                self.y + 4,
                self.width - HITBOX_SHRINK * 2,
                self.height - 8
            )

    # ------------------------------------------------------------------
    # 绘制
    # ------------------------------------------------------------------
    def draw(self, screen):
        if self.sliding:
            self._draw_slide(screen)
        elif not self.on_ground:
            self._draw_jump(screen)
        else:
            self._draw_run(screen)

    def _draw_run(self, screen):
        x, y = self.x, self.y
        cx = x + self.width // 2
        bottom = y + self.height

        leg_offset = 5
        left_leg_angle = math.sin(self.anim_frame * math.pi / 2) * 0.5
        right_leg_angle = -left_leg_angle

        lx = cx - 8 + math.sin(left_leg_angle) * leg_offset
        pygame.draw.line(screen, DARK_BLUE, (cx - 8, bottom - 15), (lx, bottom), 6)
        rx = cx + 8 + math.sin(right_leg_angle) * leg_offset
        pygame.draw.line(screen, DARK_BLUE, (cx + 8, bottom - 15), (rx, bottom), 6)

        if self.anim_frame % 2 == 0:
            pygame.draw.ellipse(screen, (50, 50, 60), (lx - 8, bottom - 6, 18, 8))
            pygame.draw.ellipse(screen, (50, 50, 60), (rx - 8, bottom - 6, 18, 8))
        else:
            pygame.draw.ellipse(screen, (50, 50, 60), (lx - 8, bottom - 5, 18, 8))
            pygame.draw.ellipse(screen, (50, 50, 60), (rx - 8, bottom - 7, 18, 8))

        body_rect = pygame.Rect(cx - 14, y + 12, 28, 28)
        pygame.draw.rect(screen, BLUE, body_rect, border_radius=5)
        pygame.draw.rect(screen, DARK_BLUE, body_rect, 2, border_radius=5)
        pygame.draw.line(screen, LIGHT_BLUE, (cx - 8, y + 22), (cx + 8, y + 22), 3)

        arm_swing = math.sin(self.anim_frame * math.pi / 2) * 6
        pygame.draw.line(screen, (255, 200, 150), (cx - 14, y + 16),
                         (cx - 20 - arm_swing, y + 30), 5)
        pygame.draw.line(screen, (255, 200, 150), (cx + 14, y + 16),
                         (cx + 20 + arm_swing, y + 30), 5)

        head_y = y + 2
        pygame.draw.circle(screen, (255, 210, 160), (cx, head_y + 8), 11)
        hat_points = [(cx - 12, head_y + 5), (cx + 12, head_y + 5),
                      (cx + 10, head_y - 2), (cx - 6, head_y - 2)]
        pygame.draw.polygon(screen, RED, hat_points)
        pygame.draw.rect(screen, RED, (cx - 13, head_y + 2, 26, 5), border_radius=2)
        pygame.draw.rect(screen, DARK_RED, (cx - 15, head_y + 5, 30, 3), border_radius=1)
        eye_y = head_y + 6
        pygame.draw.circle(screen, BLACK, (cx + 3, eye_y), 2)

    def _draw_jump(self, screen):
        x, y = self.x, self.y
        cx = x + self.width // 2
        bottom = y + self.height

        pygame.draw.line(screen, DARK_BLUE, (cx - 8, bottom - 12),
                         (cx - 6, bottom - 3), 6)
        pygame.draw.line(screen, DARK_BLUE, (cx + 8, bottom - 12),
                         (cx + 4, bottom), 6)
        pygame.draw.ellipse(screen, (50, 50, 60), (cx - 10, bottom - 4, 14, 7))
        pygame.draw.ellipse(screen, (50, 50, 60), (cx, bottom - 1, 14, 7))

        body_rect = pygame.Rect(cx - 14, y + 10, 28, 28)
        pygame.draw.rect(screen, BLUE, body_rect, border_radius=5)

        pygame.draw.line(screen, (255, 200, 150), (cx - 14, y + 14),
                         (cx - 18, y - 2), 5)
        pygame.draw.line(screen, (255, 200, 150), (cx + 14, y + 14),
                         (cx + 18, y - 2), 5)

        head_y = y - 2
        pygame.draw.circle(screen, (255, 210, 160), (cx, head_y + 6), 11)
        hat_points = [(cx - 12, head_y + 3), (cx + 12, head_y + 3),
                      (cx + 10, head_y - 4), (cx - 6, head_y - 4)]
        pygame.draw.polygon(screen, RED, hat_points)
        pygame.draw.rect(screen, RED, (cx - 13, head_y + 1, 26, 5), border_radius=2)
        eye_y = head_y + 5
        pygame.draw.circle(screen, BLACK, (cx + 3, eye_y), 2)

    def _draw_slide(self, screen):
        x = self.x
        bottom = GROUND_Y

        body_rect = pygame.Rect(x + 2, bottom - 22, 44, 16)
        pygame.draw.rect(screen, BLUE, body_rect, border_radius=6)
        pygame.draw.rect(screen, DARK_BLUE, body_rect, 2, border_radius=6)
        pygame.draw.line(screen, LIGHT_BLUE, (x + 12, bottom - 16), (x + 36, bottom - 16), 2)

        pygame.draw.line(screen, (255, 200, 150), (x + 44, bottom - 16),
                         (x + 54, bottom - 14), 4)
        pygame.draw.line(screen, DARK_BLUE, (x + 4, bottom - 14),
                         (x - 6, bottom - 10), 5)
        pygame.draw.ellipse(screen, (50, 50, 60), (x - 12, bottom - 14, 14, 8))

        head_cx = x + 36
        head_cy = bottom - 28
        pygame.draw.circle(screen, (255, 210, 160), (head_cx, head_cy), 10)
        hat_rect = pygame.Rect(head_cx - 11, head_cy - 12, 22, 8)
        pygame.draw.rect(screen, RED, hat_rect, border_radius=3)
        pygame.draw.circle(screen, BLACK, (head_cx + 2, head_cy - 2), 2)


# ============================================================================
# 障碍物
# ============================================================================

class Obstacle:
    """障碍物：木箱 / 铁栏 / 路障锥 / 高木箱 / 地刺 / 飞鸟 / 窄柱"""

    TYPE_CRATE = 0
    TYPE_BARRIER = 1
    TYPE_CONE = 2
    TYPE_TALL_CRATE = 3
    TYPE_SPIKE = 4        # 地刺（低矮，需跳跃）
    TYPE_BIRD = 5         # 飞鸟（空中，需滑铲）
    TYPE_PILLAR = 6       # 窄柱（需精准跳跃）

    def __init__(self, x, obs_type=None):
        if obs_type is None:
            obs_type = random.choices(
                [self.TYPE_CRATE, self.TYPE_BARRIER, self.TYPE_CONE,
                 self.TYPE_TALL_CRATE, self.TYPE_SPIKE, self.TYPE_BIRD, self.TYPE_PILLAR],
                weights=[28, 14, 16, 12, 12, 10, 8]
            )[0]

        self.type = obs_type
        self.x = x
        self.passed = False

        if self.type == self.TYPE_CRATE:
            self.width = 40
            self.height = 56
            self.y = GROUND_Y - self.height
        elif self.type == self.TYPE_BARRIER:
            self.width = 62
            self.height = 26
            self.y = GROUND_Y - 65       # 站立的玩家会撞到，滑铲可通过
        elif self.type == self.TYPE_CONE:
            self.width = 34
            self.height = 52
            self.y = GROUND_Y - self.height
        elif self.type == self.TYPE_TALL_CRATE:
            self.width = 38
            self.height = 72
            self.y = GROUND_Y - self.height
        elif self.type == self.TYPE_SPIKE:
            self.width = 48
            self.height = 24
            self.y = GROUND_Y - self.height
        elif self.type == self.TYPE_BIRD:
            self.width = 44
            self.height = 30
            self.y = GROUND_Y - 100       # 飞行高度
            self._bird_base_y = self.y
            self._bird_phase = random.uniform(0, math.pi * 2)
        elif self.type == self.TYPE_PILLAR:
            self.width = 22
            self.height = 80
            self.y = GROUND_Y - self.height

    def get_hitbox(self):
        shrink = 5
        return pygame.Rect(
            self.x + shrink, self.y + shrink,
            self.width - shrink * 2, self.height - shrink * 2
        )

    def update(self, speed):
        self.x -= speed
        # 飞鸟上下浮动
        if self.type == self.TYPE_BIRD:
            self.y = self._bird_base_y + math.sin(
                self.x * 0.03 + self._bird_phase) * 30
        if self.x < PLAYER_X and not self.passed:
            self.passed = True
            return True
        return False

    @property
    def off_screen(self):
        return self.x < -80

    def draw(self, screen):
        if self.type == self.TYPE_CRATE:
            self._draw_crate(screen)
        elif self.type == self.TYPE_BARRIER:
            self._draw_barrier(screen)
        elif self.type == self.TYPE_CONE:
            self._draw_cone(screen)
        elif self.type == self.TYPE_TALL_CRATE:
            self._draw_tall_crate(screen)
        elif self.type == self.TYPE_SPIKE:
            self._draw_spike(screen)
        elif self.type == self.TYPE_BIRD:
            self._draw_bird(screen)
        elif self.type == self.TYPE_PILLAR:
            self._draw_pillar(screen)

    def _draw_crate(self, screen):
        x, y, w, h = int(self.x), int(self.y), self.width, self.height
        # 地面阴影
        shadow = pygame.Surface((w + 12, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 80), (0, 0, w + 12, 10))
        screen.blit(shadow, (x - 6, GROUND_Y - 6))
        # 主体
        crate_color = (195, 120, 50)
        pygame.draw.rect(screen, crate_color, (x, y, w, h), border_radius=4)
        # 亮色外框
        pygame.draw.rect(screen, (235, 170, 100), (x, y, w, h), 2, border_radius=4)
        # 木纹
        for ly in [y + h // 4, y + h // 2, y + 3 * h // 4]:
            pygame.draw.line(screen, DARK_BROWN, (x + 4, ly), (x + w - 4, ly), 1)
        # X 形绑带
        pygame.draw.line(screen, (255, 220, 180), (x + 4, y + 4), (x + w - 4, y + h - 4), 3)
        pygame.draw.line(screen, (255, 220, 180), (x + w - 4, y + 4), (x + 4, y + h - 4), 3)
        # 绑带暗边
        pygame.draw.line(screen, (160, 100, 50), (x + 4, y + 4), (x + w - 4, y + h - 4), 1)
        pygame.draw.line(screen, (160, 100, 50), (x + w - 4, y + 4), (x + 4, y + h - 4), 1)

    def _draw_barrier(self, screen):
        x, y, w, h = int(self.x), int(self.y), self.width, self.height
        # 支柱阴影
        shadow = pygame.Surface((w + 24, 14), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 80), (0, 0, w + 24, 14))
        screen.blit(shadow, (x - 12, GROUND_Y - 8))
        # 铁栏横杆
        pygame.draw.rect(screen, (170, 170, 180), (x, y, w, h), border_radius=3)
        pygame.draw.rect(screen, (230, 230, 240), (x, y, w, h), 2, border_radius=3)
        # 黄黑警示条纹
        stripe_w = 12
        for sx in range(x, x + w, stripe_w * 2):
            pygame.draw.rect(screen, (255, 240, 0), (sx, y + 3, stripe_w, h - 6))
            pygame.draw.rect(screen, (30, 30, 30), (sx + stripe_w, y + 3, stripe_w, h - 6))
        # 支柱
        pygame.draw.rect(screen, (80, 80, 90), (x - 6, y + h, w + 12, 16), border_radius=2)
        pygame.draw.rect(screen, (150, 150, 160), (x - 6, y + h, w + 12, 3))
        # 红闪灯
        flash = (math.sin(pygame.time.get_ticks() * 0.01) > 0)
        light_color = (255, 60, 60) if flash else (140, 20, 20)
        pygame.draw.circle(screen, light_color, (x + w // 2, y - 5), 6)
        pygame.draw.circle(screen, WHITE, (x + w // 2, y - 5), 6, 1)

    def _draw_cone(self, screen):
        x, y = int(self.x), int(self.y)
        # 地面阴影
        shadow = pygame.Surface((self.width + 16, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 80), (0, 0, self.width + 16, 10))
        screen.blit(shadow, (x - 8, GROUND_Y - 4))
        # 锥体
        points = [
            (x + self.width // 2, y),
            (x + 2, y + self.height),
            (x + self.width - 2, y + self.height),
        ]
        pygame.draw.polygon(screen, (255, 160, 30), points)
        pygame.draw.polygon(screen, (255, 200, 120), points, 2)
        # 白色反光条纹
        for sy in [y + 13, y + 28]:
            ratio = (sy - y) / self.height
            lx = int(x + 3 + (self.width // 2 - 3) * ratio)
            rx = int(x + self.width - 3 - (self.width // 2 - 3) * ratio)
            pygame.draw.line(screen, WHITE, (lx, sy), (rx, sy), 4)
        # 底座
        base_y = y + self.height - 5
        pygame.draw.rect(screen, (255, 140, 20), (x - 5, base_y, self.width + 10, 7), border_radius=3)
        pygame.draw.rect(screen, (200, 80, 30), (x - 5, base_y, self.width + 10, 7), 1, border_radius=3)

    def _draw_tall_crate(self, screen):
        x, y, w, h = int(self.x), int(self.y), self.width, self.height
        # 地面阴影
        shadow = pygame.Surface((w + 12, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 80), (0, 0, w + 12, 10))
        screen.blit(shadow, (x - 6, GROUND_Y - 6))
        # 两个堆叠箱子
        half_h = h // 2
        # 下箱（深色）
        pygame.draw.rect(screen, (140, 80, 30), (x, y + half_h, w, half_h + 2), border_radius=3)
        pygame.draw.rect(screen, (200, 140, 70), (x, y + half_h, w, half_h + 2), 2, border_radius=3)
        # 上箱（浅色）
        pygame.draw.rect(screen, (200, 130, 55), (x, y, w, half_h + 4), border_radius=3)
        pygame.draw.rect(screen, (245, 185, 115), (x, y, w, half_h + 4), 2, border_radius=3)
        # 竖绑带
        cx = x + w // 2
        pygame.draw.line(screen, (220, 160, 80), (cx, y + 4), (cx, y + h - 4), 3)
        pygame.draw.line(screen, (140, 90, 30), (cx, y + 4), (cx, y + h - 4), 1)
        # 横绑带
        pygame.draw.line(screen, (220, 160, 80), (x + 4, y + half_h), (x + w - 4, y + half_h), 3)
        pygame.draw.line(screen, (140, 90, 30), (x + 4, y + half_h), (x + w - 4, y + half_h), 1)

    # ------------------------------------------------------------------
    # 地刺（低矮地面陷阱，需跳跃躲避）
    # ------------------------------------------------------------------
    def _draw_spike(self, screen):
        x, y, w, h = int(self.x), int(self.y), self.width, self.height
        # 地面阴影
        shadow = pygame.Surface((w + 10, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 80), (0, 0, w + 10, 8))
        screen.blit(shadow, (x - 5, GROUND_Y - 4))
        # 底座
        base_h = 8
        base_y = GROUND_Y - base_h
        pygame.draw.rect(screen, (100, 100, 110), (x - 2, base_y, w + 4, base_h), border_radius=2)
        # 尖刺（三角形阵列）
        spike_count = 5
        spike_w = w // spike_count
        for i in range(spike_count):
            sx = x + i * spike_w
            tip_x = sx + spike_w // 2
            tip_y = base_y - h + base_h + 4
            points = [
                (sx + 2, base_y),
                (tip_x, tip_y),
                (sx + spike_w - 2, base_y),
            ]
            # 刺体
            pygame.draw.polygon(screen, (190, 190, 200), points)
            pygame.draw.polygon(screen, (140, 20, 20), points, 1)
            # 高光
            hl_x = tip_x - 1
            hl_y = tip_y + 4
            pygame.draw.line(screen, (240, 240, 250), (tip_x, tip_y + 2), (tip_x, base_y), 1)

    # ------------------------------------------------------------------
    # 飞鸟（空中浮动障碍，需滑铲躲避）
    # ------------------------------------------------------------------
    def _draw_bird(self, screen):
        x, y, w, h = int(self.x), int(self.y), self.width, self.height
        cy = y + h // 2
        # 身体
        body_color = (60, 55, 50)
        body_rect = pygame.Rect(x + 8, cy - 6, w - 16, 12)
        pygame.draw.ellipse(screen, body_color, body_rect)
        pygame.draw.ellipse(screen, (100, 95, 90), body_rect, 2)
        # 翅膀（拍动动画）
        wing_phase = math.sin(self.x * 0.08 + self._bird_phase)
        wing_tip_y = cy - 14 - int(wing_phase * 10)
        # 左翅
        pygame.draw.polygon(screen, body_color, [
            (x + 10, cy - 2), (x - 2, wing_tip_y), (x + 16, cy - 4)
        ])
        # 右翅
        pygame.draw.polygon(screen, body_color, [
            (x + w - 10, cy - 2), (x + w + 2, wing_tip_y), (x + w - 16, cy - 4)
        ])
        # 头部
        head_x = x + w - 10
        head_y = cy - 4
        pygame.draw.circle(screen, (50, 45, 40), (head_x, head_y), 7)
        # 眼睛
        eye_white = pygame.Rect(head_x + 2, head_y - 3, 4, 3)
        pygame.draw.ellipse(screen, WHITE, eye_white)
        pygame.draw.circle(screen, BLACK, (head_x + 4, head_y - 2), 1)
        # 喙
        beak_x = head_x + 6
        pygame.draw.polygon(screen, (255, 180, 50), [
            (beak_x, head_y), (beak_x + 6, head_y + 1), (beak_x, head_y + 3)
        ])
        # 尾羽
        tail_x = x + 6
        pygame.draw.polygon(screen, body_color, [
            (tail_x, cy - 1), (x - 4, cy - 8), (x - 2, cy + 4), (tail_x, cy + 3)
        ])

    # ------------------------------------------------------------------
    # 窄柱（需精准跳跃躲避的高瘦石柱）
    # ------------------------------------------------------------------
    def _draw_pillar(self, screen):
        x, y, w, h = int(self.x), int(self.y), self.width, self.height
        # 地面阴影
        shadow = pygame.Surface((w + 16, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 80), (0, 0, w + 16, 10))
        screen.blit(shadow, (x - 8, GROUND_Y - 6))
        # 底座
        base_w = w + 10
        base_h = 10
        pygame.draw.rect(screen, (130, 130, 140),
                         (x - 5, GROUND_Y - base_h, base_w, base_h), border_radius=3)
        pygame.draw.rect(screen, (180, 180, 190),
                         (x - 5, GROUND_Y - base_h, base_w, 3), border_radius=2)
        # 柱身
        pillar_color = (170, 165, 160)
        pygame.draw.rect(screen, pillar_color, (x, y, w, h), border_radius=2)
        # 亮面（左侧）
        pygame.draw.rect(screen, (210, 205, 200), (x, y, w // 3, h), border_radius=2)
        # 暗面（右侧）
        pygame.draw.rect(screen, (130, 125, 120), (x + w * 2 // 3, y, w // 3, h), border_radius=2)
        # 轮廓
        pygame.draw.rect(screen, (90, 85, 80), (x, y, w, h), 2, border_radius=2)
        # 顶部球
        top_r = w // 2 + 2
        pygame.draw.circle(screen, (200, 195, 190), (x + w // 2, y), top_r)
        pygame.draw.circle(screen, (90, 85, 80), (x + w // 2, y), top_r, 2)
        # 高光点
        pygame.draw.circle(screen, WHITE, (x + w // 2 - 3, y - 2), 3)


# ============================================================================
# 金币
# ============================================================================

class Coin:
    """可收集的金币"""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = COIN_RADIUS
        self.collected = False
        self.bob_offset = random.uniform(0, math.pi * 2)

    def update(self, speed):
        self.x -= speed

    @property
    def off_screen(self):
        return self.x < -30

    def get_hitbox(self):
        return pygame.Rect(
            self.x - self.radius, self.y - self.radius,
            self.radius * 2, self.radius * 2
        )

    def draw(self, screen, frame_count):
        bob = math.sin(frame_count * 0.08 + self.bob_offset) * 4
        cy = int(self.y + bob)

        shrink = abs(math.cos(frame_count * 0.06 + self.bob_offset))
        rx = max(4, int(self.radius * shrink))

        glow_surf = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (255, 220, 50, 60),
                           (self.radius * 2, self.radius * 2), self.radius + 3)
        screen.blit(glow_surf, (self.x - self.radius * 2, cy - self.radius * 2))

        if rx > 2:
            coin_rect = pygame.Rect(self.x - rx, cy - self.radius, rx * 2, self.radius * 2)
            pygame.draw.ellipse(screen, GOLD, coin_rect)
            pygame.draw.ellipse(screen, DARK_GOLD, coin_rect, 2)
            if rx > self.radius // 2:
                font = pygame.font.Font(None, self.radius + 4)
                text = font.render('$', True, DARK_GOLD)
                text_rect = text.get_rect(center=(self.x, cy))
                screen.blit(text, text_rect)

        hl_x = self.x - self.radius // 3
        hl_y = cy - self.radius // 3
        pygame.draw.circle(screen, (255, 255, 200), (int(hl_x), int(hl_y)), self.radius // 4)


# ============================================================================
# 道具
# ============================================================================

class PowerUp:
    """可拾取的道具：磁铁 / 护盾 / 双倍分数"""

    TYPE_MAGNET = 0
    TYPE_SHIELD = 1
    TYPE_MULTIPLIER = 2

    TYPE_INFO = {
        TYPE_MAGNET:     ('M', BLUE, '磁铁'),
        TYPE_SHIELD:     ('S', GREEN, '护盾'),
        TYPE_MULTIPLIER: ('2x', GOLD, '双倍分数'),
    }

    def __init__(self, x, y, pu_type=None):
        if pu_type is None:
            pu_type = random.choice(list(self.TYPE_INFO.keys()))
        self.type = pu_type
        self.x = x
        self.y = y
        self.radius = POWERUP_SIZE // 2
        self.collected = False

    def update(self, speed):
        self.x -= speed

    @property
    def off_screen(self):
        return self.x < -40

    def get_hitbox(self):
        return pygame.Rect(
            self.x - self.radius, self.y - self.radius,
            self.radius * 2, self.radius * 2
        )

    def draw(self, screen, frame_count):
        letter, color, _ = self.TYPE_INFO[self.type]

        bob = math.sin(frame_count * 0.06) * 6
        cy = int(self.y + bob)
        r = self.radius
        cx = int(self.x)

        # ── 脉冲外环 ──────────────────────────────────────────
        pulse = 1.0 + 0.2 * math.sin(frame_count * 0.08)
        pulse_r = int((r + 8) * pulse)
        ring_surf = pygame.Surface((pulse_r * 2 + 4, pulse_r * 2 + 4), pygame.SRCALPHA)
        ring_alpha = 80 + int(40 * math.sin(frame_count * 0.1))
        pygame.draw.circle(ring_surf, (*color, ring_alpha),
                           (pulse_r + 2, pulse_r + 2), pulse_r, 3)
        screen.blit(ring_surf, (cx - pulse_r - 2, cy - pulse_r - 2))

        # ── 外层光晕 ──────────────────────────────────────────
        glow_surf = pygame.Surface((r * 6, r * 6), pygame.SRCALPHA)
        for i in range(3):
            alpha = 35 - i * 10
            pygame.draw.circle(glow_surf, (*color, alpha),
                               (r * 3, r * 3), r + 4 + i * 4)
        screen.blit(glow_surf, (cx - r * 3, cy - r * 3))

        # ── 主体圆球 ──────────────────────────────────────────
        # 暗色底
        dark_color = (max(0, color[0] - 60), max(0, color[1] - 60), max(0, color[2] - 60))
        pygame.draw.circle(screen, dark_color, (cx, cy), r + 1)
        # 主体
        pygame.draw.circle(screen, color, (cx, cy), r)
        # 亮色高光
        highlight_color = (min(255, color[0] + 100), min(255, color[1] + 100), min(255, color[2] + 100))
        pygame.draw.circle(screen, highlight_color, (cx - r // 3, cy - r // 3), r // 2)
        # 白色边框
        pygame.draw.circle(screen, WHITE, (cx, cy), r, 3)

        # ── 字母 ──────────────────────────────────────────────
        font = pygame.font.Font(None, r + 10)
        letter_surf = font.render(letter, True, WHITE)
        # 字母阴影
        shadow_surf = font.render(letter, True, (0, 0, 0))
        lr_shadow = shadow_surf.get_rect(center=(cx + 1, cy + 2))
        screen.blit(shadow_surf, lr_shadow)
        lr = letter_surf.get_rect(center=(cx, cy))
        screen.blit(letter_surf, lr)

        # ── 旋转光点 ──────────────────────────────────────────
        angle = frame_count * 0.07
        for i in range(4):
            ax = cx + math.cos(angle + i * math.pi / 2) * (r + 5)
            ay = cy + math.sin(angle + i * math.pi / 2) * (r + 5)
            dot_alpha = 180 + int(75 * math.sin(frame_count * 0.12 + i))
            dot_surf = pygame.Surface((7, 7), pygame.SRCALPHA)
            pygame.draw.circle(dot_surf, (255, 255, 255, min(255, dot_alpha)), (3, 3), 3)
            screen.blit(dot_surf, (int(ax) - 3, int(ay) - 3))


# ============================================================================
# 金币排列生成
# ============================================================================

def generate_coin_pattern(start_x):
    """在 start_x 处生成一组金币，返回 Coin 列表"""
    pattern = random.choice(['line', 'arc', 'v_shape', 'double_line', 'scatter'])
    coins = []

    if pattern == 'line':
        count = random.randint(4, 8)
        base_y = random.randint(GROUND_Y - 140, GROUND_Y - 50)
        for i in range(count):
            coins.append(Coin(start_x + i * 35, base_y))

    elif pattern == 'arc':
        count = random.randint(5, 9)
        cx = start_x + count * 20
        base_y = GROUND_Y - random.randint(100, 160)
        for i in range(count):
            dx = (i - count / 2) * 30
            dy = -abs(dx) * 0.5 - 20
            coins.append(Coin(cx + dx, base_y + dy))

    elif pattern == 'v_shape':
        count = random.randint(6, 10)
        cx = start_x + count * 18
        apex_y = GROUND_Y - random.randint(120, 170)
        for i in range(count):
            dx = (i - count / 2) * 25
            dy = abs(dx) * 0.6
            coins.append(Coin(cx + dx, apex_y + dy))

    elif pattern == 'double_line':
        count = random.randint(4, 7)
        for row, y_off in [(0, 0), (1, -45)]:
            base_y = GROUND_Y - random.randint(70, 130) + y_off
            for i in range(count):
                coins.append(Coin(start_x + i * 32, base_y))

    else:  # scatter
        count = random.randint(3, 7)
        for _ in range(count):
            cx = start_x + random.randint(0, 120)
            cy = random.randint(GROUND_Y - 160, GROUND_Y - 40)
            coins.append(Coin(cx, cy))

    return coins
