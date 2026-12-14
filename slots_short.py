from manim import *

# ───────────── CONFIGURATION VERTICALE 9:16 ─────────────
config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9
config.frame_height = 16
config.frame_rate = 60
config.background_color = "#0d1117"

# ───────────── PALETTE ─────────────
BG = "#0d1117"
FG = "#e6edf3"
MUTED = "#8b949e"
RED_BAD = "#f85149"
GREEN_OK = "#2ea043"
BLUE = "#58a6ff"
YELLOW_HL = "#d29922"

# Mesures réelles (CPython 3.13, 1 000 000 d'instances, tracemalloc)
RAM_AVANT = 88  # Mo  -> 88 octets / objet
RAM_APRES = 48  # Mo  -> 48 octets / objet
GAIN = "-45%"

CODE_FONT = 30   # >= 28
TITLE_FONT = 44  # >= 36
TEXT_FONT = 36

BAD_CODE = '''class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y'''

GOOD_CODE = '''class Point:
    __slots__ = ("x", "y")
    def __init__(self, x, y):
        self.x = x
        self.y = y'''


def make_code(src):
    return Code(
        code_string=src,
        language="python",
        formatter_style="monokai",
        background="window",
        add_line_numbers=False,
        background_config={
            "fill_color": "#161b22",
            "stroke_color": "#30363d",
            "stroke_width": 2,
            "corner_radius": 0.2,
        },
        paragraph_config={"font": "Monospace", "font_size": CODE_FONT},
    )


def line_highlight(code, idx, color, pad=0.12):
    """Rectangle semi-transparent couvrant toute la largeur du bloc."""
    line = code.code_lines[idx]
    width = code.code_lines.width + 2 * pad
    rect = Rectangle(
        width=width,
        height=line.height + 2 * pad,
        fill_color=color,
        fill_opacity=0.25,
        stroke_color=color,
        stroke_width=2,
    )
    rect.move_to(line).align_to(code.code_lines, LEFT).shift(LEFT * pad)
    return rect


def ram_bar(value, max_value, color, label, max_h=5.0):
    h = max_h * value / max_value
    bar = Rectangle(
        width=1.6, height=h, fill_color=color, fill_opacity=0.9, stroke_width=0
    )
    val = Text(f"{value} Mo", font_size=TEXT_FONT, color=color, weight=BOLD)
    val.next_to(bar, UP, buff=0.2)
    lab = Text(label, font_size=28, color=MUTED)
    lab.next_to(bar, DOWN, buff=0.25)
    return VGroup(bar, val, lab)


class SlotsShort(Scene):
    def construct(self):
        # ════════════════ 0-3s : HOOK ════════════════
        # [VOIX-OFF : "Tes objets Python dévorent ta RAM ? Voici pourquoi."]
        title = Text(
            "Tes objets Python\ndévorent ta RAM ?",
            font_size=TITLE_FONT,
            weight=BOLD,
            color=FG,
            line_spacing=0.9,
        ).to_edge(UP, buff=1.0)

        sub = Text("1 000 000 de Point(x, y)", font_size=30, color=MUTED)
        sub.next_to(title, DOWN, buff=0.4)

        # Jauge mémoire qui se remplit en rouge
        gauge_frame = RoundedRectangle(
            width=7, height=0.8, corner_radius=0.2,
            stroke_color="#30363d", stroke_width=3,
        ).move_to(UP * 1.5)
        gauge_fill = RoundedRectangle(
            width=0.01, height=0.7, corner_radius=0.18,
            fill_color=RED_BAD, fill_opacity=0.9, stroke_width=0,
        ).align_to(gauge_frame, LEFT).shift(RIGHT * 0.05).match_y(gauge_frame)
        gauge_lbl = Text(f"RAM : {RAM_AVANT} Mo", font_size=TEXT_FONT,
                         color=RED_BAD, weight=BOLD)
        gauge_lbl.next_to(gauge_frame, DOWN, buff=0.3)
        target_fill = gauge_fill.copy().stretch_to_fit_width(6.2)
        target_fill.align_to(gauge_fill, LEFT)

        self.play(Write(title), run_time=1.0)
        self.play(
            FadeIn(sub, shift=UP * 0.2),
            Create(gauge_frame),
            run_time=0.5,
        )
        self.add(gauge_fill)
        self.play(
            Transform(gauge_fill, target_fill),
            FadeIn(gauge_lbl),
            run_time=1.0,
            rate_func=rush_into,
        )
        self.play(Wiggle(gauge_lbl), run_time=0.5)
        # t ≈ 3.0s

        # ════════════════ 3-25s : TRANSFORMATION ════════════════
        # [VOIX-OFF : "Voici une classe Python tout à fait classique."]
        gauge = VGroup(gauge_frame, gauge_fill, gauge_lbl)
        self.play(FadeOut(gauge, shift=UP * 0.3), FadeOut(sub), run_time=0.5)

        bad = make_code(BAD_CODE).move_to(UP * 1.2)
        bad_tag = Text("AVANT", font_size=30, color=RED_BAD, weight=BOLD)
        bad_tag.next_to(bad, UP, buff=0.3).align_to(bad, LEFT)
        self.play(FadeIn(bad, shift=UP * 0.3), FadeIn(bad_tag), run_time=1.0)
        self.wait(1.0)
        # t ≈ 5.5s

        # [VOIX-OFF : "Problème : chaque instance stocke ses attributs
        #              dans un dictionnaire caché, le __dict__."]
        hl_attrs = VGroup(
            line_highlight(bad, 2, RED_BAD),
            line_highlight(bad, 3, RED_BAD),
        )
        self.play(FadeIn(hl_attrs), run_time=0.5)

        dict_box = VGroup(
            Text("obj.__dict__", font="Monospace", font_size=30, color=RED_BAD),
            Text('{"x": 1.5, "y": 2.5}', font="Monospace",
                 font_size=28, color=FG),
        ).arrange(DOWN, buff=0.25)
        dict_bg = SurroundingRectangle(
            dict_box, buff=0.3, corner_radius=0.15,
            color=RED_BAD, fill_color=RED_BAD, fill_opacity=0.08,
        )
        dict_grp = VGroup(dict_bg, dict_box).next_to(bad, DOWN, buff=1.0)
        arrow = Arrow(
            hl_attrs.get_bottom(), dict_grp.get_top(),
            color=RED_BAD, buff=0.15, stroke_width=5,
        )
        self.play(GrowArrow(arrow), FadeIn(dict_grp, shift=DOWN * 0.2),
                  run_time=1.0)
        self.wait(2.0)
        # t ≈ 9.0s

        # [VOIX-OFF : "Un dictionnaire par objet. Multiplié par un million...
        #              c'est de la mémoire gaspillée."]
        x_million = Text("x 1 000 000", font_size=TITLE_FONT,
                         color=RED_BAD, weight=BOLD)
        x_million.next_to(dict_grp, DOWN, buff=0.6)
        self.play(FadeIn(x_million, scale=1.5), run_time=0.6)
        self.play(Indicate(x_million, color=RED_BAD, scale_factor=1.15),
                  run_time=0.8)
        self.wait(2.6)
        # t ≈ 13.0s

        # [VOIX-OFF : "La solution : une seule ligne. __slots__."]
        self.play(
            FadeOut(VGroup(arrow, dict_grp, x_million, hl_attrs)),
            run_time=0.5,
        )
        good = make_code(GOOD_CODE).move_to(UP * 1.2)
        good_tag = Text("APRÈS", font_size=30, color=GREEN_OK, weight=BOLD)
        good_tag.next_to(good, UP, buff=0.3).align_to(good, LEFT)

        self.play(
            Transform(bad.background, good.background),
            TransformMatchingShapes(bad.code_lines, good.code_lines),
            ReplacementTransform(bad_tag, good_tag),
            run_time=2.0,
        )
        # Remplace proprement les objets intermédiaires par `good`
        self.remove(bad, bad.background, bad.code_lines,
                    good.background, good.code_lines)
        self.add(good)
        self.wait(0.5)
        # t ≈ 16.0s

        # [VOIX-OFF : "En déclarant __slots__, tu dis à Python :
        #              ces attributs, et rien d'autre."]
        hl_slots = line_highlight(good, 1, GREEN_OK)
        self.play(FadeIn(hl_slots), run_time=0.5)
        self.play(
            Indicate(good.code_lines[1], color=YELLOW_HL, scale_factor=1.08),
            run_time=1.0,
        )
        self.wait(1.5)
        # t ≈ 19.0s

        # [VOIX-OFF : "Plus de __dict__ : les valeurs sont rangées dans
        #              des cases fixes, directement dans l'objet."]
        slots_box = VGroup(
            *[
                VGroup(
                    RoundedRectangle(
                        width=2.4, height=1.1, corner_radius=0.12,
                        stroke_color=GREEN_OK, fill_color=GREEN_OK,
                        fill_opacity=0.12,
                    ),
                    Text(f"{n} = {v}", font="Monospace",
                         font_size=30, color=FG),
                )
                for n, v in (("x", "1.5"), ("y", "2.5"))
            ]
        ).arrange(RIGHT, buff=0.4)
        for cell in slots_box:
            cell[1].move_to(cell[0])
        slots_lbl = Text("Cases fixes, sans __dict__", font_size=30,
                         color=GREEN_OK)
        slots_grp = VGroup(slots_box, slots_lbl).arrange(DOWN, buff=0.35)
        slots_grp.next_to(good, DOWN, buff=1.0)
        no_dict = Text("obj.__dict__", font="Monospace",
                       font_size=30, color=MUTED)
        no_dict.next_to(slots_grp, DOWN, buff=0.6)
        cross = Cross(no_dict, stroke_color=RED_BAD, stroke_width=6)

        self.play(LaggedStart(*[GrowFromCenter(c) for c in slots_box],
                              lag_ratio=0.3), run_time=1.0)
        self.play(FadeIn(slots_lbl, shift=UP * 0.2), run_time=0.5)
        self.play(FadeIn(no_dict), run_time=0.4)
        self.play(Create(cross), run_time=0.6)
        self.wait(2.5)
        # t ≈ 24.0s

        self.play(
            FadeOut(VGroup(slots_grp, no_dict, cross, hl_slots, good_tag)),
            good.animate.next_to(title, DOWN, buff=0.5),
            run_time=1.0,
        )
        # t ≈ 25.0s

        # ════════════════ 25-35s : RÉSULTAT ════════════════
        # [VOIX-OFF : "Résultat sur un million d'objets : on passe de
        #              88 à 48 mégaoctets."]
        bar_a = ram_bar(RAM_AVANT, RAM_AVANT, RED_BAD, "sans slots", 3.2)
        bar_b = ram_bar(RAM_APRES, RAM_AVANT, GREEN_OK, "avec slots", 3.2)
        bars = VGroup(bar_a, bar_b).arrange(RIGHT, buff=1.5, aligned_edge=DOWN)
        bars.next_to(good, DOWN, buff=0.6)

        self.play(FadeIn(bar_a[2]), FadeIn(bar_b[2]), run_time=0.4)
        self.play(
            GrowFromEdge(bar_a[0], DOWN), GrowFromEdge(bar_b[0], DOWN),
            run_time=1.2, rate_func=smooth,
        )
        self.play(FadeIn(bar_a[1], shift=UP * 0.2),
                  FadeIn(bar_b[1], shift=UP * 0.2), run_time=0.4)
        self.wait(1.0)
        # t ≈ 28.0s

        # [VOIX-OFF : "Soit 45% de RAM en moins. Avec une seule ligne."]
        gain = Text(f"{GAIN} de RAM", font_size=80, color=GREEN_OK,
                    weight=BOLD)
        if gain.width > 8.2:
            gain.scale_to_fit_width(8.2)
        gain.next_to(bars, DOWN, buff=0.7)
        glow = gain.copy().set_stroke(GREEN_OK, width=18, opacity=0.25)
        self.play(FadeIn(glow, scale=1.4), Write(gain), run_time=1.0)
        self.play(Flash(gain, color=GREEN_OK, line_length=0.6,
                        num_lines=16, flash_radius=gain.width / 2 + 0.3),
                  run_time=0.8)
        self.wait(1.7)
        # t ≈ 31.5s

        # [VOIX-OFF : "Seul compromis : plus d'attributs ajoutés à la volée.
        #              Abonne-toi pour plus d'astuces Python !"]
        caveat = Text("Compromis : pas d'attribut\najouté à la volée",
                      font_size=28, color=MUTED, line_spacing=0.8)
        caveat.next_to(gain, DOWN, buff=0.4)
        self.play(FadeIn(caveat, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)
        # t ≈ 35.0s
