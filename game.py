# -*- coding: utf-8 -*-
"""
============================================================================
主游戏控制器：游戏循环 / 事件处理 / 碰撞检测 / UI 渲染
============================================================================
"""

import pygame
import random
import math
import sys
import os
import json

from settings import *
import utils
from utils import init_fonts, load_all_sounds
from utils import generate_music
from background import Background
from particles import ParticleSystem
from entities import Player, Obstacle, Coin, PowerUp, generate_coin_pattern


class Game:
    """游戏主控制器"""

    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("天天跑酷 - Daily Run")
        try:
            icon = pygame.Surface((32, 32))
            icon.fill((255, 200, 0))
            pygame.draw.circle(icon, (255, 100, 0), (16, 16), 14)
            pygame.display.set_icon(icon)
        except Exception:
            pass

        self.clock = pygame.time.Clock()
        self.running = True

        init_fonts()
        self.sounds = load_all_sounds()

        # ── 背景音乐（独立声道，低音量循环） ────────────────────
        self.music_sound = generate_music()
        self.music_channel = None
        if self.music_sound:
            self.music_channel = pygame.mixer.Channel(0)
            self.music_channel.set_volume(0.28)
            self.music_channel.play(self.music_sound, loops=-1)

        self.background = Background()
        self.player = Player()
        self.particles = ParticleSystem()

        self.high_score = self._load_highscore()
        self.difficulty = 'normal'  # 默认中等难度
        self.reset_game()

    # ==================================================================
    # 状态重置
    # ==================================================================
    def reset_game(self):
        self.state = STATE_START
        self.score = 0
        self.coins_collected = 0
        self.distance = 0
        # 保留难度选择，不重置 self.difficulty
        self.speed = BASE_SPEED
        self.obstacles = []
        self.coins = []
        self.powerups = []
        self.spawn_timer = random.randint(BASE_SPAWN_MIN, BASE_SPAWN_MAX)
        self.frame_count = 0
        self.screen_shake = 0
        self.flash_alpha = 0

        self.magnet_active = False
        self.magnet_timer = 0
        self.shield_active = False
        self.shield_timer = 0
        self.multiplier_active = False
        self.multiplier_timer = 0

        self.player.reset()
        self.particles.clear()

    def start_game(self):
        self.state = STATE_PLAYING
        self.score = 0
        self.coins_collected = 0
        self.distance = 0

        # 应用难度预设
        preset = DIFFICULTY_PRESETS[self.difficulty]
        self.base_speed = preset['base_speed']
        self.max_speed = preset['max_speed']
        self.speed_increment = preset['speed_increment']
        self.spawn_min = preset['spawn_min']
        self.spawn_max = preset['spawn_max']
        self.min_interval = preset['min_interval']
        self.speed = self.base_speed

        self.obstacles.clear()
        self.coins.clear()
        self.powerups.clear()
        self.spawn_timer = random.randint(int(self.spawn_min * 0.9), self.spawn_max)
        self.frame_count = 0
        self.screen_shake = 0
        self.flash_alpha = 0
        self.magnet_active = False
        self.magnet_timer = 0
        self.shield_active = False
        self.shield_timer = 0
        self.multiplier_active = False
        self.multiplier_timer = 0
        self.player.reset()
        self.particles.clear()
        self.play_sound('button')

    # ==================================================================
    # 最高分持久化
    # ==================================================================
    def _load_highscore(self):
        try:
            with open(HIGHSCORE_FILE, 'r') as f:
                return json.load(f).get('high_score', 0)
        except (FileNotFoundError, json.JSONDecodeError):
            return 0

    def _save_highscore(self):
        try:
            with open(HIGHSCORE_FILE, 'w') as f:
                json.dump({'high_score': self.high_score}, f)
        except Exception:
            pass

    # ==================================================================
    # 音效
    # ==================================================================
    def play_sound(self, name):
        s = self.sounds.get(name)
        if s:
            s.play()

    # ==================================================================
    # 事件处理
    # ==================================================================
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == STATE_PLAYING:
                        self.state = STATE_PAUSED
                        if self.music_channel:
                            self.music_channel.pause()
                    elif self.state == STATE_PAUSED:
                        self.state = STATE_PLAYING
                        if self.music_channel:
                            self.music_channel.unpause()

                elif event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    if self.state == STATE_START:
                        self.start_game()
                    elif self.state == STATE_PLAYING:
                        if self.player.on_ground and not self.player.sliding:
                            self.player.jump()
                            self.play_sound('jump')
                    elif self.state == STATE_DEAD:
                        self.reset_game()

                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    if self.state == STATE_PLAYING:
                        if self.player.on_ground and self.player.slide_cooldown <= 0:
                            self.player.slide()
                            self.play_sound('slide')

                elif event.key in (pygame.K_RETURN,):
                    if self.state == STATE_START:
                        self.start_game()
                    elif self.state == STATE_DEAD:
                        self.reset_game()

                # ── 难度选择（仅开始界面）──────────────────────
                elif self.state == STATE_START and event.key == pygame.K_1:
                    self.difficulty = 'easy'
                    self.play_sound('button')
                elif self.state == STATE_START and event.key == pygame.K_2:
                    self.difficulty = 'normal'
                    self.play_sound('button')
                elif self.state == STATE_START and event.key == pygame.K_3:
                    self.difficulty = 'hard'
                    self.play_sound('button')

    # ==================================================================
    # 主更新逻辑
    # ==================================================================
    def update(self):
        if self.state != STATE_PLAYING:
            return

        self.frame_count += 1
        self.distance += 1
        self.speed = min(self.max_speed, self.base_speed + self.frame_count * self.speed_increment)

        # 更新玩家
        self.player.update(self.sounds)

        # 跑步尘土
        if self.player.on_ground and not self.player.sliding and self.frame_count % 3 == 0:
            self.particles.emit(
                self.player.x + self.player.width // 2, GROUND_Y,
                1, DIRT_COLOR, spread=1.5, life_range=(4, 10), size=2
            )

        # 滑铲火花
        if self.player.sliding and self.frame_count % 2 == 0:
            self.particles.emit(
                self.player.x + 60, GROUND_Y - 4,
                1, (255, 255, 200), spread=1, life_range=(2, 6), size=2
            )

        # 生成障碍物
        spawn_min = max(self.min_interval, int(self.spawn_min - self.speed * 2.5))
        spawn_max = max(spawn_min + 15, int(self.spawn_max - self.speed * 2.5))
        self.spawn_timer -= 1
        if self.spawn_timer <= 0:
            self._spawn_obstacle()
            self.spawn_timer = random.randint(spawn_min, spawn_max)

        # 更新障碍物
        for obs in self.obstacles[:]:
            if obs.update(self.speed):
                self.score += 10
            if obs.off_screen:
                self.obstacles.remove(obs)

        # 更新金币
        for coin in self.coins[:]:
            coin.update(self.speed)
            if self.magnet_active:
                dx = self.player.x + PLAYER_WIDTH // 2 - coin.x
                dy = self.player.y + PLAYER_HEIGHT // 2 - coin.y
                dist = math.hypot(dx, dy)
                if dist < MAGNET_RADIUS and dist > 1:
                    coin.x += dx / dist * 6
                    coin.y += dy / dist * 6
            if coin.off_screen:
                self.coins.remove(coin)

        # 更新道具
        for pu in self.powerups[:]:
            pu.update(self.speed)
            if pu.off_screen:
                self.powerups.remove(pu)

        # 碰撞检测
        self._check_collisions()

        # 道具计时器
        self._update_powerup_timers()

        # 距离分
        if self.frame_count % 6 == 0:
            self.score += 1

        # 粒子
        self.particles.update()

        # 特效衰减
        if self.screen_shake > 0:
            self.screen_shake = max(0, self.screen_shake - 0.5)
        if self.flash_alpha > 0:
            self.flash_alpha = max(0, self.flash_alpha - 3)

    # ------------------------------------------------------------------
    # 生成
    # ------------------------------------------------------------------
    def _spawn_obstacle(self):
        spawn_x = SCREEN_WIDTH + random.randint(20, 120)
        if self.obstacles:
            last_obs = self.obstacles[-1]
            min_gap = int(180 + self.speed * 8)
            if spawn_x - last_obs.x < min_gap:
                spawn_x = last_obs.x + min_gap + random.randint(0, 60)

        self.obstacles.append(Obstacle(spawn_x))

        if random.random() < COIN_SPAWN_CHANCE:
            coin_start = spawn_x + random.randint(20, 80)
            self.coins.extend(generate_coin_pattern(coin_start))

        if random.random() < POWERUP_CHANCE:
            pu_x = spawn_x + random.randint(40, 100)
            pu_y = GROUND_Y - random.randint(60, 150)
            self.powerups.append(PowerUp(pu_x, pu_y))

    # ------------------------------------------------------------------
    # 碰撞检测
    # ------------------------------------------------------------------
    def _check_collisions(self):
        player_hitbox = self.player.get_hitbox()

        # 障碍物
        for obs in self.obstacles:
            if player_hitbox.colliderect(obs.get_hitbox()):
                if self.shield_active:
                    self.shield_active = False
                    self.shield_timer = 0
                    self.obstacles.remove(obs)
                    self.play_sound('shield_hit')
                    self.particles.emit(
                        obs.x + obs.width // 2, obs.y + obs.height // 2,
                        20, GREEN, spread=5, life_range=(10, 25), size=4
                    )
                    self.screen_shake = 8
                else:
                    self._die()
                    return

        # 金币
        for coin in self.coins[:]:
            if player_hitbox.colliderect(coin.get_hitbox()):
                coin.collected = True
                self.coins.remove(coin)
                bonus = COIN_VALUE * (2 if self.multiplier_active else 1)
                self.score += bonus
                self.coins_collected += 1
                self.play_sound('coin' if random.random() < 0.5 else 'coin2')
                self.particles.emit(
                    coin.x, coin.y, 8, GOLD, spread=3, life_range=(6, 15), size=3
                )

        # 道具
        for pu in self.powerups[:]:
            if player_hitbox.colliderect(pu.get_hitbox()):
                pu.collected = True
                self.powerups.remove(pu)
                self._activate_powerup(pu.type)
                self.play_sound('powerup')

    # ------------------------------------------------------------------
    # 道具激活
    # ------------------------------------------------------------------
    def _activate_powerup(self, pu_type):
        if pu_type == PowerUp.TYPE_MAGNET:
            self.magnet_active = True
            self.magnet_timer = SHIELD_DURATION
            self.particles.emit(
                self.player.x + PLAYER_WIDTH // 2,
                self.player.y + PLAYER_HEIGHT // 2,
                15, BLUE, spread=4, life_range=(10, 20), size=4
            )
        elif pu_type == PowerUp.TYPE_SHIELD:
            self.shield_active = True
            self.shield_timer = SHIELD_DURATION
            self.particles.emit(
                self.player.x + PLAYER_WIDTH // 2,
                self.player.y + PLAYER_HEIGHT // 2,
                15, GREEN, spread=4, life_range=(10, 20), size=4
            )
        elif pu_type == PowerUp.TYPE_MULTIPLIER:
            self.multiplier_active = True
            self.multiplier_timer = MULTIPLIER_DURATION
            self.particles.emit(
                self.player.x + PLAYER_WIDTH // 2,
                self.player.y + PLAYER_HEIGHT // 2,
                15, GOLD, spread=4, life_range=(10, 20), size=4
            )

    def _update_powerup_timers(self):
        if self.magnet_active:
            self.magnet_timer -= 1
            if self.magnet_timer <= 0:
                self.magnet_active = False
        if self.shield_active:
            self.shield_timer -= 1
            if self.shield_timer <= 0:
                self.shield_active = False
        if self.multiplier_active:
            self.multiplier_timer -= 1
            if self.multiplier_timer <= 0:
                self.multiplier_active = False

    # ------------------------------------------------------------------
    # 死亡
    # ------------------------------------------------------------------
    def _die(self):
        self.state = STATE_DEAD
        self.play_sound('hit')
        self.screen_shake = 15
        self.flash_alpha = 100

        self.particles.emit(
            self.player.x + PLAYER_WIDTH // 2,
            self.player.y + PLAYER_HEIGHT // 2,
            40, RED, spread=7, life_range=(12, 35), size=5
        )
        self.particles.emit(
            self.player.x + PLAYER_WIDTH // 2,
            self.player.y + PLAYER_HEIGHT // 2,
            20, ORANGE, spread=5, life_range=(8, 25), size=3
        )

        if self.score > self.high_score:
            self.high_score = self.score
            self._save_highscore()

    # ==================================================================
    # 主绘制调度
    # ==================================================================
    def draw(self):
        if self.state == STATE_START:
            self._draw_start_screen()
        elif self.state == STATE_PLAYING:
            self._draw_game()
        elif self.state == STATE_PAUSED:
            self._draw_game()
            self._draw_pause_overlay()
        elif self.state == STATE_DEAD:
            self._draw_game()
            self.particles.update()
            self._draw_game_over()

        pygame.display.flip()

    # ==================================================================
    # 游戏画面
    # ==================================================================
    def _draw_game(self):
        screen = self.screen

        shake_x = random.randint(-int(self.screen_shake), int(self.screen_shake))
        shake_y = random.randint(-int(self.screen_shake), int(self.screen_shake))

        game_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

        # 背景
        self.background.update(self.speed)
        self.background.draw(game_surf)

        # 道具 / 金币 / 障碍物
        for pu in self.powerups:
            pu.draw(game_surf, self.frame_count)
        for coin in self.coins:
            coin.draw(game_surf, self.frame_count)
        for obs in self.obstacles:
            obs.draw(game_surf)

        # 玩家
        self.player.draw(game_surf)

        # 护盾光环
        if self.shield_active:
            cx = self.player.x + PLAYER_WIDTH // 2
            cy = self.player.y + PLAYER_HEIGHT // 2
            r = max(PLAYER_WIDTH, PLAYER_HEIGHT) // 2 + 8
            pulse = math.sin(self.frame_count * 0.15) * 3
            s = pygame.Surface((r * 2 + 20, r * 2 + 20), pygame.SRCALPHA)
            alpha = 70 + int(40 * math.sin(self.frame_count * 0.1))
            pygame.draw.circle(s, (50, 220, 50, alpha),
                               (r + 10, r + 10), int(r + pulse), 3)
            game_surf.blit(s, (cx - r - 10, cy - r - 10))

        # 磁铁光环
        if self.magnet_active:
            cx = self.player.x + PLAYER_WIDTH // 2
            cy = self.player.y + PLAYER_HEIGHT // 2
            r = MAGNET_RADIUS
            s = pygame.Surface((r * 2 + 10, r * 2 + 10), pygame.SRCALPHA)
            alpha = 25 + int(15 * math.sin(self.frame_count * 0.08))
            pygame.draw.circle(s, (50, 100, 255, alpha),
                               (r + 5, r + 5), r, 1)
            game_surf.blit(s, (cx - r - 5, cy - r - 5))

        # 双倍分数边框
        if self.multiplier_active:
            alpha = 40 + int(20 * math.sin(self.frame_count * 0.1))
            s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            pygame.draw.rect(s, (255, 200, 0, alpha),
                             (5, 5, SCREEN_WIDTH - 10, SCREEN_HEIGHT - 10), 6)
            game_surf.blit(s, (0, 0))

        # 粒子
        self.particles.draw(game_surf)

        # 震动 + 闪光
        screen.blit(game_surf, (shake_x, shake_y))
        if self.flash_alpha > 0:
            flash_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            flash_surf.set_alpha(int(self.flash_alpha))
            flash_surf.fill(RED)
            screen.blit(flash_surf, (0, 0))

        self._draw_hud(screen)

    # ==================================================================
    # HUD
    # ==================================================================
    def _draw_hud(self, screen):
        # 分数面板
        score_bg = pygame.Surface((200, 80), pygame.SRCALPHA)
        pygame.draw.rect(score_bg, (0, 0, 0, 120), (0, 0, 200, 80), border_radius=10)
        screen.blit(score_bg, (10, 10))

        score_text = utils.FONT_MEDIUM.render(f'分数: {int(self.score)}', True, WHITE)
        screen.blit(score_text, (22, 16))

        coin_text = utils.FONT_SMALL.render(f'金币: {self.coins_collected}', True, GOLD)
        screen.blit(coin_text, (22, 52))

        # 速度条
        speed_pct = (self.speed - self.base_speed) / max(0.1, self.max_speed - self.base_speed)
        speed_bg = pygame.Surface((100, 20), pygame.SRCALPHA)
        pygame.draw.rect(speed_bg, (0, 0, 0, 100), (0, 0, 100, 20), border_radius=5)
        screen.blit(speed_bg, (SCREEN_WIDTH - 115, 15))
        bar_color = (int(255 * speed_pct), int(255 * (1 - speed_pct)), 50)
        bar_w = int(90 * speed_pct)
        if bar_w > 2:
            pygame.draw.rect(screen, bar_color,
                             (SCREEN_WIDTH - 110, 19, bar_w, 12), border_radius=3)
        speed_label = utils.FONT_SMALL.render('速度', True, WHITE)
        screen.blit(speed_label, (SCREEN_WIDTH - 112, 38))

        # 道具状态
        y_off = 0
        if self.shield_active:
            self._draw_status_badge(screen, '护盾', GREEN, self.shield_timer, SHIELD_DURATION, y_off)
            y_off += 28
        if self.magnet_active:
            self._draw_status_badge(screen, '磁铁', BLUE, self.magnet_timer, SHIELD_DURATION, y_off)
            y_off += 28
        if self.multiplier_active:
            self._draw_status_badge(screen, '2x分数', GOLD, self.multiplier_timer, MULTIPLIER_DURATION, y_off)

    def _draw_status_badge(self, screen, label, color, remaining, total, y_off):
        x, y = SCREEN_WIDTH - 155, 58 + y_off
        ratio = remaining / total

        badge_bg = pygame.Surface((140, 22), pygame.SRCALPHA)
        pygame.draw.rect(badge_bg, (0, 0, 0, 100), (0, 0, 140, 22), border_radius=4)
        screen.blit(badge_bg, (x, y))

        bar_w = int(130 * ratio)
        if bar_w > 1:
            pygame.draw.rect(screen, color, (x + 5, y + 4, bar_w, 14), border_radius=3)

        label_surf = utils.FONT_SMALL.render(label, True, WHITE)
        lr = label_surf.get_rect(center=(x + 70, y + 11))
        screen.blit(label_surf, lr)

    # ==================================================================
    # 开始界面
    # ==================================================================
    def _draw_start_screen(self):
        screen = self.screen

        # 天空渐变
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * ratio)
            g = int(SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * ratio)
            b = int(SKY_TOP[2] + (SKY_BOTTOM[2] - SKY_TOP[2]) * ratio)
            pygame.draw.line(screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))

        # 装饰山脉
        for i in range(5):
            mx = 100 + i * 180
            mh = 80 + i * 30
            mw = 200
            points = [(mx - mw // 2, GROUND_Y), (mx, GROUND_Y - mh), (mx + mw // 2, GROUND_Y)]
            shade = (40 + i * 10, 55 + i * 8, 45 + i * 8)
            pygame.draw.polygon(screen, shade, points)

        # 地面
        pygame.draw.rect(screen, ROAD_COLOR, (0, GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y))
        pygame.draw.rect(screen, SIDEWALK_COLOR, (0, GROUND_Y, SCREEN_WIDTH, 4))
        for dx in range(0, SCREEN_WIDTH, 70):
            pygame.draw.rect(screen, ROAD_LINE,
                             (dx, GROUND_Y + (SCREEN_HEIGHT - GROUND_Y) // 2, 40, 3))

        # ── 标题卡片 ──────────────────────────────────────────────
        card_w, card_h = 540, 420
        card_x = (SCREEN_WIDTH - card_w) // 2
        card_y = 20
        # 卡片背景
        card = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        pygame.draw.rect(card, (0, 0, 0, 175), (0, 0, card_w, card_h), border_radius=20)
        pygame.draw.rect(card, WHITE, (0, 0, card_w, card_h), 3, border_radius=20)
        screen.blit(card, (card_x, card_y))

        # ── 标题 ──────────────────────────────────────────────────
        title1 = utils.TITLE_FONT.render('天天跑酷', True, GOLD)
        tr1 = title1.get_rect(center=(SCREEN_WIDTH // 2, card_y + 50))
        screen.blit(title1, tr1)

        title2 = utils.FONT_SMALL.render('DAILY RUN', True, LIGHT_GRAY)
        tr2 = title2.get_rect(center=(SCREEN_WIDTH // 2, card_y + 92))
        screen.blit(title2, tr2)

        # 装饰分割线
        line_y = card_y + 110
        pygame.draw.line(screen, GOLD, (card_x + 90, line_y),
                         (card_x + card_w - 90, line_y), 2)

        # ── 装饰小人 ──────────────────────────────────────────────
        cx = SCREEN_WIDTH // 2
        cy = card_y + 148
        # 身体
        pygame.draw.rect(screen, BLUE, (cx - 12, cy - 10, 24, 24), border_radius=4)
        pygame.draw.rect(screen, DARK_BLUE, (cx - 12, cy - 10, 24, 24), 1, border_radius=4)
        # 头
        pygame.draw.circle(screen, (255, 210, 160), (cx, cy - 20), 10)
        # 帽子
        pygame.draw.rect(screen, RED, (cx - 12, cy - 30, 24, 6), border_radius=2)
        pygame.draw.rect(screen, DARK_RED, (cx - 14, cy - 24, 28, 3), border_radius=1)
        # 腿
        for lx in [cx - 7, cx + 7]:
            pygame.draw.line(screen, DARK_BLUE, (lx, cy + 14), (lx, cy + 28), 5)
        # 手臂
        arm_swing = 6
        pygame.draw.line(screen, (255, 200, 150), (cx - 12, cy - 5),
                         (cx - 20 - arm_swing, cy + 10), 4)
        pygame.draw.line(screen, (255, 200, 150), (cx + 12, cy - 5),
                         (cx + 20 + arm_swing, cy + 10), 4)

        # ── 难度选择 ──────────────────────────────────────────────
        diff_y = card_y + 188
        diff_label = utils.FONT_SMALL.render('难度选择:', True, LIGHT_GRAY)
        dlr = diff_label.get_rect(center=(SCREEN_WIDTH // 2, diff_y))
        screen.blit(diff_label, dlr)

        difficulties = [
            ('easy',   '1 - 简单', GREEN),
            ('normal', '2 - 中等', GOLD),
            ('hard',   '3 - 困难', RED),
        ]
        for i, (key, label, color) in enumerate(difficulties):
            bx = card_x + 60 + i * 160
            by = diff_y + 14
            bw, bh = 140, 30
            selected = (self.difficulty == key)
            # 按钮背景
            btn_color = color if selected else (60, 60, 75)
            border_color = WHITE if selected else (100, 100, 115)
            border_w = 3 if selected else 1
            pygame.draw.rect(screen, btn_color, (bx, by, bw, bh), border_radius=8)
            pygame.draw.rect(screen, border_color, (bx, by, bw, bh), border_w, border_radius=8)
            # 按钮文字
            btn_surf = utils.FONT_SMALL.render(label, True, WHITE if selected else LIGHT_GRAY)
            btn_rect = btn_surf.get_rect(center=(bx + bw // 2, by + bh // 2))
            screen.blit(btn_surf, btn_rect)

        # ── 操作说明 ──────────────────────────────────────────────
        instr_y = card_y + 255
        instructions = [
            ('空格 / ↑ / W', '跳跃', BLUE),
            ('↓ / S',        '滑铲', ORANGE),
            ('ESC',          '暂停', GRAY),
        ]
        for i, (key, action, color) in enumerate(instructions):
            ix = card_x + 85
            iy = instr_y + i * 36
            # 按键标签
            key_surf = utils.FONT_SMALL.render(key, True, WHITE)
            key_w = max(key_surf.get_width() + 24, 140)
            key_rect = pygame.Rect(ix, iy, key_w, 28)
            pygame.draw.rect(screen, color, key_rect, border_radius=6)
            pygame.draw.rect(screen, WHITE, key_rect, 1, border_radius=6)
            key_text_rect = key_surf.get_rect(center=key_rect.center)
            screen.blit(key_surf, key_text_rect)
            # 说明文字
            action_surf = utils.FONT_MEDIUM.render(action, True, WHITE)
            screen.blit(action_surf, (ix + key_w + 18, iy - 2))

        # ── 开始提示（闪烁）──────────────────────────────────────
        start_y = card_y + card_h - 50
        if (pygame.time.get_ticks() // 600) % 2 == 0:
            start_text = utils.FONT_LARGE.render('按 空格键 开始游戏', True, WHITE)
            sr = start_text.get_rect(center=(SCREEN_WIDTH // 2, start_y))
            screen.blit(start_text, sr)

        # ── 底部信息 ──────────────────────────────────────────────
        version_text = utils.FONT_SMALL.render('Python Pygame 大作业  |  简化版天天跑酷', True, LIGHT_GRAY)
        vr = version_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 18))
        screen.blit(version_text, vr)

        if self.high_score > 0:
            hs_text = utils.FONT_SMALL.render(f'最高分: {self.high_score}', True, GOLD)
            hr = hs_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 42))
            screen.blit(hs_text, hr)

    # ==================================================================
    # 暂停界面
    # ==================================================================
    def _draw_pause_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        pause_text = utils.FONT_LARGE.render('游戏暂停', True, WHITE)
        pr = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
        self.screen.blit(pause_text, pr)

        resume_text = utils.FONT_SMALL.render('按 ESC 继续游戏', True, LIGHT_GRAY)
        rr = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(resume_text, rr)

    # ==================================================================
    # 结束界面
    # ==================================================================
    def _draw_game_over(self):
        screen = self.screen

        # 半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))

        # 结果卡片
        card_w, card_h = 400, 360
        card_x = (SCREEN_WIDTH - card_w) // 2
        card_y = (SCREEN_HEIGHT - card_h) // 2 - 15
        card = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        pygame.draw.rect(card, (15, 15, 35, 230), (0, 0, card_w, card_h), border_radius=16)
        pygame.draw.rect(card, GOLD, (0, 0, card_w, card_h), 3, border_radius=16)
        screen.blit(card, (card_x, card_y))

        # "游戏结束" 标题
        go_text = utils.FONT_LARGE.render('游戏结束', True, RED)
        gr = go_text.get_rect(center=(SCREEN_WIDTH // 2, card_y + 42))
        screen.blit(go_text, gr)

        # 分割线
        line_y = card_y + 74
        pygame.draw.line(screen, GOLD, (card_x + 50, line_y),
                         (card_x + card_w - 50, line_y), 1)

        # 本局分数标签
        score_label = utils.FONT_SMALL.render('本局分数', True, LIGHT_GRAY)
        slr = score_label.get_rect(center=(SCREEN_WIDTH // 2, card_y + 105))
        screen.blit(score_label, slr)

        # 分数数字
        score_text = utils.TITLE_FONT.render(str(int(self.score)), True, WHITE)
        sr = score_text.get_rect(center=(SCREEN_WIDTH // 2, card_y + 150))
        screen.blit(score_text, sr)

        # 金币统计
        coin_label = utils.FONT_SMALL.render(f'收集金币: {self.coins_collected} 个', True, GOLD)
        clr = coin_label.get_rect(center=(SCREEN_WIDTH // 2, card_y + 195))
        screen.blit(coin_label, clr)

        # 最高分
        is_new = self.score >= self.high_score and self.high_score > 0
        hs_color = GOLD if is_new else WHITE
        hs_label = '新最高分!' if is_new else f'最高分: {self.high_score}'
        hs_text = utils.FONT_MEDIUM.render(hs_label, True, hs_color)
        hr = hs_text.get_rect(center=(SCREEN_WIDTH // 2, card_y + 235))
        screen.blit(hs_text, hr)

        # 重新开始提示（闪烁）
        if (pygame.time.get_ticks() // 500) % 2 == 0:
            restart_text = utils.FONT_MEDIUM.render('按 空格键 再来一次', True, WHITE)
            rr = restart_text.get_rect(center=(SCREEN_WIDTH // 2, card_y + 285))
            screen.blit(restart_text, rr)

        # 底部操作提示
        tip_text = utils.FONT_SMALL.render('Enter 键也可以重新开始', True, LIGHT_GRAY)
        trr = tip_text.get_rect(center=(SCREEN_WIDTH // 2, card_y + card_h - 25))
        screen.blit(tip_text, trr)

    # ==================================================================
    # 主循环
    # ==================================================================
    def run(self):
        while self.running:
            self.handle_events()
            self.update()

            if self.state == STATE_START:
                self.background.update(1.5)

            self.draw()
            self.clock.tick(FPS)

        if self.music_channel:
            self.music_channel.stop()
        pygame.quit()
        sys.exit()
