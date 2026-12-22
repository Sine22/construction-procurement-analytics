from manim import *
import csv
from pathlib import Path

class ProcurementStory(Scene):
    def construct(self):
        self.camera.background_color = "#0B1220"
        teal, amber, muted = "#36D6C3", "#FFBF69", "#A3B5C8"
        root = Path(__file__).resolve().parent / "outputs"
        rows = list(csv.DictReader((root / "synthetic_orders.csv").open()))
        scored = list(csv.DictReader((root / "holdout_scored.csv").open()))
        cats = ["Cement", "Steel", "Timber", "MEP"]
        totals = [sum(float(r["amount"]) for r in rows if r["category"] == c) / 1e6 for c in cats]
        tp = sum(r["review"] == "True" and r["injected_spike"] == "True" for r in scored)
        fp = sum(r["review"] == "True" and r["injected_spike"] == "False" for r in scored)
        fn = sum(r["review"] == "False" and r["injected_spike"] == "True" for r in scored)
        tag = Text("INDEPENDENT PORTFOLIO  /  SYNTHETIC DATA", font_size=16, color=teal).to_edge(UP, buff=0.25)
        title = Text("Procurement, in focus", font_size=46, weight=BOLD)
        subtitle = Text("A construction analytics demonstration", font_size=24, color=muted).next_to(title, DOWN, buff=0.3)
        self.play(FadeIn(tag), Write(title), FadeIn(subtitle, shift=UP), run_time=1.5)
        self.wait(1.5)
        heading = Text("Where does synthetic spend sit?", font_size=34).move_to([0, 2.55, 0])
        unit = Text("24 months  |  fictional units, millions", font_size=20, color=muted).next_to(heading, DOWN, buff=0.18)
        bars = VGroup(*[RoundedRectangle(width=5.5*v/max(totals), height=0.5, corner_radius=0.1, stroke_width=0, fill_color=teal, fill_opacity=0.85).move_to([-3.5+2.75*v/max(totals), 1.05-i*0.75, 0]) for i, v in enumerate(totals)])
        names = VGroup(*[Text(c, font_size=23).move_to([-4.7, 1.05-i*0.75, 0]) for i, c in enumerate(cats)])
        values = VGroup(*[Text(f"{v:.1f}M", font_size=21, color=muted).next_to(bars[i], RIGHT, buff=0.2) for i, v in enumerate(totals)])
        self.play(FadeOut(title), FadeOut(subtitle), FadeIn(heading, shift=UP), FadeIn(unit))
        self.play(LaggedStart(*[GrowFromEdge(b, LEFT) for b in bars], lag_ratio=0.2), FadeIn(names), run_time=2)
        self.play(FadeIn(values))
        self.wait(2)
        head2 = Text("A time-based holdout", font_size=36).move_to([0, 2.5, 0])
        box1 = RoundedRectangle(width=4.1, height=1.6, corner_radius=0.18, color=teal, fill_color=teal, fill_opacity=0.08).move_to([-3, 0.3, 0])
        box2 = RoundedRectangle(width=4.1, height=1.6, corner_radius=0.18, color=amber, fill_color=amber, fill_opacity=0.08).move_to([3, 0.3, 0])
        p1 = VGroup(Text("18 months", font_size=34, color=teal), Text("1,440 baseline orders", font_size=21, color=muted)).arrange(DOWN, buff=0.2).move_to(box1)
        p2 = VGroup(Text("6 months", font_size=34, color=amber), Text("480 holdout orders", font_size=21, color=muted)).arrange(DOWN, buff=0.2).move_to(box2)
        arrow = Arrow(box1.get_right(), box2.get_left(), buff=0.25, color=muted)
        method = Text("Compare holdout unit prices to category medians", font_size=23).move_to([0, -1.45, 0])
        method2 = Text("Flag robust z-score > 3.5  |  scaled by MAD", font_size=20, color=muted).next_to(method, DOWN, buff=0.25)
        self.play(FadeOut(heading), FadeOut(unit), FadeOut(bars), FadeOut(names), FadeOut(values))
        self.play(FadeIn(head2, shift=UP), Create(box1), Create(box2), FadeIn(p1), FadeIn(p2), GrowArrow(arrow))
        self.play(FadeIn(method), FadeIn(method2))
        self.wait(3)
        head3 = Text("What did the rule catch?", font_size=36).move_to([0, 2.5, 0])
        count = Text(f"{tp+fn} injected spikes in {len(scored)} holdout orders", font_size=22, color=muted).move_to([0, 1.85, 0])
        dots = VGroup(*[Dot(point=[-3.375+(i%10)*0.75, 0.9-(i//10)*0.65, 0], radius=0.16, color=teal if i < tp else amber) for i in range(tp+fn)])
        legend = VGroup(Text(f"{tp} caught", font_size=25, color=teal), Text(f"{fn} missed", font_size=25, color=amber), Text(f"{fp} false flags", font_size=25, color=muted)).arrange(RIGHT, buff=0.65).move_to([0, -1.35, 0])
        metrics = Text(f"Precision {100*tp/(tp+fp):.1f}%    |    Recall {100*tp/(tp+fn):.1f}%", font_size=28).move_to([0, -2.15, 0])
        note = Text("Synthetic holdout only. Injected spikes are not fraud or proven errors.", font_size=17, color=muted).to_edge(DOWN, buff=0.3)
        self.play(FadeOut(head2), FadeOut(box1), FadeOut(box2), FadeOut(p1), FadeOut(p2), FadeOut(arrow), FadeOut(method), FadeOut(method2))
        self.play(FadeIn(head3, shift=UP), FadeIn(count))
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.05), run_time=2)
        self.play(FadeIn(legend), FadeIn(metrics), FadeIn(note))
        self.wait(4)
        takeaway = Text("Prioritize review, not accusations", font_size=40, color=teal).move_to([0, 0.5, 0])
        caution = Text("Real use needs validated data, drift checks and human review.", font_size=22, color=muted).next_to(takeaway, DOWN, buff=0.35)
        self.play(FadeOut(head3), FadeOut(count), FadeOut(dots), FadeOut(legend), FadeOut(metrics), FadeOut(note), FadeIn(takeaway), FadeIn(caution))
        self.wait(3)
        self.play(FadeOut(takeaway), FadeOut(caution), FadeOut(tag))
        