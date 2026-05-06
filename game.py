"""
Tic Tac Toe AI  —  ToriiMinds LLP
Developed by Vinit Kumar Shukla

Exhibition-ready: No scrollbars, fixed 3-column layout,
works on 1366x768 laptop and 1920x1080 kiosk screens.
"""

import tkinter as tk
from tkinter import simpledialog, messagebox
import random
import json
import os
from game_logic import check_winner, is_draw, get_winning_cells
from ai import best_move, get_confidence

LEADERBOARD_FILE = "leaderboard.json"
LEARN_FILE       = "player_moves.json"

# =====================================================================
#  PALETTE  —  Neon Noir
# =====================================================================
BG       = "#0b0b14"
PANEL    = "#10101e"
CARD     = "#14142a"
CARD2    = "#1a1a38"
BORDER   = "#2a2a50"
ACCENT   = "#1a2a5e"

NBLUE    = "#00cfff"
NPINK    = "#ff5a72"
NGOLD    = "#ffd93d"
NGREEN   = "#4ecca3"
NPURPLE  = "#c77dff"

TXT1     = "#eeeeff"
TXT2     = "#8888bb"
TXT3     = "#3a3a6a"

CELL     = "#0e0e20"
CHOVER   = "#1c1c3c"
CWIN     = "#4ecca3"
CLAST    = "#4d96ff"
CANIM    = "#ffd93d"

FONT_H1  = ("Courier", 20, "bold")
FONT_H2  = ("Courier", 13, "bold")
FONT_H3  = ("Courier", 10, "bold")
FONT_BD  = ("Courier",  9)
FONT_SM  = ("Courier",  8)
FONT_XS  = ("Courier",  7)
FONT_BTN = ("Courier",  8, "bold")
FONT_CEL = ("Courier", 36, "bold")


# =====================================================================
class Game:
    # -----------------------------------------------------------------
    def __init__(self, root):
        self.root = root
        self.root.title("TIC TAC TOE AI  |  ToriiMinds LLP")
        self.root.geometry("1366x768")
        self.root.minsize(1100, 660)
        self.root.configure(bg=BG)
        self.root.resizable(True, True)

        # State
        self.board         = [[""] * 3 for _ in range(3)]
        self.buttons       = [[None] * 3 for _ in range(3)]
        self.heatmap       = [[0]  * 3 for _ in range(3)]
        self.running       = False
        self.mode          = "HUMAN"
        self.current       = "X"
        self.difficulty    = "MEDIUM"
        self.personality   = "Balanced"
        self.player_name   = "Player"
        self.x_score       = 0
        self.o_score       = 0
        self.draw_count    = 0
        self.total_games   = 0
        self.last_move     = None
        self.winning_cells = []
        self.animating     = False
        self.ai_thinking   = False
        self.after_ids     = []
        self._stopping     = False

        self.ai1_personality = "Aggressive"
        self.ai2_personality = "Defensive"

        self.learning_mode       = False
        self.player_move_history = []
        self.learned_penalties   = {}

        self.challenge_mode        = False
        self.challenge_target      = 3
        self.challenge_player_wins = 0
        self.challenge_ai_wins     = 0
        self.challenge_draws       = 0

        self.exhibition_mode = False
        self.font_scale      = 1.0

        self.idle_after_id  = None
        self.attract_active = False
        self.IDLE_TIMEOUT   = 20000

        self.top_players = self._load_json(LEADERBOARD_FILE, {})
        self._load_learned_penalties()

        self.bell = self.root.bell
        self.root.bind("<F11>",      self.toggle_fullscreen)
        self.root.bind("<Escape>",   lambda e: self.root.attributes("-fullscreen", False))
        self.root.bind("<Button-1>", self.reset_idle_timer)
        self.root.bind("<Key>",      self.reset_idle_timer)

        self._build_ui()
        self._update_heatmap()
        self.reset_idle_timer()
        self._refresh_leaderboard()

    # =================================================================
    #  JSON helpers
    # =================================================================
    def _load_json(self, path, default):
        if os.path.exists(path):
            try:
                with open(path) as f:
                    return json.load(f)
            except Exception:
                pass
        return default

    def _save_json(self, path, data):
        with open(path, "w") as f:
            json.dump(data, f, indent=4)

    def _load_learned_penalties(self):
        if not os.path.exists(LEARN_FILE):
            self.learned_penalties = {}
            return
        try:
            with open(LEARN_FILE) as f:
                raw = json.load(f)
            self.learned_penalties = {}
            for k, v in raw.items():
                if "," in k:
                    parts = k.split(",")
                    if len(parts) == 2:
                        try:
                            self.learned_penalties[
                                (int(parts[0]), int(parts[1]))] = v
                            continue
                        except Exception:
                            pass
                self.learned_penalties[k] = v
        except Exception:
            self.learned_penalties = {}

    def _save_learned_penalties(self):
        to_save = {f"{k[0]},{k[1]}": v
                   for k, v in self.learned_penalties.items()}
        with open(LEARN_FILE, "w") as f:
            json.dump(to_save, f, indent=4)

    def _cancel_after(self):
        for aid in self.after_ids:
            try:
                self.root.after_cancel(aid)
            except Exception:
                pass
        self.after_ids.clear()

    # =================================================================
    #  BUILD UI  —  3-column, no scrollbars
    # =================================================================
    def _build_ui(self):
        wrap = tk.Frame(self.root, bg=BG)
        wrap.pack(fill="both", expand=True, padx=6, pady=6)

        col_left   = tk.Frame(wrap, bg=PANEL, width=262)
        col_left.pack(side="left", fill="y", padx=(0, 5))
        col_left.pack_propagate(False)

        col_center = tk.Frame(wrap, bg=BG)
        col_center.pack(side="left", fill="both", expand=True, padx=(0, 5))

        col_right  = tk.Frame(wrap, bg=PANEL, width=244)
        col_right.pack(side="right", fill="y")
        col_right.pack_propagate(False)

        self._build_left(col_left)
        self._build_center(col_center)
        self._build_right(col_right)

    # -----------------------------------------------------------------
    #  LEFT PANEL
    # -----------------------------------------------------------------
    def _build_left(self, P):
        # Brand header
        hdr = tk.Frame(P, bg=CARD2, pady=7)
        hdr.pack(fill="x")
        tk.Label(hdr, text="TIC TAC TOE AI", font=FONT_H2,
                 bg=CARD2, fg=NBLUE).pack()
        tk.Label(hdr, text="Minimax  |  Adaptive  |  Learning",
                 font=FONT_XS, bg=CARD2, fg=TXT2).pack(pady=(1, 0))

        self._div(P)

        # MODE
        self._sec(P, "MODE")
        self.mode_lbl = tk.Label(P, text="Human  vs  AI",
                                  font=FONT_BD, bg=PANEL, fg=TXT1)
        self.mode_lbl.pack(pady=(2, 3))
        self.mode_btn = self._flat_btn(P, "Switch to AI vs AI",
                                       ACCENT, self._toggle_mode)
        self.mode_btn.pack(fill="x", padx=14, pady=(0, 4))

        self._div(P)

        # DIFFICULTY
        self._sec(P, "DIFFICULTY")
        drow = tk.Frame(P, bg=PANEL)
        drow.pack(pady=3)
        self.diff_buttons = {}
        clr_map = {"EASY": "#10b981", "MEDIUM": "#f59e0b", "HARD": "#ef4444"}
        for lvl in ("EASY", "MEDIUM", "HARD"):
            b = tk.Button(drow, text=lvl, font=FONT_BTN,
                          bg=ACCENT, fg="white",
                          relief="flat", bd=0, padx=7, pady=4,
                          cursor="hand2",
                          activebackground=clr_map[lvl],
                          command=lambda l=lvl: self._set_difficulty(l))
            b.pack(side="left", padx=2)
            self.diff_buttons[lvl] = b
        self._highlight_difficulty("MEDIUM")
        self.diff_lbl = tk.Label(P, text="", font=FONT_SM, bg=PANEL, fg=NGOLD)
        self.diff_lbl.pack(pady=(0, 3))
        self._update_difficulty_label()

        self._div(P)

        # PERSONALITY
        self._sec(P, "AI PERSONALITY")
        self.personality_var = tk.StringVar(value="Balanced")
        pg = tk.Frame(P, bg=PANEL)
        pg.pack(pady=3, fill="x", padx=14)
        for idx, (icon, label, val) in enumerate([
            ("*", "Balanced",   "Balanced"),
            ("!", "Aggressive", "Aggressive"),
            ("#", "Defensive",  "Defensive"),
            ("?", "Fun",        "Fun"),
        ]):
            rb = tk.Radiobutton(pg, text=f"{label}",
                                variable=self.personality_var, value=val,
                                bg=PANEL, fg=TXT1, font=FONT_SM,
                                selectcolor=CARD2, activebackground=PANEL,
                                command=self._update_personality,
                                cursor="hand2", indicatoron=True)
            rb.grid(row=idx // 2, column=idx % 2,
                    sticky="w", padx=4, pady=1)

        self._div(P)

        # FEATURES
        self._sec(P, "FEATURES")
        self.learning_var = tk.IntVar()
        self._chk(P, "Learning Mode", self.learning_var, self._toggle_learning)
        self.challenge_var = tk.IntVar()
        self.challenge_cb  = self._chk(P, "Challenge (Best of 3)",
                                        self.challenge_var, self._toggle_challenge)

        self._div(P)

        # CONTROLS
        self._sec(P, "CONTROLS")
        ctrl = tk.Frame(P, bg=PANEL)
        ctrl.pack(pady=3, padx=14, fill="x")
        self._flat_btn(ctrl, "START",   "#10b981", self.start).pack(
            side="left", expand=True, fill="x", padx=(0, 2))
        self._flat_btn(ctrl, "STOP",    "#ef4444", self.stop).pack(
            side="left", expand=True, fill="x", padx=(2, 0))
        self._flat_btn(P, "NEW GAME",   "#f59e0b", self.reset).pack(
            fill="x", padx=14, pady=(3, 0))

        self._div(P)

        # STATUS
        self._sec(P, "STATUS")
        self.status = tk.Label(P, text="Press START to play",
                               font=FONT_SM, bg=PANEL, fg=TXT2,
                               wraplength=228, justify="center")
        self.status.pack(pady=3)
        self.ai_think_label = tk.Label(P, text="", font=FONT_SM,
                                       bg=PANEL, fg=NBLUE)
        self.ai_think_label.pack()
        self.confidence_lbl = tk.Label(P, text="Confidence: --",
                                       font=FONT_SM, bg=PANEL, fg=TXT2)
        self.confidence_lbl.pack(pady=1)
        self.ai_reasoning_lbl = tk.Label(P, text="",
                                         font=("Courier", 7, "italic"),
                                         bg=PANEL, fg=NGOLD,
                                         wraplength=228, justify="center")
        self.ai_reasoning_lbl.pack(pady=1)

        self._div(P)

        # SESSION SCORES
        self._sec(P, "SESSION SCORES")
        self.score_lbl = tk.Label(P,
                                  text="You  : 0\nAI   : 0\nDraw : 0",
                                  font=FONT_BD, bg=PANEL, fg=TXT1,
                                  justify="left")
        self.score_lbl.pack(pady=4, padx=18, anchor="w")

        self._div(P)

        # DISPLAY
        self._sec(P, "DISPLAY")
        self.exhibition_var = tk.IntVar()
        self._chk(P, "Exhibition / Fullscreen",
                  self.exhibition_var, self._toggle_exhibition)
        self.font_btn = self._flat_btn(P, "Large Font", ACCENT,
                                       self._toggle_font_scale)
        self.font_btn.pack(fill="x", padx=14, pady=4)

        self._div(P)

        # ANALYTICS
        self._sec(P, "ANALYTICS")
        self.analytics_btn = self._flat_btn(P, "Show Analytics", ACCENT,
                                            self._toggle_analytics)
        self.analytics_btn.pack(fill="x", padx=14, pady=4)
        self.analytics_frame   = tk.Frame(P, bg=PANEL)
        self.analytics_visible = False

        # Footer pinned at bottom
        ftr = tk.Frame(P, bg=TXT3)
        ftr.place(relx=0, rely=1.0, anchor="sw", relwidth=1.0)
        tk.Label(ftr,
                 text="Vinit Kumar Shukla  |  ToriiMinds LLP",
                 font=FONT_XS, bg=TXT3, fg=PANEL,
                 justify="center").pack(pady=4)

    # -----------------------------------------------------------------
    #  CENTER PANEL
    # -----------------------------------------------------------------
    def _build_center(self, P):
        # Title
        title_f = tk.Frame(P, bg=BG)
        title_f.pack(fill="x", pady=(4, 0))
        tk.Label(title_f, text="TIC  TAC  TOE  AI",
                 font=FONT_H1, bg=BG, fg=NGOLD).pack()
        self.ai_vs_ai_lbl = tk.Label(title_f, text="",
                                     font=FONT_H3, bg=BG, fg=NBLUE)
        # packed on demand

        # Winner banner
        self.banner_lbl = tk.Label(P, text="",
                                   font=("Courier", 17, "bold"),
                                   bg=BG, fg=NGOLD)
        self.banner_lbl.pack(pady=(3, 0))

        # Challenge strip
        self.challenge_lbl = tk.Label(P, text="",
                                      font=FONT_H3, bg=BG, fg=NGOLD)
        self.challenge_lbl.pack(pady=2)

        # Board + heatmap legend
        board_row = tk.Frame(P, bg=BG)
        board_row.pack(expand=True)

        # Glow border around grid
        grid_border = tk.Frame(board_row, bg=BORDER, padx=3, pady=3)
        grid_border.pack(side="left", padx=(0, 28))

        grid_inner = tk.Frame(grid_border, bg=CARD)
        grid_inner.pack()

        for i in range(3):
            for j in range(3):
                b = tk.Button(
                    grid_inner, text="", width=2, height=1,
                    font=FONT_CEL,
                    bg=CELL, fg=TXT2,
                    relief="flat", bd=0,
                    activebackground=CHOVER,
                    cursor="hand2",
                    command=lambda r=i, c=j: self._human_move(r, c),
                )
                b.grid(row=i, column=j, padx=5, pady=5,
                       ipadx=18, ipady=12)
                self.buttons[i][j] = b
                b.bind("<Enter>",
                       lambda e, btn=b:
                       btn.config(bg=CHOVER)
                       if btn.cget("text") == "" else None)
                b.bind("<Leave>",
                       lambda e, btn=b, r=i, c=j:
                       self._reset_cell_bg(btn, r, c)
                       if btn.cget("text") == "" else None)

        # Heatmap legend
        heat = tk.Frame(board_row, bg=BG)
        heat.pack(side="left", anchor="center")
        tk.Label(heat, text="HEAT\nMAP",
                 font=("Courier", 8, "bold"),
                 bg=BG, fg=TXT2, justify="center").pack(pady=(0, 12))
        for label, color in [("Low",  "#3b82f6"),
                              ("Med", "#eab308"),
                              ("High","#ef4444")]:
            row = tk.Frame(heat, bg=BG)
            row.pack(pady=5)
            tk.Label(row, text="  ", bg=color, width=2).pack(side="left", padx=5)
            tk.Label(row, text=label, bg=BG, fg=TXT1,
                     font=FONT_SM).pack(side="left")

        # Bottom strip
        btm = tk.Frame(P, bg=BG)
        btm.pack(fill="x", pady=(6, 0))
        self.winner_lbl = tk.Label(btm, text="",
                                   font=FONT_H3, bg=BG, fg=NGOLD)
        self.winner_lbl.pack()
        tk.Label(btm,
                 text="Powered by Minimax & Adaptive AI  |  ToriiMinds LLP",
                 font=FONT_XS, bg=BG, fg=TXT3).pack(pady=(4, 0))

    # -----------------------------------------------------------------
    #  RIGHT PANEL  —  LEADERBOARD
    # -----------------------------------------------------------------
    def _build_right(self, P):
        hdr = tk.Frame(P, bg=CARD2, pady=7)
        hdr.pack(fill="x")
        tk.Label(hdr, text="LEADERBOARD",
                 font=FONT_H2, bg=CARD2, fg=NGOLD).pack()
        tk.Label(hdr, text="TOP PLAYERS  —  ALL TIME",
                 font=FONT_XS, bg=CARD2, fg=TXT2).pack(pady=(1, 0))

        self._div(P)

        # Podium
        self.podium_frame = tk.Frame(P, bg=PANEL)
        self.podium_frame.pack(fill="x", padx=8, pady=4)

        self._div(P)

        # Session stats
        tk.Label(P, text="CURRENT SESSION",
                 font=("Courier", 7, "bold"),
                 bg=PANEL, fg=TXT3).pack(pady=(5, 2))
        self.session_lbl = tk.Label(P, text="No games yet",
                                    font=FONT_SM, bg=PANEL,
                                    fg=TXT1, justify="left")
        self.session_lbl.pack(padx=14, anchor="w")

        self._div(P)

        # Motivational
        self.beat_ai_lbl = tk.Label(P, text="Can you beat\nthe AI?",
                                    font=FONT_BD, bg=PANEL,
                                    fg=NBLUE, justify="center")
        self.beat_ai_lbl.pack(pady=8)

        self._div(P)

        # Reset leaderboard
        rst_f = tk.Frame(P, bg=PANEL)
        rst_f.pack(fill="x", padx=8, pady=3)
        tk.Label(rst_f, text="ADMIN",
                 font=FONT_XS, bg=PANEL, fg=TXT3).pack(anchor="w")
        self._flat_btn(rst_f, "Reset Leaderboard",
                       "#7f1d1d",
                       self._reset_leaderboard).pack(fill="x", pady=3)

        self._div(P)

        tk.Label(P, text="F11 toggles fullscreen",
                 font=FONT_XS, bg=PANEL, fg=TXT3).pack(pady=(3, 0))

    # =================================================================
    #  WIDGET HELPERS
    # =================================================================
    def _div(self, parent):
        tk.Frame(parent, height=1, bg=BORDER).pack(
            fill="x", padx=6, pady=3)

    def _sec(self, parent, text):
        f = tk.Frame(parent, bg=PANEL)
        f.pack(fill="x", padx=8, pady=(5, 1))
        tk.Label(f, text=text, font=("Courier", 7, "bold"),
                 bg=PANEL, fg=TXT3).pack(side="left")
        tk.Frame(f, height=1, bg=BORDER).pack(
            side="left", fill="x", expand=True, padx=(4, 0))

    def _flat_btn(self, parent, text, color, command=None):
        return tk.Button(parent, text=text, font=FONT_BTN,
                         bg=color, fg="white",
                         relief="flat", bd=0,
                         padx=8, pady=5,
                         cursor="hand2",
                         activebackground=color,
                         command=command)

    def _chk(self, parent, text, var, cmd):
        cb = tk.Checkbutton(parent, text=text, variable=var,
                            bg=PANEL, fg=TXT1, font=FONT_SM,
                            selectcolor=CARD2,
                            activebackground=PANEL,
                            command=cmd, cursor="hand2")
        cb.pack(anchor="w", padx=16, pady=1)
        return cb

    # =================================================================
    #  LEADERBOARD
    # =================================================================
    def _refresh_leaderboard(self):
        for w in self.podium_frame.winfo_children():
            w.destroy()

        ranked = sorted(self.top_players.items(),
                        key=lambda x: x[1], reverse=True)[:3]
        medals  = ["#1", "#2", "#3"]
        colors  = [NGOLD, "#b8b8b8", "#cd7f32"]
        bg_list = [CARD2, CARD, PANEL]

        if not ranked:
            tk.Label(self.podium_frame,
                     text="No winners yet.\nPlay to claim the top!",
                     font=FONT_SM, bg=PANEL, fg=TXT2,
                     justify="center").pack(pady=12)
        else:
            for idx, (name, wins) in enumerate(ranked):
                is_me   = (self.mode == "HUMAN"
                           and name == self.player_name)
                card_bg = bg_list[idx]
                tcolor  = colors[idx]
                bclr    = tcolor if is_me else BORDER

                card = tk.Frame(self.podium_frame, bg=card_bg,
                                highlightthickness=2 if is_me else 1,
                                highlightbackground=bclr)
                card.pack(fill="x", pady=3, ipadx=4, ipady=5)

                top = tk.Frame(card, bg=card_bg)
                top.pack(fill="x", padx=6, pady=(3, 1))

                tk.Label(top, text=medals[idx],
                         font=("Courier", 11, "bold"),
                         bg=card_bg, fg=tcolor).pack(side="left")

                display = f"{name}  (YOU)" if is_me else name
                tk.Label(top, text=display,
                         font=("Courier", 8, "bold"),
                         bg=card_bg, fg=tcolor,
                         wraplength=128,
                         justify="left").pack(side="left", padx=5)

                badge = tk.Frame(top, bg=tcolor, padx=5, pady=2)
                badge.pack(side="right", padx=4)
                tk.Label(badge, text=f"{wins}W",
                         font=("Courier", 8, "bold"),
                         bg=tcolor, fg=BG).pack()

        # Session stats
        total = self.total_games
        if total:
            wr  = self.x_score / total * 100 \
                  if self.mode == "HUMAN" else 0
            txt = (f"Games  : {total}\n"
                   f"Wins   : {self.x_score}\n"
                   f"AI wins: {self.o_score}\n"
                   f"Draws  : {self.draw_count}\n"
                   f"Win %  : {wr:.0f}%")
            self.session_lbl.config(text=txt, justify="left")
        else:
            self.session_lbl.config(text="No games yet")

        # Motivational
        if (self.mode == "HUMAN"
                and self.player_name in self.top_players):
            rank_list = sorted(self.top_players,
                               key=lambda k: self.top_players[k],
                               reverse=True)
            pos = (rank_list.index(self.player_name) + 1
                   if self.player_name in rank_list else 99)
            if pos == 1:
                self.beat_ai_lbl.config(
                    text="You are #1!\nDefend the throne!")
            elif pos <= 3:
                self.beat_ai_lbl.config(
                    text=f"You are #{pos}!\nKeep climbing!")
            else:
                self.beat_ai_lbl.config(
                    text="Can you beat\nthe AI?")
        else:
            self.beat_ai_lbl.config(text="Can you beat\nthe AI?")

    def _reset_leaderboard(self):
        ans = messagebox.askyesno(
            "Reset Leaderboard",
            "This will permanently delete all leaderboard records.\n"
            "Continue?",
            parent=self.root)
        if ans:
            self.top_players = {}
            self._save_json(LEADERBOARD_FILE, self.top_players)
            self._refresh_leaderboard()
            self.status.config(text="Leaderboard cleared.")

    # =================================================================
    #  HEATMAP
    # =================================================================
    def _reset_cell_bg(self, btn, r, c):
        if self.winning_cells and (r, c) in self.winning_cells:
            btn.config(bg=CWIN)
        elif self.heatmap[r][c] == 0:
            btn.config(bg=CELL)
        else:
            mx = max(max(row) for row in self.heatmap) or 1
            btn.config(bg=self._heat_color(self.heatmap[r][c] / mx))

    def _heat_color(self, t):
        t = max(0.0, min(1.0, t))
        if t <= 0.33:
            r, g, b    = 59, 130, 246
            r2, g2, b2 = 6, 182, 212
            s = t / 0.33
        elif t <= 0.66:
            r, g, b    = 6, 182, 212
            r2, g2, b2 = 234, 179, 8
            s = (t - 0.33) / 0.33
        else:
            r, g, b    = 234, 179, 8
            r2, g2, b2 = 239, 68, 68
            s = (t - 0.66) / 0.34
        return (f"#{int(r + (r2 - r) * s):02x}"
                f"{int(g + (g2 - g) * s):02x}"
                f"{int(b + (b2 - b) * s):02x}")

    def _update_heatmap(self):
        mx = max(max(row) for row in self.heatmap) or 1
        for i in range(3):
            for j in range(3):
                if self.winning_cells and (i, j) in self.winning_cells:
                    self.buttons[i][j].config(bg=CWIN, fg="white")
                elif (i, j) == self.last_move:
                    self.buttons[i][j].config(bg=CLAST, fg="white")
                elif self.heatmap[i][j] == 0:
                    self.buttons[i][j].config(bg=CELL, fg=TXT2)
                else:
                    t = self.heatmap[i][j] / mx
                    self.buttons[i][j].config(
                        bg=self._heat_color(t),
                        fg="white" if t > 0.5 else TXT1)

    # =================================================================
    #  IDLE / ATTRACT
    # =================================================================
    def reset_idle_timer(self, event=None):
        if self.idle_after_id:
            self.root.after_cancel(self.idle_after_id)
            self.idle_after_id = None
        if self.attract_active:
            self.stop_attract_mode()
        if not self.running and not self.attract_active:
            self.idle_after_id = self.root.after(
                self.IDLE_TIMEOUT, self.start_attract_mode)

    def start_attract_mode(self):
        if self.running or self.attract_active:
            return
        self.attract_active = True
        self.mode = "AI"
        self.mode_lbl.config(text="AI  vs  AI")
        self.mode_btn.config(text="Switch to Human vs AI")
        self.ai_vs_ai_lbl.pack(pady=4)
        self.status.config(text="Attract Mode — Live AI Battle")
        self.start()

    def stop_attract_mode(self):
        if self.attract_active:
            self.attract_active = False
            self.stop()
            self.status.config(text="Press START to play.")

    # =================================================================
    #  CONTROLS / SETTINGS
    # =================================================================
    def toggle_fullscreen(self, event=None):
        self.root.attributes(
            "-fullscreen", not self.root.attributes("-fullscreen"))

    def _toggle_exhibition(self):
        self.exhibition_mode = bool(self.exhibition_var.get())
        if self.exhibition_mode:
            self.root.attributes("-fullscreen", True)
            self._set_font_scale(1.5)
        else:
            self.root.attributes("-fullscreen", False)
            self._set_font_scale(1.0)
            self.root.geometry("1366x768")

    def _toggle_font_scale(self):
        new = 1.4 if self.font_scale == 1.0 else 1.0
        self._set_font_scale(new)
        self.font_btn.config(
            text="Normal Font" if self.font_scale == 1.4
            else "Large Font")

    def _set_font_scale(self, scale):
        self.font_scale = scale
        size = int(36 * scale)
        for i in range(3):
            for j in range(3):
                self.buttons[i][j].config(
                    font=("Courier", size, "bold"))

    def _toggle_mode(self):
        self.stop()
        self.mode = "AI" if self.mode == "HUMAN" else "HUMAN"
        if self.mode == "HUMAN":
            self.mode_lbl.config(text="Human  vs  AI")
            self.mode_btn.config(text="Switch to AI vs AI")
            self.challenge_cb.config(state="normal")
            self.ai_vs_ai_lbl.pack_forget()
        else:
            self.mode_lbl.config(text="AI  vs  AI")
            self.mode_btn.config(text="Switch to Human vs AI")
            self.challenge_var.set(0)
            self.challenge_cb.config(state="disabled")
            self.challenge_mode = False
            self.challenge_lbl.config(text="")
            self.ai_vs_ai_lbl.pack(pady=4)
        self.reset()
        self.reset_idle_timer()

    def _set_difficulty(self, level):
        self.difficulty = level
        self._highlight_difficulty(level)
        self._update_difficulty_label()

    def _highlight_difficulty(self, level):
        clrs = {"EASY": "#10b981",
                "MEDIUM": "#f59e0b",
                "HARD": "#ef4444"}
        for lvl, btn in self.diff_buttons.items():
            btn.config(bg=clrs[lvl] if lvl == level else ACCENT)

    def _update_difficulty_label(self):
        msgs = {
            "EASY":   "Easy   — Random moves",
            "MEDIUM": "Medium — Balanced AI",
            "HARD":   "Hard   — Almost Unbeatable",
        }
        self.diff_lbl.config(text=msgs[self.difficulty])

    def _update_personality(self):
        self.personality = self.personality_var.get()

    def _toggle_learning(self):
        self.learning_mode = bool(self.learning_var.get())
        if self.learning_mode:
            self.player_move_history = []
            self.status.config(text="Learning Mode Active")

    def _toggle_challenge(self):
        if self.mode == "AI":
            return
        self.challenge_mode = bool(self.challenge_var.get())
        if self.challenge_mode:
            self.challenge_player_wins = 0
            self.challenge_ai_wins     = 0
            self.challenge_draws       = 0
            self._update_challenge_label()
            self.status.config(text="Best of 3 — Fight!")
        else:
            self.challenge_lbl.config(text="")

    def _update_challenge_label(self):
        if self.challenge_mode:
            self.challenge_lbl.config(
                text=(f"You {self.challenge_player_wins}  |  "
                      f"AI {self.challenge_ai_wins}  |  "
                      f"Draw {self.challenge_draws}"))

    # =================================================================
    #  CELEBRATION POPUP
    # =================================================================
    def _show_celebration_popup(self, winner):
        popup = tk.Toplevel(self.root)
        popup.title("Result")
        popup.configure(bg=CARD)
        popup.geometry("440x280")
        popup.transient(self.root)
        popup.grab_set()
        popup.resizable(False, False)

        if winner == "X":
            heading = "CONGRATULATIONS!"
            sub     = f"{self.player_name.upper()} WINS!"
            clr     = NGREEN
        elif winner == "O":
            heading = "AI WINS!"
            sub     = "Better luck next time..."
            clr     = NPINK
        else:
            heading = "IT'S A DRAW!"
            sub     = "Great game!"
            clr     = NGOLD

        f = tk.Frame(popup, bg=CARD, padx=24, pady=20)
        f.pack(fill="both", expand=True)
        tk.Label(f, text=heading,
                 font=("Courier", 24, "bold"),
                 bg=CARD, fg=clr).pack(pady=(16, 4))
        tk.Label(f, text=sub,
                 font=("Courier", 14),
                 bg=CARD, fg=TXT1).pack(pady=4)
        self._flat_btn(f, "  OK  ", ACCENT,
                       command=popup.destroy).pack(pady=14)
        popup.after(4500, popup.destroy)

    # =================================================================
    #  GAME FLOW
    # =================================================================
    def start(self):
        self.stop()
        self.winning_cells = []
        self.banner_lbl.config(text="")
        self.winner_lbl.config(text="")
        if self.mode == "HUMAN":
            name = simpledialog.askstring(
                "Player Name", "Enter your name:", parent=self.root)
            if name and name.strip():
                self.player_name = name.strip()
        self._update_score()
        self.running     = True
        self.ai_thinking = False
        self.animating   = False
        self.player_move_history.clear()
        self.status.config(text="Game in progress...")
        self.ai_think_label.config(text="")
        self.confidence_lbl.config(text="Confidence: --")
        self.ai_reasoning_lbl.config(text="")
        if self.mode == "AI":
            self.current = random.choice(["X", "O"])
            pers = ["Aggressive", "Defensive", "Balanced", "Fun"]
            self.ai1_personality = random.choice(pers)
            self.ai2_personality = random.choice(
                [p for p in pers if p != self.ai1_personality])
            self.ai_vs_ai_lbl.config(
                text=(f"X({self.ai1_personality})"
                      f" vs O({self.ai2_personality})"))
            self._auto_play()
        self.reset_idle_timer()

    def stop(self):
        if self._stopping:
            return
        self._stopping = True
        self.running     = False
        self.ai_thinking = False
        self.animating   = False
        self._cancel_after()
        self.status.config(text="Stopped.")
        self.ai_think_label.config(text="")
        self.reset_idle_timer()
        self._stopping = False

    def reset(self):
        self.stop()
        self.winning_cells = []
        self.banner_lbl.config(text="")
        self.winner_lbl.config(text="")
        self.ai_reasoning_lbl.config(text="")
        for i in range(3):
            for j in range(3):
                self.buttons[i][j].config(text="", bg=CELL, fg=TXT2)
        self.root.after(100, self._clear_board)
        self.reset_idle_timer()

    def _clear_board(self):
        self.board         = [[""] * 3 for _ in range(3)]
        self.current       = "X"
        self.heatmap       = [[0] * 3 for _ in range(3)]
        self.last_move     = None
        self.winning_cells = []
        self.animating     = False
        self.ai_thinking   = False
        for i in range(3):
            for j in range(3):
                self.buttons[i][j].config(text="", bg=CELL, fg=TXT2)
        self.status.config(text="Press START to play")
        self.confidence_lbl.config(text="Confidence: --")
        self.banner_lbl.config(text="")
        self.winner_lbl.config(text="")
        self.player_move_history.clear()
        self._update_heatmap()

    # =================================================================
    #  AI LOGIC
    # =================================================================
    def _smart_move(self, player="O", personality=None):
        empty = [(i, j) for i in range(3) for j in range(3)
                 if self.board[i][j] == ""]
        if not empty:
            return None
        if personality is None:
            personality = self.personality
        if personality == "Fun" and random.random() < 0.25:
            return random.choice(empty)
        bias = self.learned_penalties if self.learning_mode else None
        if self.difficulty == "EASY":
            return random.choice(empty)
        elif self.difficulty == "MEDIUM":
            if random.random() < 0.12:
                return random.choice(empty)
            for r, c in empty:
                self.board[r][c] = player
                if check_winner(self.board) == player:
                    self.board[r][c] = ""
                    return (r, c)
                self.board[r][c] = ""
            other = "X" if player == "O" else "O"
            for r, c in empty:
                self.board[r][c] = other
                if check_winner(self.board) == other:
                    self.board[r][c] = ""
                    return (r, c)
                self.board[r][c] = ""
            return random.choice(empty)
        else:
            return best_move(self.board, player, bias)

    def _ai_confidence(self, player="O"):
        if self.difficulty != "HARD" or not self.running:
            return None
        return get_confidence(self.board, player)

    def _check_blocking_reason(self, move, player):
        if not move or self.mode != "HUMAN":
            return
        r, c     = move
        opponent = "X" if player == "O" else "O"
        was_block = False
        for i in range(3):
            for j in range(3):
                if self.board[i][j] == "":
                    self.board[i][j] = opponent
                    if (check_winner(self.board) == opponent
                            and (i, j) == (r, c)):
                        was_block = True
                    self.board[i][j] = ""
                    if was_block:
                        break
            if was_block:
                break
        if was_block:
            self.ai_reasoning_lbl.config(
                text="AI blocked your winning move!")
            aid = self.root.after(
                2500,
                lambda: self.ai_reasoning_lbl.config(text=""))
            self.after_ids.append(aid)

    # =================================================================
    #  MOVES
    # =================================================================
    def _human_move(self, r, c):
        self.reset_idle_timer()
        if (not self.running or self.mode != "HUMAN"
                or self.animating or self.ai_thinking):
            return
        if self.board[r][c] == "":
            self.bell()
            self._place(r, c, "X")
            self.player_move_history.append((r, c))
            if not self._check_end():
                aid = self.root.after(250, self._ai_move_with_thinking)
                self.after_ids.append(aid)

    def _ai_move_with_thinking(self):
        if not self.running:
            return
        self.ai_thinking = True
        self.ai_think_label.config(text="AI is thinking...")
        aid = self.root.after(300, self._perform_ai_move)
        self.after_ids.append(aid)

    def _perform_ai_move(self):
        if not self.running:
            self.ai_thinking = False
            self.ai_think_label.config(text="")
            return
        move = self._smart_move("O", self.personality)
        if move:
            self._check_blocking_reason(move, "O")
            conf = self._ai_confidence("O")
            if conf is not None:
                self.confidence_lbl.config(text=f"Confidence: {conf}%")
            self._place(*move, "O")
            self._check_end()
        self.ai_thinking = False
        self.ai_think_label.config(text="")
        if self.running:
            self.status.config(text="Your turn")
        self.reset_idle_timer()

    def _auto_play(self):
        if not self.running:
            return
        if self._check_end():
            return
        self.ai_thinking = True
        self.ai_think_label.config(
            text=f"AI {self.current} is thinking...")
        aid = self.root.after(280, self._perform_auto_move)
        self.after_ids.append(aid)

    def _perform_auto_move(self):
        if not self.running:
            self.ai_thinking = False
            self.ai_think_label.config(text="")
            return
        player      = self.current
        personality = (self.ai1_personality if player == "X"
                       else self.ai2_personality)
        move = self._smart_move(player, personality)
        if move:
            conf = self._ai_confidence(player)
            if conf is not None:
                self.confidence_lbl.config(
                    text=f"AI {player}: {conf}%")
            self._place(*move, player)
        self.current     = "O" if self.current == "X" else "X"
        self.ai_thinking = False
        self.ai_think_label.config(text="")
        if self.running:
            self.status.config(
                text=f"AI {self.current} thinking...")
            aid = self.root.after(420, self._auto_play)
            self.after_ids.append(aid)

    # =================================================================
    #  PLACE & ANIMATE
    # =================================================================
    def _place(self, r, c, player):
        self.animating   = True
        self.board[r][c] = player
        self.heatmap[r][c] += 1
        self.last_move   = (r, c)
        btn = self.buttons[r][c]
        btn.config(text=player,
                   fg=NBLUE if player == "X" else NPINK,
                   bg=CANIM)
        aid1 = self.root.after(90,  lambda: self._after_place(r, c))
        aid2 = self.root.after(140, self._finish_place)
        self.after_ids.extend([aid1, aid2])

    def _after_place(self, r, c):
        if self.last_move == (r, c):
            self.buttons[r][c].config(bg=CLAST, fg="white")
            aid = self.root.after(900, lambda: self._remove_last(r, c))
            self.after_ids.append(aid)

    def _finish_place(self):
        self.animating = False
        self._update_heatmap()

    def _remove_last(self, r, c):
        if self.last_move == (r, c):
            self.last_move = None
            self._update_heatmap()

    # =================================================================
    #  END GAME
    # =================================================================
    def _check_end(self):
        winner = check_winner(self.board)
        if winner:
            self.total_games  += 1
            self.running       = False
            self.winning_cells = get_winning_cells(self.board, winner)
            for _ in range(3):
                self.bell()
            self._flash_winning_cells()

            if self.mode == "HUMAN":
                if winner == "X":
                    # Show player's name in every banner
                    win_msg = f"{self.player_name.upper()}  WINS!"
                    self.banner_lbl.config(text=win_msg, fg=NGREEN)
                    self.winner_lbl.config(text=win_msg,  fg=NGREEN)
                    self.x_score += 1
                    self.top_players[self.player_name] = (
                        self.top_players.get(self.player_name, 0) + 1)
                    self._save_json(LEADERBOARD_FILE, self.top_players)
                    self._refresh_leaderboard()
                    if (self.learning_mode
                            and self.player_move_history):
                        first = self.player_move_history[0]
                        self.learned_penalties[first] = (
                            self.learned_penalties.get(first, 0) + 1)
                        self._save_learned_penalties()
                    self._show_celebration_popup("X")
                else:
                    ai_msg = "AI  WINS!"
                    self.banner_lbl.config(text=ai_msg, fg=NPINK)
                    self.winner_lbl.config(text=ai_msg,  fg=NPINK)
                    self.o_score += 1
                    self._show_celebration_popup("O")
                messagebox.showinfo(
                    "Game Over",
                    f"{self.player_name} won! Well done!"
                    if winner == "X"
                    else "AI Wins!  Better luck next time.")
            else:
                if winner == "X":
                    t = f"X ({self.ai1_personality}) WINS!"
                    self.banner_lbl.config(text=t, fg=NBLUE)
                    self.winner_lbl.config(text=t,  fg=NBLUE)
                    self.x_score += 1
                else:
                    t = f"O ({self.ai2_personality}) WINS!"
                    self.banner_lbl.config(text=t, fg=NPINK)
                    self.winner_lbl.config(text=t,  fg=NPINK)
                    self.o_score += 1

            self._update_score()
            self._update_heatmap()

            if self.challenge_mode and self.mode == "HUMAN":
                if winner == "X":
                    self.challenge_player_wins += 1
                else:
                    self.challenge_ai_wins += 1
                self._update_challenge_label()
                if self._check_challenge_end():
                    return True
                aid = self.root.after(1800, self._challenge_next)
                self.after_ids.append(aid)
            else:
                self.reset_idle_timer()
            return True

        if is_draw(self.board):
            self.total_games += 1
            self.draw_count  += 1
            self.running      = False
            self.bell()
            draw_msg = "DRAW!"
            self.banner_lbl.config(text=draw_msg, fg=NGOLD)
            self.winner_lbl.config(text=draw_msg,  fg=NGOLD)
            if self.mode == "HUMAN":
                self._show_celebration_popup(None)
                messagebox.showinfo("Game Over",
                                    "It's a draw!  Great game.")
            self._update_score()
            self._refresh_leaderboard()
            if self.challenge_mode and self.mode == "HUMAN":
                self.challenge_draws += 1
                self._update_challenge_label()
                aid = self.root.after(1800, self._challenge_next)
                self.after_ids.append(aid)
            else:
                self.reset_idle_timer()
            return True
        return False

    def _flash_winning_cells(self):
        for _ in range(3):
            for r, c in self.winning_cells:
                self.buttons[r][c].config(bg="white")
                self.root.update()
                self.root.after(120)
                self.buttons[r][c].config(bg=CWIN)
                self.root.update()
                self.root.after(120)

    def _check_challenge_end(self):
        if self.challenge_player_wins >= self.challenge_target:
            msg = f"{self.player_name.upper()} WINS THE CHALLENGE!"
            self.banner_lbl.config(text=msg, fg=NGREEN)
            self.winner_lbl.config(text=msg,  fg=NGREEN)
            messagebox.showinfo(
                "Challenge Won!",
                f"{self.player_name} won the Best-of-3 Challenge!")
            for _ in range(5): self.bell()
            self.challenge_mode = False
            self.challenge_var.set(0)
            self.challenge_lbl.config(text="")
            self.reset_idle_timer()
            return True
        elif self.challenge_ai_wins >= self.challenge_target:
            msg = "AI WINS THE CHALLENGE!"
            self.banner_lbl.config(text=msg, fg=NPINK)
            self.winner_lbl.config(text=msg,  fg=NPINK)
            messagebox.showinfo("Challenge",
                                "AI won the Best-of-3 Challenge!")
            for _ in range(3): self.bell()
            self.challenge_mode = False
            self.challenge_var.set(0)
            self.challenge_lbl.config(text="")
            self.reset_idle_timer()
            return True
        return False

    def _challenge_next(self):
        if not self.challenge_mode:
            return
        self._clear_board()
        self.running = True
        self.current = "X"
        if self.mode == "AI":
            self.current = random.choice(["X", "O"])
            pers = ["Aggressive", "Defensive", "Balanced", "Fun"]
            self.ai1_personality = random.choice(pers)
            self.ai2_personality = random.choice(
                [p for p in pers if p != self.ai1_personality])
            self.ai_vs_ai_lbl.config(
                text=(f"X({self.ai1_personality})"
                      f" vs O({self.ai2_personality})"))
        self.status.config(text="Next Round — Fight!")
        if self.mode == "AI":
            self._auto_play()
        self.reset_idle_timer()

    # =================================================================
    #  SCORES
    # =================================================================
    def _update_score(self):
        if self.mode == "HUMAN":
            self.score_lbl.config(
                text=(f"{self.player_name} : {self.x_score}\n"
                      f"AI            : {self.o_score}\n"
                      f"Draw          : {self.draw_count}"))
        else:
            self.score_lbl.config(
                text=(f"AI X  : {self.x_score}\n"
                      f"AI O  : {self.o_score}\n"
                      f"Draw  : {self.draw_count}"))

    # =================================================================
    #  ANALYTICS
    # =================================================================
    def _toggle_analytics(self):
        if self.analytics_visible:
            self.analytics_frame.pack_forget()
            self.analytics_visible = False
            self.analytics_btn.config(text="Show Analytics")
        else:
            self._draw_analytics()
            self.analytics_frame.pack(pady=4, fill="x", padx=12)
            self.analytics_visible = True
            self.analytics_btn.config(text="Hide Analytics")

    def _draw_analytics(self):
        for w in self.analytics_frame.winfo_children():
            w.destroy()
        total = self.total_games
        wr    = (self.x_score / total * 100) if total > 0 else 0
        lines = [
            f"Games played : {total}",
            f"Win rate     : {wr:.0f}%",
            f"Your wins    : {self.x_score}",
            f"AI wins      : {self.o_score}",
            f"Draws        : {self.draw_count}",
        ]
        for line in lines:
            tk.Label(self.analytics_frame, text=line,
                     bg=PANEL, fg=TXT1, font=FONT_XS,
                     justify="left").pack(anchor="w", pady=1)


# =====================================================================
if __name__ == "__main__":
    root = tk.Tk()
    game = Game(root)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\nGame closed.")
        root.destroy()