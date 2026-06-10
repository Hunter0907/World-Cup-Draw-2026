import tkinter as tk
from tkinter import messagebox
import math
import random

# ─────────────────────────────────────────────
#  DATA
# ─────────────────────────────────────────────
POTS = {
    "Pot 1": ["🇲🇽 Mexico","🇨🇦 Canada","🇧🇷 Brazil","🇺🇸 USA","🇩🇪 Germany",
              "🇳🇱 Netherlands","🇧🇪 Belgium","🇪🇸 Spain","🇫🇷 France",
              "🇦🇷 Argentina","🇵🇹 Portugal","🏴 England"],
    "Pot 2": ["🇿🇦 South Africa","🇧🇦 Bosnia & Herzegovina","🇲🇦 Morocco",
              "🇵🇾 Paraguay","🇨🇼 Curaçao","🇯🇵 Japan","🇪🇬 Egypt",
              "🇨🇻 Cabo Verde","🇸🇳 Senegal","🇩🇿 Algeria","🇨🇩 Congo DR","🇭🇷 Croatia"],
    "Pot 3": ["🇰🇷 Korea Republic","🇶🇦 Qatar","🇭🇹 Haiti","🇦🇺 Australia",
              "🇨🇮 Côte d'Ivoire","🇸🇪 Sweden","🇮🇷 IR Iran","🇸🇦 Saudi Arabia",
              "🇮🇶 Iraq","🇦🇹 Austria","🇺🇿 Uzbekistan","🇬🇭 Ghana"],
    "Pot 4": ["🇨🇿 Czechia","🇨🇭 Switzerland","🏴 Scotland","🇹🇷 Türkiye",
              "🇪🇨 Ecuador","🇹🇳 Tunisia","🇳🇿 New Zealand","🇺🇾 Uruguay",
              "🇳🇴 Norway","🇯🇴 Jordan","🇨🇴 Colombia","🇵🇦 Panama"],
}

ALL_TEAMS        = [t for pot in POTS.values() for t in pot]
POT_COLORS       = {"Pot 1":"#FFD700","Pot 2":"#C0C0C0","Pot 3":"#CD7F32","Pot 4":"#6CB4E4"}
PLAYER_COLORS    = ["#FF6B6B","#4ECDC4","#FFE66D","#A8E6CF","#C3A6FF"]
NUM_PLAYERS      = 5
TEAMS_PER_PLAYER = len(ALL_TEAMS) // NUM_PLAYERS   # 9
BONUS_SLOTS      = len(ALL_TEAMS) % NUM_PLAYERS    # 3

BG_DARK  = "#0a0a1a"
BG_PANEL = "#12122a"
BG_CARD  = "#1a1a35"
ACCENT   = "#00d4ff"
TXT_W    = "#f0f0f0"
TXT_D    = "#8888aa"


def pot_of(team):
    for pot, teams in POTS.items():
        if team in teams:
            return pot
    return None

def team_pot_color(team):
    p = pot_of(team)
    return POT_COLORS.get(p, TXT_W)


# ─────────────────────────────────────────────
#  SCALE HELPER
# ─────────────────────────────────────────────
class Scale:
    def __init__(self, w, h):
        base   = min(w, h)
        self.f = base / 900
        self.p = base / 900

    def font(self, size):  return max(8, int(size * self.f))
    def pad(self, size):   return max(2, int(size * self.p))
    def wheel_size(self, w, h): return max(300, min(int(w * 0.38), int(h * 0.78)))


# ─────────────────────────────────────────────
#  SPIN WHEEL
# ─────────────────────────────────────────────
class SpinWheel(tk.Canvas):
    POINTER_ANGLE = 90

    def __init__(self, parent, items, colors, size, **kw):
        super().__init__(parent, width=size, height=size,
                         bg=BG_DARK, highlightthickness=0, **kw)
        self.size = size
        self.cx = self.cy = size // 2
        self.r   = size // 2 - int(size * 0.04)
        self.items        = list(items)
        self.colors       = colors
        self.angle_offset = 0.0
        self.spinning     = False
        self.result_item  = None
        self.draw_wheel()

    def draw_wheel(self):
        self.delete("all")
        n = len(self.items)
        cx, cy, r = self.cx, self.cy, self.r
        if n == 0:
            self.create_text(cx, cy, text="No items", fill=TXT_D,
                             font=("Arial", max(12, r // 14)))
            return
        sa    = 360.0 / n
        fsize = max(7, min(14, int(r * 0.10 - n * 0.06)))
        for i, item in enumerate(self.items):
            start = self.angle_offset + i * sa
            base  = self.colors[i % len(self.colors)]
            fill  = base if i % 2 == 0 else self._darken(base)
            self.create_arc(cx-r, cy-r, cx+r, cy+r,
                            start=start, extent=sa,
                            fill=fill, outline="#1a1a3a", width=2)
            mid   = math.radians(start + sa / 2)
            tx    = cx + r * 0.64 * math.cos(mid)
            ty    = cy - r * 0.64 * math.sin(mid)
            label = item.split()[-1] if len(item) > 11 else item
            self.create_text(tx, ty, text=label,
                             font=("Arial", fsize, "bold"),
                             fill="#111111", angle=-(start + sa / 2))
        self.create_oval(cx-r-4, cy-r-4, cx+r+4, cy+r+4,
                         outline="#003344", width=3, fill="")
        self.create_oval(cx-r, cy-r, cx+r, cy+r,
                         outline=ACCENT, width=4, fill="")
        hub = max(18, r // 10)
        self.create_oval(cx-hub, cy-hub, cx+hub, cy+hub,
                         fill="#1a1a3a", outline=ACCENT, width=2)
        self.create_text(cx, cy, text="⚽",
                         font=("Arial", max(14, hub)), fill=TXT_W)
        self._draw_pointer()

    def _draw_pointer(self):
        cx, cy, r = self.cx, self.cy, self.r
        pw = max(10, r // 14)
        self.create_polygon(cx-pw, cy-r-10, cx+pw, cy-r-10,
                            cx, cy-r+int(r*0.14),
                            fill="#ff3333", outline="white", width=2)

    def _darken(self, h):
        try:
            rv, gv, bv = int(h[1:3],16), int(h[3:5],16), int(h[5:7],16)
            f = 0.68
            return f"#{int(rv*f):02x}{int(gv*f):02x}{int(bv*f):02x}"
        except Exception:
            return h

    def spin(self, callback=None):
        if self.spinning or not self.items:
            return
        self.spinning    = True
        self.result_item = None
        self._animate(random.uniform(1080, 2520), 100, 0, callback)

    def _animate(self, total, steps, step, cb):
        if step >= steps:
            self.spinning = False
            self._resolve()
            if cb: cb(self.result_item)
            return
        self.angle_offset = (1 - (1 - step/steps)**3) * total % 360
        self.draw_wheel()
        self.after(32, lambda: self._animate(total, steps, step+1, cb))

    def _resolve(self):
        n = len(self.items)
        if not n:
            self.result_item = None
            return
        sa = 360.0 / n
        rel = (self.POINTER_ANGLE - self.angle_offset) % 360
        self.result_item = self.items[int(rel / sa) % n]

    def highlight_winner(self):
        if not self.result_item or self.result_item not in self.items:
            return
        idx = self.items.index(self.result_item)
        n   = len(self.items)
        sa  = 360.0 / n
        cx, cy, r = self.cx, self.cy, self.r
        start = self.angle_offset + idx * sa
        self.create_arc(cx-r, cy-r, cx+r, cy+r,
                        start=start, extent=sa,
                        fill="#ffffff", outline=ACCENT, width=3)
        mid = math.radians(start + sa / 2)
        tx  = cx + r * 0.64 * math.cos(mid)
        ty  = cy - r * 0.64 * math.sin(mid)
        fsize = max(7, min(14, int(r * 0.10 - n * 0.06)))
        label = self.result_item.split()[-1] if len(self.result_item) > 11 else self.result_item
        self.create_text(tx, ty, text=label,
                         font=("Arial", fsize, "bold"),
                         fill="#000000", angle=-(start + sa / 2))
        self._draw_pointer()

    def update_items(self, items, colors=None):
        self.items        = list(items)
        if colors: self.colors = colors
        self.angle_offset = 0.0
        self.draw_wheel()


# ─────────────────────────────────────────────
#  BASE SCREEN — shared resize pattern
# ─────────────────────────────────────────────
class BaseScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_DARK)
        self._s = Scale(1400, 900)
        self.bind("<Configure>", self._on_resize)

    def _on_resize(self, e):
        if e.width < 50: return
        self._rebuild(e.width, e.height)

    def _rebuild(self, w, h):
        pass  # override in subclass

    def _lbl(self, parent, text, size, bold=False, fg=TXT_W, **kw):
        font = ("Arial", self._s.font(size), "bold" if bold else "normal")
        return tk.Label(parent, text=text, font=font, bg=parent["bg"], fg=fg, **kw)

    def _btn(self, parent, text, cmd, bg="#00aa44", size=13, **kw):
        s = self._s
        return tk.Button(parent, text=text, command=cmd,
                         font=("Arial", s.font(size), "bold"),
                         bg=bg, fg="white", relief="flat",
                         activebackground=bg, **kw)


# ─────────────────────────────────────────────
#  PHASE 1 — SETUP
# ─────────────────────────────────────────────
class PlayerSetupScreen(BaseScreen):
    def __init__(self, parent, on_complete):
        super().__init__(parent)
        self.on_complete   = on_complete
        self._entries_data = [f"Player {i+1}" for i in range(NUM_PLAYERS)]

    def _rebuild(self, w, h):
        for c in self.winfo_children(): c.destroy()
        s = self._s = Scale(w, h)

        tk.Label(self, text="⚽  FIFA WORLD CUP 2026",
                 font=("Arial", s.font(32), "bold"),
                 bg=BG_DARK, fg=ACCENT).pack(pady=(s.pad(40), s.pad(6)))
        tk.Label(self, text="Sweepstakes Draw Simulator",
                 font=("Arial", s.font(16)),
                 bg=BG_DARK, fg=TXT_D).pack(pady=(0, s.pad(36)))

        card = tk.Frame(self, bg=BG_PANEL, padx=s.pad(50), pady=s.pad(36))
        card.pack()
        tk.Label(card, text="Enter the names of your 5 players:",
                 font=("Arial", s.font(15), "bold"),
                 bg=BG_PANEL, fg=TXT_W).pack(pady=(0, s.pad(18)))

        self.entries = []
        for i in range(NUM_PLAYERS):
            row = tk.Frame(card, bg=BG_PANEL)
            row.pack(fill="x", pady=s.pad(6))
            tk.Label(row, text=f"Player {i+1}",
                     font=("Arial", s.font(13), "bold"),
                     bg=BG_PANEL, fg=PLAYER_COLORS[i],
                     width=10, anchor="w").pack(side="left")
            e = tk.Entry(row, font=("Arial", s.font(13)),
                         bg="#252550", fg=TXT_W, insertbackground=TXT_W,
                         relief="flat", highlightbackground=PLAYER_COLORS[i],
                         highlightthickness=2, width=26)
            e.insert(0, self._entries_data[i])
            e.pack(side="left", padx=(s.pad(10), 0), ipady=s.pad(7))
            self.entries.append(e)

        tk.Button(self, text="🎲  Start Draw",
                  font=("Arial", s.font(16), "bold"),
                  bg="#00aa44", fg="white", activebackground="#00cc55",
                  relief="flat", padx=s.pad(34), pady=s.pad(12),
                  command=self._submit).pack(pady=s.pad(36))

    def _submit(self):
        names = [e.get().strip() or f"Player {i+1}" for i, e in enumerate(self.entries)]
        self.on_complete(names)


# ─────────────────────────────────────────────
#  PHASE 2 — ORDER DRAW
# ─────────────────────────────────────────────
class OrderDrawScreen(BaseScreen):
    def __init__(self, parent, players, on_complete):
        super().__init__(parent)
        self.players     = list(players)
        self.remaining   = list(players)
        self.order       = []
        self.on_complete = on_complete
        self.wheel       = None
        self.spin_btn    = None
        self.result_var  = tk.StringVar(value="Spin to draw the pick order!")

    def _rebuild(self, w, h):
        for c in self.winfo_children(): c.destroy()
        s  = self._s = Scale(w, h)
        ws = s.wheel_size(w, h)

        tk.Label(self, text="🎲  STEP 1 — Draw Player Order",
                 font=("Arial", s.font(22), "bold"),
                 bg=BG_DARK, fg=ACCENT).pack(anchor="w", padx=s.pad(30),
                                              pady=(s.pad(18), s.pad(4)))
        tk.Label(self, text="Spin to determine who picks first!",
                 font=("Arial", s.font(13)), bg=BG_DARK, fg=TXT_D).pack(
                     anchor="w", padx=s.pad(30), pady=(0, s.pad(14)))

        body = tk.Frame(self, bg=BG_DARK)
        body.pack(fill="both", expand=True, padx=s.pad(30), pady=(0, s.pad(20)))
        body.columnconfigure(0, weight=0)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        left = tk.Frame(body, bg=BG_DARK)
        left.grid(row=0, column=0, sticky="n", padx=(0, s.pad(40)))

        colors     = [PLAYER_COLORS[self.players.index(p)] for p in self.remaining]
        self.wheel = SpinWheel(left, self.remaining, colors=colors, size=ws)
        self.wheel.pack()

        tk.Label(left, textvariable=self.result_var,
                 font=("Arial", s.font(14), "bold"),
                 bg=BG_DARK, fg="#FFD700", wraplength=ws).pack(pady=s.pad(8))

        btn_row = tk.Frame(left, bg=BG_DARK)
        btn_row.pack(pady=s.pad(6))
        self.spin_btn = tk.Button(btn_row, text="🎰  SPIN",
                                  font=("Arial", s.font(16), "bold"),
                                  bg="#00aa44", fg="white",
                                  activebackground="#00cc55", relief="flat",
                                  padx=s.pad(30), pady=s.pad(12),
                                  command=self._spin)
        self.spin_btn.pack(side="left", padx=s.pad(8))
        tk.Button(btn_row, text="⚡  Complete All",
                  font=("Arial", s.font(12)), bg="#334466", fg="white",
                  activebackground="#445577", relief="flat",
                  padx=s.pad(18), pady=s.pad(12),
                  command=self._complete_all).pack(side="left", padx=s.pad(8))

        right = tk.Frame(body, bg=BG_PANEL, padx=s.pad(28), pady=s.pad(24))
        right.grid(row=0, column=1, sticky="nsew")
        tk.Label(right, text="DRAFT ORDER",
                 font=("Arial", s.font(14), "bold"),
                 bg=BG_PANEL, fg=TXT_D).pack(anchor="w", pady=(0, s.pad(14)))
        self.order_frame = tk.Frame(right, bg=BG_PANEL)
        self.order_frame.pack(fill="both", expand=True)
        self._refresh_order()

    def _spin(self):
        if not self.remaining or not self.wheel or self.wheel.spinning: return
        self.spin_btn.config(state="disabled")
        self.wheel.spin(callback=self._done)

    def _complete_all(self):
        if not self.remaining: return
        pool = list(self.remaining)
        random.shuffle(pool)
        for p in pool:
            self.order.append(p)
            self.remaining.remove(p)
        self._refresh_order()
        self.result_var.set("🎉  Order complete!")
        self.after(400, lambda: self.on_complete(self.order))

    def _done(self, player):
        self.wheel.highlight_winner()
        self.order.append(player)
        self.remaining.remove(player)
        self.result_var.set(f"🎉  Pick #{len(self.order)}: {player}")
        self._refresh_order()
        if not self.remaining:
            self.spin_btn.config(text="▶  Continue to Picks", bg="#0055cc",
                                 state="normal",
                                 command=lambda: self.on_complete(self.order))
        else:
            self.wheel.update_items(self.remaining,
                colors=[PLAYER_COLORS[self.players.index(p)] for p in self.remaining])
            self.after(600, lambda: self.spin_btn.config(state="normal"))

    def _refresh_order(self):
        for w in self.order_frame.winfo_children(): w.destroy()
        s = self._s
        for i in range(NUM_PLAYERS):
            row = tk.Frame(self.order_frame, bg=BG_PANEL)
            row.pack(fill="x", pady=s.pad(6))
            if i < len(self.order):
                p     = self.order[i]
                color = PLAYER_COLORS[self.players.index(p)]
                lbl   = p
            else:
                color = TXT_D
                lbl   = "— TBD —"
            tk.Label(row, text=f"#{i+1}", font=("Arial", s.font(15), "bold"),
                     bg=BG_PANEL, fg=color, width=4).pack(side="left")
            tk.Label(row, text=lbl, font=("Arial", s.font(15),
                     "italic" if lbl == "— TBD —" else "normal"),
                     bg=BG_PANEL, fg=color if lbl != "— TBD —" else TXT_D
                     ).pack(side="left", padx=s.pad(8))


# ─────────────────────────────────────────────
#  PHASE 3 — FREE PICK
# ─────────────────────────────────────────────
class FreePickScreen(BaseScreen):
    def __init__(self, parent, draft_order, on_complete):
        super().__init__(parent)
        self.draft_order = draft_order
        self.on_complete = on_complete
        self.available   = list(ALL_TEAMS)
        self.picks       = {}
        self.current_idx = 0

    def _rebuild(self, w, h):
        for c in self.winfo_children(): c.destroy()
        s = self._s = Scale(w, h)

        tk.Label(self, text="🏆  STEP 2 — Free Pick Round",
                 font=("Arial", s.font(22), "bold"),
                 bg=BG_DARK, fg=ACCENT).pack(pady=(s.pad(22), s.pad(4)))
        self.subtitle = tk.Label(self, text="",
                                 font=("Arial", s.font(14)),
                                 bg=BG_DARK, fg=TXT_D)
        self.subtitle.pack(pady=(0, s.pad(14)))

        mid  = tk.Frame(self, bg=BG_DARK)
        mid.pack(fill="both", expand=True, padx=s.pad(30), pady=(0, s.pad(20)))

        left = tk.Frame(mid, bg=BG_PANEL, padx=s.pad(14), pady=s.pad(14))
        left.pack(side="left", fill="both", expand=True)
        tk.Label(left, text="SELECT YOUR TEAM",
                 font=("Arial", s.font(12), "bold"),
                 bg=BG_PANEL, fg=TXT_D).pack(anchor="w", pady=(0, s.pad(8)))

        sr = tk.Frame(left, bg=BG_PANEL)
        sr.pack(fill="x", pady=(0, s.pad(8)))
        tk.Label(sr, text="🔍", bg=BG_PANEL, fg=TXT_D,
                 font=("Arial", s.font(13))).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self._filter())
        tk.Entry(sr, textvariable=self.search_var,
                 font=("Arial", s.font(13)), bg="#252550", fg=TXT_W,
                 insertbackground=TXT_W, relief="flat",
                 highlightbackground=ACCENT, highlightthickness=1).pack(
                     side="left", fill="x", expand=True,
                     padx=s.pad(8), ipady=s.pad(6))

        lf = tk.Frame(left, bg=BG_PANEL)
        lf.pack(fill="both", expand=True)
        sb = tk.Scrollbar(lf)
        sb.pack(side="right", fill="y")
        self.listbox = tk.Listbox(lf, font=("Arial", s.font(13)),
                                  bg="#1a1a35", fg=TXT_W,
                                  selectbackground=ACCENT,
                                  selectforeground="#000000",
                                  relief="flat", highlightthickness=0,
                                  yscrollcommand=sb.set)
        self.listbox.pack(side="left", fill="both", expand=True)
        sb.config(command=self.listbox.yview)

        tk.Button(left, text="✅  Confirm Pick",
                  font=("Arial", s.font(14), "bold"),
                  bg="#00aa44", fg="white", activebackground="#00cc55",
                  relief="flat", padx=s.pad(18), pady=s.pad(10),
                  command=self._confirm).pack(pady=s.pad(12))

        right = tk.Frame(mid, bg=BG_PANEL, padx=s.pad(20), pady=s.pad(20))
        right.pack(side="left", fill="y", padx=(s.pad(16), 0))
        tk.Label(right, text="PICKS SO FAR",
                 font=("Arial", s.font(12), "bold"),
                 bg=BG_PANEL, fg=TXT_D).pack(anchor="w", pady=(0, s.pad(10)))
        self.picks_frame = tk.Frame(right, bg=BG_PANEL)
        self.picks_frame.pack(fill="both", expand=True)

        self._refresh_state()

    def _refresh_state(self):
        if self.current_idx >= NUM_PLAYERS:
            self.on_complete(self.picks, self.available)
            return
        player = self.draft_order[self.current_idx]
        self.subtitle.config(
            text=f"Pick #{self.current_idx+1}:  {player}  — choose your team!",
            fg=PLAYER_COLORS[self.current_idx % len(PLAYER_COLORS)])
        self._populate(self.available)
        self._refresh_picks()

    def _filter(self):
        q = self.search_var.get().lower()
        self._populate([t for t in self.available if q in t.lower()])

    def _populate(self, teams):
        self.listbox.delete(0, tk.END)
        for t in teams:
            self.listbox.insert(tk.END, f"  {t}")

    def _confirm(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a team!")
            return
        raw  = self.listbox.get(sel[0]).strip()
        team = next((t for t in self.available if t in raw), None)
        if not team: return
        player = self.draft_order[self.current_idx]
        self.picks[player] = [team]
        self.available.remove(team)
        self.search_var.set("")
        self.current_idx += 1
        self._refresh_state()

    def _refresh_picks(self):
        for w in self.picks_frame.winfo_children(): w.destroy()
        s = self._s
        for i, p in enumerate(self.draft_order):
            row = tk.Frame(self.picks_frame, bg=BG_PANEL)
            row.pack(fill="x", pady=s.pad(5))
            tk.Label(row, text=p, font=("Arial", s.font(12), "bold"),
                     bg=BG_PANEL, fg=PLAYER_COLORS[i % len(PLAYER_COLORS)],
                     anchor="w").pack(anchor="w")
            if p in self.picks:
                tk.Label(row, text=f"  ✅ {self.picks[p][0]}",
                         font=("Arial", s.font(11)),
                         bg=BG_PANEL, fg=TXT_W, anchor="w").pack(anchor="w")
            else:
                tk.Label(row, text="  — pending —",
                         font=("Arial", s.font(11), "italic"),
                         bg=BG_PANEL, fg=TXT_D, anchor="w").pack(anchor="w")


# ─────────────────────────────────────────────
#  SHARED SCROLLABLE RESULTS PANEL
# ─────────────────────────────────────────────
def build_results_panel(parent, draft_order, player_teams, s, teams_per_player):
    """Builds a 3-col scrollable card grid. Returns the inner frame."""
    rc = tk.Frame(parent, bg=BG_DARK)
    rc.pack(fill="both", expand=True)
    scroll = tk.Scrollbar(rc)
    scroll.pack(side="right", fill="y")
    canvas = tk.Canvas(rc, bg=BG_DARK, yscrollcommand=scroll.set,
                       highlightthickness=0)
    canvas.pack(side="left", fill="both", expand=True)
    scroll.config(command=canvas.yview)
    inner = tk.Frame(canvas, bg=BG_DARK)
    canvas.create_window((0, 0), window=inner, anchor="nw")
    inner.bind("<Configure>",
               lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind_all("<MouseWheel>",
                    lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))
    _populate_cards(inner, draft_order, player_teams, s, teams_per_player)
    return inner, canvas


def _populate_cards(inner, draft_order, player_teams, s, teams_per_player):
    for w in inner.winfo_children(): w.destroy()
    cols = 3
    for i, player in enumerate(draft_order):
        color = PLAYER_COLORS[i % len(PLAYER_COLORS)]
        teams = player_teams.get(player, [])
        card  = tk.Frame(inner, bg=BG_CARD,
                         highlightbackground=color, highlightthickness=2)
        card.grid(row=i//cols, column=i%cols,
                  padx=s.pad(10), pady=s.pad(10), sticky="nsew")
        hdr = tk.Frame(card, bg=color)
        hdr.pack(fill="x")
        tk.Label(hdr, text=f"  {player}",
                 font=("Arial", s.font(13), "bold"),
                 bg=color, fg="#111111", anchor="w",
                 padx=s.pad(6), pady=s.pad(8)).pack(fill="x")
        for j, team in enumerate(teams):
            bg_a = "#1e1e3a" if j % 2 == 0 else BG_CARD
            tk.Label(card, text=f"  {team}",
                     font=("Segoe UI Emoji", s.font(11)),
                     bg=bg_a, fg=team_pot_color(team), anchor="w",
                     padx=s.pad(4), pady=s.pad(5)).pack(fill="x")
        for _ in range(teams_per_player - len(teams)):
            tk.Label(card, text="  — TBD —",
                     font=("Arial", s.font(11), "italic"),
                     bg=BG_CARD, fg=TXT_D, anchor="w",
                     padx=s.pad(4), pady=s.pad(5)).pack(fill="x")
    for c in range(cols):
        inner.columnconfigure(c, weight=1, minsize=s.pad(180))


# ─────────────────────────────────────────────
#  PHASE 4 — SPIN DRAW
# ─────────────────────────────────────────────
class SpinDrawScreen(BaseScreen):
    def __init__(self, parent, draft_order, player_teams, remaining, on_complete):
        super().__init__(parent)
        self.draft_order  = draft_order
        self.player_teams = {p: list(t) for p, t in player_teams.items()}
        self.remaining    = list(remaining)
        random.shuffle(self.remaining)
        self.on_complete  = on_complete
        self.wheel        = None
        self.spin_btn     = None
        self.result_var   = tk.StringVar(value="Press SPIN to draw the next team!")
        self.subtitle_var = tk.StringVar(value="")
        self._inner       = None

        # Exactly 45 draws — one per queue slot, bonus 3 left untouched
        total      = NUM_PLAYERS * TEAMS_PER_PLAYER
        self.queue = []
        while len(self.queue) < total:
            for p in self.draft_order:
                if len(self.queue) < total:
                    self.queue.append(p)
        self.queue_idx = 0

    def _rebuild(self, w, h):
        for c in self.winfo_children(): c.destroy()
        s  = self._s = Scale(w, h)
        ws = s.wheel_size(w, h)

        hdr = tk.Frame(self, bg=BG_DARK)
        hdr.pack(fill="x", padx=s.pad(30), pady=(s.pad(16), 0))
        tk.Label(hdr, text="🎰  STEP 3 — Spin Draw Remaining Teams",
                 font=("Arial", s.font(22), "bold"),
                 bg=BG_DARK, fg=ACCENT).pack(side="left")
        tk.Label(hdr, textvariable=self.subtitle_var,
                 font=("Arial", s.font(13), "bold"),
                 bg=BG_DARK, fg="#FFD700").pack(side="right")

        body = tk.Frame(self, bg=BG_DARK)
        body.pack(fill="both", expand=True, padx=s.pad(30), pady=s.pad(14))
        body.columnconfigure(0, weight=0, minsize=ws+s.pad(20))
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        left = tk.Frame(body, bg=BG_DARK)
        left.grid(row=0, column=0, sticky="n", padx=(0, s.pad(40)))
        self.wheel_frame = tk.Frame(left, bg=BG_DARK)
        self.wheel_frame.pack()
        self._ws = ws
        self._build_wheel()

        tk.Label(left, textvariable=self.result_var,
                 font=("Arial", s.font(14), "bold"),
                 bg=BG_DARK, fg="#FFD700", wraplength=ws).pack(pady=s.pad(10))

        btn_row = tk.Frame(left, bg=BG_DARK)
        btn_row.pack(pady=s.pad(6))
        self.spin_btn = tk.Button(btn_row, text="🎰  SPIN",
                                  font=("Arial", s.font(16), "bold"),
                                  bg="#00aa44", fg="white",
                                  activebackground="#00cc55", relief="flat",
                                  padx=s.pad(30), pady=s.pad(12),
                                  command=self._spin)
        self.spin_btn.pack(side="left", padx=s.pad(8))
        for txt, cmd, bg in [("⏭  Auto Draw All", self._auto_all, "#334466"),
                              ("⚡  Complete All",  self._complete_all, "#553366")]:
            tk.Button(btn_row, text=txt, command=cmd,
                      font=("Arial", s.font(12)), bg=bg, fg="white",
                      activebackground=bg, relief="flat",
                      padx=s.pad(18), pady=s.pad(12)).pack(
                          side="left", padx=s.pad(8))

        right_outer = tk.Frame(body, bg=BG_DARK)
        right_outer.grid(row=0, column=1, sticky="nsew")
        tk.Label(right_outer, text="SWEEPSTAKES RESULTS",
                 font=("Arial", s.font(13), "bold"),
                 bg=BG_DARK, fg=TXT_D).pack(anchor="w", pady=(s.pad(4), s.pad(8)))

        self._inner, self._canvas = build_results_panel(
            right_outer, self.draft_order, self.player_teams, s, TEAMS_PER_PLAYER)

        self._update_subtitle()

    def _build_wheel(self):
        for w in self.wheel_frame.winfo_children(): w.destroy()
        self.wheel = SpinWheel(self.wheel_frame, self.remaining,
                               [team_pot_color(t) for t in self.remaining],
                               size=self._ws)
        self.wheel.pack()

    def _update_subtitle(self):
        if self.queue_idx < len(self.queue):
            p = self.queue[self.queue_idx]
            self.subtitle_var.set(
                f"Drawing for:  {p}  (Pick #{len(self.player_teams[p])+1})")

    def _assign(self, team):
        """Assign team to current queue player, advance index."""
        player = self.queue[self.queue_idx]
        self.player_teams[player].append(team)
        self.remaining.remove(team)
        self.queue_idx += 1
        self.result_var.set(f"✅  {team}  →  {player}")
        _populate_cards(self._inner, self.draft_order,
                        self.player_teams, self._s, TEAMS_PER_PLAYER)

    def _spin(self):
        if (not self.remaining or not self.wheel or
                self.wheel.spinning or self.queue_idx >= len(self.queue)):
            return
        self.spin_btn.config(state="disabled")
        self.wheel.spin(callback=self._done)

    def _done(self, team):
        self.wheel.highlight_winner()
        self._assign(team)
        if self.queue_idx >= len(self.queue):
            self._finish(); return
        self._update_subtitle()
        self.after(500, self._build_wheel)
        self.after(650, lambda: self.spin_btn.config(state="normal"))

    def _auto_all(self):
        if self.queue_idx >= len(self.queue): return
        self.spin_btn.config(state="disabled")
        self._auto_step()

    def _auto_step(self):
        if self.queue_idx >= len(self.queue):
            self._finish(); return
        self._build_wheel()
        self.after(150, lambda: self.wheel.spin(callback=self._auto_done))

    def _auto_done(self, team):
        self.wheel.highlight_winner()
        self._assign(team)
        if self.queue_idx >= len(self.queue):
            self._finish()
        else:
            self._update_subtitle()
            self.after(650, self._auto_step)

    def _complete_all(self):
        if self.queue_idx >= len(self.queue): return
        pool = list(self.remaining)
        random.shuffle(pool)
        for team in pool:
            if self.queue_idx >= len(self.queue): break
            self._assign(team)
        self.result_var.set("⚡  45 teams assigned — on to the bonus round!")
        self.after(600, lambda: self.on_complete(self.player_teams))

    def _finish(self):
        if self.spin_btn:
            self.spin_btn.config(state="disabled",
                                 text="✅ Draw Complete!", bg="#336633")
        self.subtitle_var.set("✅ 45 teams drawn — Bonus Round next!")
        self.on_complete(self.player_teams)


# ─────────────────────────────────────────────
#  PHASE 4b — BONUS SPIN
# ─────────────────────────────────────────────
class BonusSpinScreen(BaseScreen):
    def __init__(self, parent, draft_order, player_teams, bonus_teams, on_complete):
        super().__init__(parent)
        self.draft_order       = draft_order
        self.player_teams      = {p: list(t) for p, t in player_teams.items()}
        self.bonus_teams       = list(bonus_teams)
        self.on_complete       = on_complete
        self.remaining_players = list(draft_order)
        self.bonus_winners     = []
        self.current_bonus_idx = 0
        self.wheel             = None
        self.spin_btn          = None
        self.result_var        = tk.StringVar(value="Spin to award the bonus teams!")
        self.subtitle_var      = tk.StringVar(value="")

    def _rebuild(self, w, h):
        for c in self.winfo_children(): c.destroy()
        s  = self._s = Scale(w, h)
        ws = s.wheel_size(w, h)

        hdr = tk.Frame(self, bg=BG_DARK)
        hdr.pack(fill="x", padx=s.pad(30), pady=(s.pad(16), 0))
        tk.Label(hdr, text="🎁  BONUS ROUND — Extra Team Draw",
                 font=("Arial", s.font(22), "bold"),
                 bg=BG_DARK, fg="#FFD700").pack(side="left")
        tk.Label(hdr, textvariable=self.subtitle_var,
                 font=("Arial", s.font(13), "bold"),
                 bg=BG_DARK, fg=ACCENT).pack(side="right")
        tk.Label(self,
                 text=f"48 teams ÷ 5 players = 9 each, with {BONUS_SLOTS} left over."
                      f"  Spin to see who gets the bonus teams!",
                 font=("Arial", s.font(12)), bg=BG_DARK, fg=TXT_D).pack(
                     anchor="w", padx=s.pad(30), pady=(s.pad(6), s.pad(14)))

        body = tk.Frame(self, bg=BG_DARK)
        body.pack(fill="both", expand=True, padx=s.pad(30), pady=(0, s.pad(20)))
        body.columnconfigure(0, weight=0, minsize=ws+s.pad(20))
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        left = tk.Frame(body, bg=BG_DARK)
        left.grid(row=0, column=0, sticky="n", padx=(0, s.pad(40)))
        self.wheel_frame = tk.Frame(left, bg=BG_DARK)
        self.wheel_frame.pack()
        self._ws = ws
        self._build_wheel()

        tk.Label(left, textvariable=self.result_var,
                 font=("Arial", s.font(14), "bold"),
                 bg=BG_DARK, fg="#FFD700", wraplength=ws).pack(pady=s.pad(10))

        btn_row = tk.Frame(left, bg=BG_DARK)
        btn_row.pack(pady=s.pad(6))
        self.spin_btn = tk.Button(btn_row, text="🎰  SPIN",
                                  font=("Arial", s.font(16), "bold"),
                                  bg="#00aa44", fg="white",
                                  activebackground="#00cc55", relief="flat",
                                  padx=s.pad(30), pady=s.pad(12),
                                  command=self._spin)
        self.spin_btn.pack(side="left", padx=s.pad(8))
        tk.Button(btn_row, text="⚡  Complete All",
                  font=("Arial", s.font(12)), bg="#553366", fg="white",
                  activebackground="#664477", relief="flat",
                  padx=s.pad(18), pady=s.pad(12),
                  command=self._complete_all).pack(side="left", padx=s.pad(8))

        right = tk.Frame(body, bg=BG_PANEL, padx=s.pad(28), pady=s.pad(24))
        right.grid(row=0, column=1, sticky="nsew")
        tk.Label(right, text="BONUS TEAM AWARDS",
                 font=("Arial", s.font(14), "bold"),
                 bg=BG_PANEL, fg=TXT_D).pack(anchor="w", pady=(0, s.pad(14)))
        self.bonus_frame = tk.Frame(right, bg=BG_PANEL)
        self.bonus_frame.pack(fill="both", expand=True)

        self._update_subtitle()
        self._refresh_bonus_panel()

    def _build_wheel(self):
        for w in self.wheel_frame.winfo_children(): w.destroy()
        colors = [PLAYER_COLORS[self.draft_order.index(p)]
                  for p in self.remaining_players]
        self.wheel = SpinWheel(self.wheel_frame, self.remaining_players,
                               colors=colors, size=self._ws)
        self.wheel.pack()

    def _update_subtitle(self):
        i = self.current_bonus_idx
        if i < len(self.bonus_teams):
            self.subtitle_var.set(
                f"Bonus #{i+1} of {len(self.bonus_teams)}:  {self.bonus_teams[i]}")

    def _spin(self):
        if (not self.remaining_players or not self.wheel or
                self.wheel.spinning or
                self.current_bonus_idx >= len(self.bonus_teams)):
            return
        self.spin_btn.config(state="disabled")
        self.wheel.spin(callback=self._done)

    def _done(self, player):
        self.wheel.highlight_winner()
        team = self.bonus_teams[self.current_bonus_idx]
        self.player_teams[player].append(team)
        self.bonus_winners.append((player, team))
        self.remaining_players.remove(player)
        self.current_bonus_idx += 1
        self.result_var.set(f"🎁  {team}  →  {player}")
        self._refresh_bonus_panel()
        if self.current_bonus_idx >= len(self.bonus_teams):
            self._finish(); return
        self._update_subtitle()
        self.after(600, self._safe_rebuild)

    def _safe_rebuild(self):
        if self.current_bonus_idx >= len(self.bonus_teams):
            return
        self._build_wheel()
        if self.spin_btn and self.spin_btn.winfo_exists():
            self.spin_btn.config(state="normal")


    def _complete_all(self):
        if not self.remaining_players or self.current_bonus_idx >= len(self.bonus_teams):
            return
        pool = list(self.remaining_players)
        random.shuffle(pool)
        while self.current_bonus_idx < len(self.bonus_teams) and pool:
            player = pool.pop(0)
            team   = self.bonus_teams[self.current_bonus_idx]
            self.player_teams[player].append(team)
            self.bonus_winners.append((player, team))
            self.remaining_players.remove(player)
            self.current_bonus_idx += 1
        self.result_var.set("⚡  Bonus teams assigned!")
        self._refresh_bonus_panel()
        self._finish()

    def _refresh_bonus_panel(self):
        for w in self.bonus_frame.winfo_children(): w.destroy()
        s = self._s
        for i, team in enumerate(self.bonus_teams):
            row = tk.Frame(self.bonus_frame, bg=BG_PANEL)
            row.pack(fill="x", pady=s.pad(8))
            tk.Label(row, text=f"🎁 Bonus #{i+1}",
                     font=("Arial", s.font(12), "bold"),
                     bg=BG_PANEL, fg=TXT_D, width=12, anchor="w").pack(side="left")
            tk.Label(row, text=team, font=("Arial", s.font(12)),
                     bg=BG_PANEL, fg=team_pot_color(team),
                     anchor="w").pack(side="left", padx=s.pad(8))
            if i < len(self.bonus_winners):
                wp     = self.bonus_winners[i][0]
                pcolor = PLAYER_COLORS[self.draft_order.index(wp)]
                tk.Label(row, text=f"→  {wp}  🎉",
                         font=("Arial", s.font(12), "bold"),
                         bg=BG_PANEL, fg=pcolor, anchor="w").pack(
                             side="left", padx=s.pad(8))
            else:
                tk.Label(row, text="→  TBD",
                         font=("Arial", s.font(12), "italic"),
                         bg=BG_PANEL, fg=TXT_D, anchor="w").pack(
                             side="left", padx=s.pad(8))

        tk.Frame(self.bonus_frame, bg=TXT_D, height=1).pack(fill="x", pady=s.pad(16))
        tk.Label(self.bonus_frame, text="CURRENT TEAM COUNTS",
                 font=("Arial", s.font(11), "bold"),
                 bg=BG_PANEL, fg=TXT_D).pack(anchor="w", pady=(0, s.pad(8)))
        for i, player in enumerate(self.draft_order):
            row = tk.Frame(self.bonus_frame, bg=BG_PANEL)
            row.pack(fill="x", pady=s.pad(4))
            tk.Label(row, text=player, font=("Arial", s.font(12), "bold"),
                     bg=BG_PANEL, fg=PLAYER_COLORS[i],
                     width=16, anchor="w").pack(side="left")
            tk.Label(row, text=f"{len(self.player_teams.get(player,[]))} teams",
                     font=("Arial", s.font(12)),
                     bg=BG_PANEL, fg=TXT_W, anchor="w").pack(side="left")

    def _finish(self):
        if self.spin_btn:
            self.spin_btn.config(state="disabled",
                                 text="✅ Bonus Complete!", bg="#336633")
        self.subtitle_var.set("🏆 All bonus teams awarded!")
        self.on_complete(self.player_teams)


# ─────────────────────────────────────────────
#  PHASE 5 — FINAL RESULTS
# ─────────────────────────────────────────────
class FinalResultsScreen(BaseScreen):
    def __init__(self, parent, draft_order, player_teams, on_restart):
        super().__init__(parent)
        self.draft_order  = draft_order
        self.player_teams = player_teams
        self.on_restart   = on_restart

    def _rebuild(self, w, h):
        for c in self.winfo_children(): c.destroy()
        s = self._s = Scale(w, h)

        tk.Label(self, text="🏆  FINAL SWEEPSTAKES RESULTS",
                 font=("Arial", s.font(26), "bold"),
                 bg=BG_DARK, fg=ACCENT).pack(pady=(s.pad(28), s.pad(4)))
        tk.Label(self, text="FIFA World Cup 2026 — Good luck everyone!",
                 font=("Arial", s.font(14)),
                 bg=BG_DARK, fg=TXT_D).pack(pady=(0, s.pad(20)))

        cf = tk.Frame(self, bg=BG_DARK)
        cf.pack(fill="both", expand=True, padx=s.pad(30))

        scroll = tk.Scrollbar(cf)
        scroll.pack(side="right", fill="y")
        canvas = tk.Canvas(cf, bg=BG_DARK, yscrollcommand=scroll.set,
                           highlightthickness=0)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.config(command=canvas.yview)
        inner = tk.Frame(canvas, bg=BG_DARK)
        canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind_all("<MouseWheel>",
                        lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

        cols = 3
        for i, player in enumerate(self.draft_order):
            color = PLAYER_COLORS[i % len(PLAYER_COLORS)]
            teams = self.player_teams.get(player, [])
            card  = tk.Frame(inner, bg=BG_CARD,
                             highlightbackground=color, highlightthickness=2)
            card.grid(row=i//cols, column=i%cols,
                      padx=s.pad(10), pady=s.pad(10), sticky="nsew")
            hdr = tk.Frame(card, bg=color)
            hdr.pack(fill="x")
            tk.Label(hdr, text=f"  🎽 {player}",
                     font=("Arial", s.font(14), "bold"),
                     bg=color, fg="#111111", anchor="w",
                     padx=s.pad(6), pady=s.pad(9)).pack(fill="x")
            tk.Label(hdr, text=f"  {len(teams)} teams",
                     font=("Arial", s.font(10)), bg=color, fg="#333333",
                     anchor="w", padx=s.pad(6)).pack(fill="x")
            for j, team in enumerate(teams):
                bg_a = "#1e1e3a" if j % 2 == 0 else BG_CARD
                row  = tk.Frame(card, bg=bg_a)
                row.pack(fill="x")
                tk.Label(row, text=f"  {team}",
                         font=("Segoe UI Emoji", s.font(12)),
                         bg=bg_a, fg=team_pot_color(team), anchor="w",
                         padx=s.pad(4), pady=s.pad(6)).pack(side="left")
                p = pot_of(team)
                if p:
                    tk.Label(row, text=f"{p}  ",
                             font=("Arial", s.font(9)),
                             bg=bg_a, fg=TXT_D, anchor="e").pack(side="right")
        for c in range(cols):
            inner.columnconfigure(c, weight=1, minsize=s.pad(200))

        tk.Button(self, text="🔄  New Draw",
                  font=("Arial", s.font(14), "bold"),
                  bg="#553333", fg="white", activebackground="#664444",
                  relief="flat", padx=s.pad(26), pady=s.pad(11),
                  command=self.on_restart).pack(pady=s.pad(24))


# ─────────────────────────────────────────────
#  MAIN APP
# ─────────────────────────────────────────────
class WorldCupSweepstakesApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("⚽ FIFA World Cup 2026 — Sweepstakes")
        self.configure(bg=BG_DARK)
        self.geometry("1400x900")
        self.minsize(900, 600)
        self.resizable(True, True)
        self._show_setup()

    def _clear(self):
        for w in self.winfo_children(): w.destroy()

    def _show_setup(self):
        self._clear()
        PlayerSetupScreen(self, on_complete=self._show_order_draw
                          ).pack(fill="both", expand=True)

    def _show_order_draw(self, players):
        self._clear()
        OrderDrawScreen(self, players, on_complete=self._show_free_pick
                        ).pack(fill="both", expand=True)

    def _show_free_pick(self, draft_order):
        self._clear()
        FreePickScreen(self, draft_order, on_complete=self._show_spin_draw
                       ).pack(fill="both", expand=True)

    def _show_spin_draw(self, player_picks, remaining):
        self._clear()
        bonus_teams = random.sample(remaining, BONUS_SLOTS)
        spin_remaining = [t for t in remaining if t not in bonus_teams]
        SpinDrawScreen(self, list(player_picks.keys()), player_picks,
                    spin_remaining, on_complete=lambda pt: self._show_bonus_spin(pt, bonus_teams)
                    ).pack(fill="both", expand=True)

    def _show_bonus_spin(self, player_teams, bonus_teams):
        self._clear()
        BonusSpinScreen(self, list(player_teams.keys()), player_teams,
                        bonus_teams, on_complete=self._show_final
                        ).pack(fill="both", expand=True)



    def _show_final(self, player_teams):
        self._clear()
        FinalResultsScreen(self, list(player_teams.keys()), player_teams,
                           on_restart=self._show_setup
                           ).pack(fill="both", expand=True)


if __name__ == "__main__":
    app = WorldCupSweepstakesApp()
    app.mainloop()
