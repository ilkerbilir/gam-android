"""
Gam Eğitim Uygulaması - Kivy
Orijinal PyQt5 uygulamasının aynısı (tüm özellikler)
"""

import os, json, random
os.environ['KIVY_LOG_LEVEL'] = 'warning'

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.slider import Slider
from kivy.uix.textinput import TextInput
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelHeader
from kivy.graphics import Color, Rectangle, Ellipse, Line
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.core.text import Label as CoreLabel
from kivy.metrics import dp, sp

from core.scales import Scale, NOTES, SCALE_INTERVALS, SCALE_NAMES_TR
from core.audio_engine import AudioEngine

# Diyez ve bemol sembolleri icin harita
NOTE_DISPLAY = {
    'C': 'C', 'C#': 'C#', 'D': 'D', 'D#': 'D#',
    'E': 'E', 'F': 'F', 'F#': 'F#', 'G': 'G',
    'G#': 'G#', 'A': 'A', 'A#': 'A#', 'B': 'B',
}

Window.size = (1200, 800)


def draw_text(canvas, text, x, y, size, color=(1, 1, 1, 1), bold=False):
    lbl = CoreLabel(text=text, font_size=size, color=color, bold=bold)
    lbl.refresh()
    canvas.add(Color(*color))
    canvas.add(Rectangle(pos=(x, y), size=lbl.texture.size, texture=lbl.texture))


def _draw_note_text(canvas, text, cx, cy, size):
    """Notasini dairenin ortasina cizer - net gorunum"""
    from kivy.core.text import Label as CoreLabel
    lbl = CoreLabel(text=text, font_size=size, color=(1, 1, 1, 1), bold=True,
                    font_name='Arial')
    lbl.refresh()
    tw, th = lbl.texture.size
    canvas.add(Color(1, 1, 1, 1))
    canvas.add(Rectangle(pos=(cx - tw / 2, cy - th / 2), size=(tw, th), texture=lbl.texture))


class FretboardWidget(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.scale = None
        self.positions = []
        self.current_box = 0
        self.box_positions = []
        self.highlighted_note = None
        self.played_notes = []
        self.bind(size=self._redraw, pos=self._redraw)
        self.box_colors = [
            (0.2, 0.6, 0.2, 1), (0.2, 0.4, 0.8, 1), (0.6, 0.2, 0.8, 1),
            (0.8, 0.6, 0.2, 1), (0.8, 0.2, 0.2, 1),
        ]

    def _redraw(self, *args):
        self.canvas.clear()
        if not self.scale:
            return
        with self.canvas:
            w, h = self.size
            x0, y0 = self.pos

            Color(0.15, 0.15, 0.15, 1)
            Rectangle(pos=(x0, y0), size=(w, h))

            ml, mr, mt, mb = dp(50), dp(30), dp(25), dp(30)
            fb_w, fb_h = w - ml - mr, h - mt - mb
            num_frets = 24
            fret_w = fb_w / num_frets
            str_h = fb_h / 5
            note_r = dp(16)

            Color(0.55, 0.35, 0.17, 1)
            Rectangle(pos=(x0 + ml, y0 + mt), size=(fb_w, fb_h))

            Color(0.8, 0.8, 0.8, 1)
            Line(points=[x0 + ml, y0 + mt, x0 + ml, y0 + mt + fb_h], width=dp(3))

            snames = ['E', 'A', 'D', 'G', 'B', 'E']
            sthick = [dp(3.8), dp(3.0), dp(2.3), dp(1.7), dp(1.2), dp(0.7)]
            scolors = [
                (0.51, 0.51, 0.53, 1), (0.57, 0.57, 0.59, 1), (0.63, 0.63, 0.65, 1),
                (0.69, 0.69, 0.71, 1), (0.75, 0.75, 0.77, 1), (0.82, 0.82, 0.84, 1),
            ]
            for i in range(6):
                y = y0 + mt + i * str_h
                Color(0.2, 0.2, 0.2, 1)
                Line(points=[x0 + ml, y + 1, x0 + w - mr, y + 1], width=sthick[i] + dp(1))
                Color(*scolors[i])
                Line(points=[x0 + ml, y, x0 + w - mr, y], width=sthick[i])
                draw_text(self.canvas, snames[i], x0 + dp(15), y - dp(5), dp(12), bold=True)

            for fret in range(1, num_frets + 1):
                x = x0 + ml + (fret - 1) * fret_w
                Color(0.4, 0.4, 0.4, 1)
                Line(points=[x, y0 + mt, x, y0 + mt + fb_h], width=dp(1))
                draw_text(self.canvas, str(fret), x + fret_w / 2 - dp(3), y0 + dp(5), dp(9), color=(0.6, 0.6, 0.6, 1))
                if fret in [3, 5, 7, 9, 15, 17, 19, 21]:
                    Color(0.86, 0.86, 0.86, 1)
                    mx = x + fret_w / 2
                    my = y0 + mt + fb_h / 2
                    Ellipse(pos=(mx - dp(4), my - dp(4)), size=(dp(8), dp(8)))
                elif fret in [12, 24]:
                    mx = x + fret_w / 2
                    my = y0 + mt + fb_h / 2
                    Color(0.86, 0.86, 0.86, 1)
                    Ellipse(pos=(mx - dp(4), my - dp(12)), size=(dp(8), dp(8)))
                    Ellipse(pos=(mx - dp(4), my + dp(4)), size=(dp(8), dp(8)))

            if self.current_box > 0 and self.box_positions:
                frets = [p['fret'] for p in self.box_positions]
                min_f, max_f = min(frets), max(frets)
                bx1 = x0 + ml + (min_f - 1) * fret_w
                bx2 = x0 + ml + max_f * fret_w
                bc = self.box_colors[self.current_box - 1]
                Color(bc[0], bc[1], bc[2], 0.15)
                Rectangle(pos=(bx1, y0 + mt), size=(bx2 - bx1, fb_h))
                Color(*bc)
                Line(rectangle=(bx1, y0 + mt, bx2 - bx1, fb_h), width=dp(3))
                draw_text(self.canvas, f"Box {self.current_box}: {min_f}-{max_f}. perde",
                          bx1 + dp(5), y0 + mt + fb_h + dp(5), dp(10), bold=True, color=bc)

            if self.positions:
                for pos in self.positions:
                    s, f, note, is_root = pos['string'], pos['fret'], pos['note'], pos['is_root']
                    in_box = any(bp['string'] == s and bp['fret'] == f for bp in self.box_positions) if self.box_positions else False

                    if self.current_box == 0:
                        c = (0.8, 0.2, 0.2, 1) if is_root else (0.2, 0.8, 0.2, 1)
                        a = 1
                    elif in_box:
                        bc = self.box_colors[self.current_box - 1]
                        c = (1, 0.3, 0.3, 1) if is_root else (bc[0], bc[1], bc[2], 1)
                        a = 1
                    else:
                        c = (0.6, 0.3, 0.3, 1) if is_root else (0.3, 0.5, 0.3, 1)
                        a = 0.4

                    nx = x0 + ml + (f - 1) * fret_w + fret_w / 2
                    ny = y0 + mt + s * str_h
                    is_hl = self.highlighted_note and self.highlighted_note[0] == s and self.highlighted_note[1] == f

                    if is_hl:
                        Color(1, 1, 0, 0.4)
                        Ellipse(pos=(nx - note_r - dp(6), ny - note_r - dp(6)),
                                size=((note_r + dp(6)) * 2,) * 2)
                        Color(1, 1, 0, 1)
                    else:
                        Color(c[0], c[1], c[2], a)
                    Ellipse(pos=(nx - note_r, ny - note_r), size=(note_r * 2, note_r * 2))
                    Color(1, 1, 1, a)
                    display_note = NOTE_DISPLAY.get(note, note)
                    _draw_note_text(self.canvas, display_note, nx, ny, dp(13) if len(display_note) == 1 else dp(11))

    def set_scale(self, scale):
        self.scale = scale
        self.positions = scale.get_fretboard_positions(1, 24) if scale else []
        self._redraw()

    def set_box(self, box_number):
        self.current_box = box_number
        self.box_positions = self.scale.get_scale_shape(box_number) if self.scale and box_number > 0 else []
        self._redraw()

    def set_highlight(self, string, fret):
        if self.highlighted_note:
            self.played_notes.append(self.highlighted_note)
            if len(self.played_notes) > 5:
                self.played_notes.pop(0)
        self.highlighted_note = (string, fret)
        self._redraw()

    def clear_highlight(self):
        self.highlighted_note = None
        self.played_notes = []
        self._redraw()


# ==================== GAM REHBERİ ====================

GUIDE_CONTENT = [
    ("1. BOLUM: Temel Kavramlar", "#4CAF50", [
        ("Gam (Scale) Nedir?",
         "Gam, bir sarkiyi veya solo'yu olusturan notalar dizisidir.\n"
         "Belirli bir 'duygu' verir: neşeli, uzgun, gergin vb.\n\n"
         "Ornek: 'Happy Birthday' sarkisi C Major gamindan olusur."),
        ("Perde (Fret) Nedir?",
         "Gitarin boyun kismindaki metal cubuklara 'perde' denir.\n"
         "Her perde = 1 yarim perde (semitone)\n"
         "2 perde = 1 tam perde (whole tone)"),
        ("Nota Dereceleri",
         "Her gamda notalar sirayla numaralandirilir:\n"
         "1 = Kok nota, 2 = Ikinci, 3 = Ucuncu...\n"
         "Ornek: C Major: C=1, D=2, E=3, F=4, G=5, A=6, B=7"),
        ("Araliklar (Intervals)",
         "Iki nota arasindaki mesafedir.\n"
         "C Major: 2-2-1-2-2-2-1 (yarim perde cinsinden)"),
    ]),
    ("2. BOLUM: Gam Tipleri", "#2196F3", [
        ("Pentatonic Minor (En Kolay)",
         "Formul: 1 - b3 - 4 - 5 - b7\n"
         "Aralik: 3 - 2 - 2 - 3\n"
         "Ornek: A Minor Pentatonic: A-C-D-E-G\n"
         "Kullanim: Blues, Rock, Pop, Funk\n"
         "Zorluk: * (Kolay)"),
        ("Major (Ionian) - Neseli Gam",
         "Formul: 1 - 2 - 3 - 4 - 5 - 6 - 7\n"
         "Aralik: 2-2-1-2-2-2-1\n"
         "Ornek: C Major: C-D-E-F-G-A-B\n"
         "Kullanim: Her muzik turu\n"
         "Zorluk: ** (Orta)"),
        ("Minor Natural (Aeolian) - Uzgun Gam",
         "Formul: 1 - 2 - b3 - 4 - 5 - b6 - b7\n"
         "Aralik: 2-1-2-2-1-2-2\n"
         "Ornek: A Minor: A-B-C-D-E-F-G\n"
         "Kullanim: Rock, Metal, Pop, Blues\n"
         "C Major ile ayni notalar! Sadece kok nota farkli.\n"
         "Zorluk: ** (Orta)"),
        ("Blues - Egri Gam",
         "Formul: 1 - b3 - 4 - b5 - 5 - b7\n"
         "Pentatonik Minor'a blue note (b5) eklenir\n"
         "Kullanim: Blues, Rock, Jazz\n"
         "Zorluk: ** (Orta)"),
    ]),
    ("3. BOLUM: Ogrenme Yolu", "#FF9800", [
        ("1. Adim: Pentatonik Minor (1-2 hafta)",
         "A Minor Pentatonic ogren (5. perdede)\nBox 1 kalibini ezberle\nGunde 15 dakika tekrar et"),
        ("2. Adim: Major Gam (2 hafta)",
         "C Major'dan basla\nTum klavyede ogren"),
        ("3. Adim: Minor Natural (2 hafta)",
         "A Minor'dan basla\nC Major ile ayni notalar oldugunu fark et"),
        ("4. Adim: Blues (1 hafta)",
         "Pentatonik Minor'a blue note ekle"),
    ]),
    ("4. BOLUM: Pratik Ipuclari", "#E91E63", [
        ("Kulagini Gelistir",
         "Her notayi calarken dinle\nYouTube'da 'backing track' bul"),
        ("Duzenli Pratik",
         "Gunde 15-30 dakika yeterli\nDuzenlilik onemli"),
        ("Hedef Belirle",
         "Kucuk hedefler buyuk sonuclar verir"),
    ]),
    ("5. BOLUM: Sozluk", "#9C27B0", [
        ("Gam (Scale)", "Belirli bir duygu veren notalar dizisi"),
        ("Perde (Fret)", "Gitarin boyun kismindaki metal cubuklar"),
        ("Kok Nota (Root)", "Gamın baslangic ve en onemli notasi"),
        ("Aralik (Interval)", "Iki nota arasindaki mesafe"),
        ("Majör", "Neseli, aydinlik ses"),
        ("Minor", "Uzgun, karanlik ses"),
        ("Bemol (b)", "Notanin yarim perde alcaltilmis hali"),
        ("Metronom", "Tempo tutan cihaz"),
    ]),
]


class GuideScreen(ScrollView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(10), size_hint_y=None)
        layout.bind(minimum_height=layout.setter('height'))

        title = Label(text='GAM REHBERI - Baslangic Kilavuzu', font_size=sp(18),
                      size_hint_y=None, height=dp(40), bold=True, color=(1, 1, 1, 1))
        layout.add_widget(title)

        for section_title, color, items in GUIDE_CONTENT:
            section_label = Label(text=section_title, font_size=sp(14), bold=True,
                                  size_hint_y=None, height=dp(35), color=self._hex(color))
            layout.add_widget(section_label)

            for item_title, item_desc in items:
                card = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(120),
                                 padding=dp(10), spacing=dp(5))
                with card.canvas.before:
                    Color(0.2, 0.2, 0.2, 1)
                    Rectangle(pos=card.pos, size=card.size)
                card.bind(pos=self._update_bg, size=self._update_bg)

                card.add_widget(Label(text=item_title, font_size=sp(12), bold=True,
                                      size_hint_y=None, height=dp(25), halign='left',
                                      color=(1, 0.84, 0, 1), text_size=(None, None)))
                card.add_widget(Label(text=item_desc, font_size=sp(10),
                                      size_hint_y=None, height=dp(80), halign='left',
                                      text_size=(dp(500), None), color=(0.8, 0.8, 0.8, 1)))
                layout.add_widget(card)

        layout.add_widget(Label(size_hint_y=dp(20)))
        self.add_widget(layout)

    def _hex(self, hex_color):
        h = hex_color.lstrip('#')
        return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4)) + (1,)

    def _update_bg(self, *args):
        pass


# ==================== QUIZ ====================

class QuizScreen(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.spacing = dp(10)
        self.padding = dp(10)

        self.score = 0
        self.total = 0
        self.correct_answer = None
        self.current_scale = None

        self.add_widget(Label(text='GAM QUIZ', font_size=sp(18), size_hint_y=None, height=dp(40), bold=True))

        self.score_label = Label(text='Skor: 0 / 0', font_size=sp(14), size_hint_y=None, height=dp(30))
        self.add_widget(self.score_label)

        self.question_label = Label(text='', font_size=sp(14), size_hint_y=None, height=dp(60),
                                    halign='center', text_size=(dp(600), None))
        self.add_widget(self.question_label)

        opt_grid = GridLayout(cols=2, spacing=dp(10), size_hint_y=None, height=dp(120))
        self.option_buttons = []
        for i in range(4):
            btn = Button(font_size=sp(12), background_color=(0.3, 0.3, 0.3, 1))
            idx = i
            btn.bind(on_press=lambda x, idx=idx: self._check_answer(idx))
            self.option_buttons.append(btn)
            opt_grid.add_widget(btn)
        self.add_widget(opt_grid)

        self.result_label = Label(text='', font_size=sp(14), bold=True, size_hint_y=None, height=dp(30))
        self.add_widget(self.result_label)

        self.explanation_label = Label(text='', font_size=sp(10), size_hint_y=None, height=dp(40),
                                       color=(1, 0.84, 0, 1), text_size=(dp(600), None))
        self.add_widget(self.explanation_label)

        new_btn = Button(text='Yeni Soru', size_hint_y=None, height=dp(40),
                         background_color=(0.2, 0.6, 0.8, 1))
        new_btn.bind(on_press=lambda x: self._generate())
        self.add_widget(new_btn)

        self._generate()

    def _generate(self):
        qtype = random.choice(['notes_to_scale', 'scale_to_notes', 'find_note'])
        root = random.choice(NOTES)
        stype = random.choice(list(SCALE_INTERVALS.keys()))
        self.current_scale = Scale(root, stype)
        notes_str = ' - '.join(self.current_scale.notes)
        scale_name = f"{root} {SCALE_NAMES_TR[stype]}"

        if qtype == 'notes_to_scale':
            self.question_label.text = f"Bu notalar hangi gami olusturur?\n\n{notes_str}"
            self.correct_answer = scale_name
            wrongs = []
            while len(wrongs) < 3:
                wr = random.choice(NOTES)
                wt = random.choice(list(SCALE_INTERVALS.keys()))
                ws = f"{wr} {SCALE_NAMES_TR[wt]}"
                if ws != self.correct_answer and ws not in wrongs:
                    wrongs.append(ws)
            options = [self.correct_answer] + wrongs
        elif qtype == 'scale_to_notes':
            self.question_label.text = f"{scale_name} gamiinin notalari hangileridir?"
            self.correct_answer = notes_str
            wrongs = []
            while len(wrongs) < 3:
                wr = random.choice(NOTES)
                wt = random.choice(list(SCALE_INTERVALS.keys()))
                wn = ' - '.join(Scale(wr, wt).notes)
                if wn != self.correct_answer and wn not in wrongs:
                    wrongs.append(wn)
            options = [self.correct_answer] + wrongs
        else:
            ni = random.randint(0, len(self.current_scale.notes) - 1)
            self.question_label.text = f"{scale_name} gamiinin {ni+1}. notasi hangisidir?"
            self.correct_answer = self.current_scale.notes[ni]
            wrongs = []
            while len(wrongs) < 3:
                wn = random.choice(NOTES)
                if wn != self.correct_answer and wn not in wrongs:
                    wrongs.append(wn)
            options = [self.correct_answer] + wrongs

        random.shuffle(options)
        for i, btn in enumerate(self.option_buttons):
            btn.text = options[i]
            btn.background_color = (0.3, 0.3, 0.3, 1)
            btn.disabled = False

        self.result_label.text = ''
        self.explanation_label.text = ''
        self.total += 1

    def _check_answer(self, idx):
        selected = self.option_buttons[idx].text
        notes_str = ' - '.join(self.current_scale.notes)
        explanation = f"{self.current_scale.root} {SCALE_NAMES_TR[self.current_scale.scale_type]}: {notes_str}"

        if selected == self.correct_answer:
            self.score += 1
            self.option_buttons[idx].background_color = (0, 0.7, 0, 1)
            self.result_label.text = "DOGRU!"
            self.result_label.color = (0, 1, 0, 1)
        else:
            self.option_buttons[idx].background_color = (0.8, 0, 0, 1)
            self.result_label.text = f"YANLIS! Dogru: {self.correct_answer}"
            self.result_label.color = (1, 0, 0, 1)
            for btn in self.option_buttons:
                if btn.text == self.correct_answer:
                    btn.background_color = (0, 0.5, 0, 1)

        self.explanation_label.text = explanation
        for btn in self.option_buttons:
            btn.disabled = True
        self.score_label.text = f"Skor: {self.score} / {self.total}"


# ==================== İLERLEME ====================

class ProgressScreen(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.spacing = dp(10)
        self.padding = dp(10)

        self.add_widget(Label(text='ILERLEME TAKIBI', font_size=sp(18), size_hint_y=None, height=dp(40), bold=True))

        self.total_scales_label = Label(text='Ogrenilen Gam: 0', font_size=sp(12), size_hint_y=None, height=dp(30), halign='left')
        self.add_widget(self.total_scales_label)

        self.quiz_score_label = Label(text='Quiz Skoru: 0%', font_size=sp(12), size_hint_y=None, height=dp(30), halign='left')
        self.add_widget(self.quiz_score_label)

        self.practice_days_label = Label(text='Pratik Gunleri: 0', font_size=sp(12), size_hint_y=None, height=dp(30), halign='left')
        self.add_widget(self.practice_days_label)

        self.scales_text = Label(text='Henuz gam ogrenilmedi.', font_size=sp(11), size_hint_y=None, height=dp(200),
                                 halign='left', text_size=(dp(500), None), valign='top')
        self.add_widget(self.scales_text)

        self._refresh()

    def _refresh(self):
        try:
            with open('data/progress.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
        except:
            data = {'learned_scales': [], 'quiz_scores': [], 'practice_days': []}

        self.total_scales_label.text = f"Ogrenilen Gam: {len(data.get('learned_scales', []))}"
        scores = data.get('quiz_scores', [])
        if scores:
            avg = sum(scores) / len(scores)
            self.quiz_score_label.text = f"Quiz Skoru: %{avg:.0f}"
        self.practice_days_label.text = f"Pratik Gunleri: {len(data.get('practice_days', []))}"

        learned = data.get('learned_scales', [])
        if learned:
            self.scales_text.text = '\n'.join(f"  {s}" for s in learned)
        else:
            self.scales_text.text = "Henuz gam ogrenilmedi."


# ==================== PRATİK ====================

class PracticeScreen(BoxLayout):
    def __init__(self, app_ref, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref
        self.orientation = 'vertical'
        self.spacing = dp(5)
        self.padding = dp(5)

        ctrl = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))

        bpm_box = BoxLayout(spacing=dp(5), size_hint_x=None, width=dp(200))
        bpm_box.add_widget(Label(text='BPM:', size_hint_x=None, width=dp(35), color=(0.7, 0.7, 0.7, 1)))
        bpm_down = Button(text='-', size_hint_x=None, width=dp(35), font_size=sp(16))
        bpm_down.bind(on_press=lambda x: app_ref._change_bpm(-5))
        bpm_box.add_widget(bpm_down)
        app_ref.bpm_label = Label(text=str(app_ref.current_bpm), size_hint_x=None, width=dp(40), font_size=sp(16), bold=True)
        bpm_box.add_widget(app_ref.bpm_label)
        bpm_up = Button(text='+', size_hint_x=None, width=dp(35), font_size=sp(16))
        bpm_up.bind(on_press=lambda x: app_ref._change_bpm(5))
        bpm_box.add_widget(bpm_up)
        ctrl.add_widget(bpm_box)

        btn_box = BoxLayout(spacing=dp(10), size_hint_x=None, width=dp(280))
        app_ref.play_btn = Button(text='BASLAT', background_color=(0.3, 0.8, 0.3, 1), bold=True)
        app_ref.play_btn.bind(on_press=app_ref._start_practice)
        btn_box.add_widget(app_ref.play_btn)
        app_ref.stop_btn = Button(text='DURDUR', background_color=(0.9, 0.2, 0.2, 1), bold=True)
        app_ref.stop_btn.bind(on_press=app_ref._stop_practice)
        btn_box.add_widget(app_ref.stop_btn)
        ctrl.add_widget(btn_box)

        self.add_widget(ctrl)

        app_ref.note_info_label = Label(text='', font_size=sp(14), bold=True, size_hint_y=None, height=dp(30), color=(1, 0.84, 0, 1))
        self.add_widget(app_ref.note_info_label)

        app_ref.status_label = Label(text='Hazir', font_size=sp(12), size_hint_y=None, height=dp(25), color=(0.5, 0.5, 0.5, 1))
        self.add_widget(app_ref.status_label)


# ==================== ANA UYGULAMA ====================

class GamEgitimApp(App):
    def build(self):
        self.title = "Gam Egitim Uygulamasi"
        self.audio = AudioEngine()
        self.current_scale = Scale('A', 'Minor Natural')
        self.current_box = 0
        self.is_playing = False
        self.current_bpm = 120

        Window.clearcolor = (0.14, 0.14, 0.14, 1)

        root = BoxLayout(orientation='vertical', padding=dp(5), spacing=dp(3))

        # ÜST: Başlık
        root.add_widget(Label(text='GAM EGITIM UYGULAMASI', font_size=sp(18),
                              size_hint_y=None, height=dp(35), bold=True, color=(1, 1, 1, 1)))

        # Gam seçimi
        sel_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        self.root_spinner = Spinner(text='A', values=NOTES, size_hint_x=None, width=dp(80),
                                    background_color=(0.3, 0.3, 0.3, 1))
        self.root_spinner.bind(text=self._on_change)
        self.type_spinner = Spinner(text='Minor Natural', values=list(SCALE_NAMES_TR.keys()),
                                    size_hint_x=None, width=dp(180), background_color=(0.3, 0.3, 0.3, 1))
        self.type_spinner.bind(text=self._on_change)
        sel_row.add_widget(Label(text='Kok:', size_hint_x=None, width=dp(35), color=(0.7, 0.7, 0.7, 1)))
        sel_row.add_widget(self.root_spinner)
        sel_row.add_widget(Label(text='Gam:', size_hint_x=None, width=dp(35), color=(0.7, 0.7, 0.7, 1)))
        sel_row.add_widget(self.type_spinner)
        sel_row.add_widget(Label())
        root.add_widget(sel_row)

        # Fretboard
        self.fretboard = FretboardWidget(size_hint_y=None, height=dp(240))
        self.fretboard.set_scale(self.current_scale)
        root.add_widget(self.fretboard)

        # Box seçimi
        box_row = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(5))
        box_bg = ['#555555', '#4CAF50', '#2196F3', '#9C27B0', '#FF9800', '#f44336']
        self.box_buttons = []
        for i, name in enumerate(['Hepsi', 'Box 1', 'Box 2', 'Box 3', 'Box 4', 'Box 5']):
            btn = Button(text=name, size_hint_x=None, width=dp(62), font_size=sp(10), bold=True,
                         background_color=self._hex(box_bg[i]), color=(1, 1, 1, 1))
            idx = i
            btn.bind(on_press=lambda x, idx=idx: self._on_box(idx))
            self.box_buttons.append(btn)
            box_row.add_widget(btn)
        box_row.add_widget(Label())
        root.add_widget(box_row)

        # TAB PANEL
        tp = TabbedPanel(tab_height=dp(35), tab_width=dp(100),
                         background_color=(0.2, 0.2, 0.2, 1))

        # Pratik sekmesi (ilk sekme = varsayılan)
        tp.default_tab_text = 'Pratik'
        tp.default_tab_content = PracticeScreen(self)
        self.status_label = tp.default_tab_content.children[-1]
        self.note_info_label = tp.default_tab_content.children[-2]
        self.play_btn = tp.default_tab_content.children[-3] if len(tp.default_tab_content.children) > 3 else None

        # Gam Rehberi
        guide_tab = TabbedPanelHeader(text='Gam Rehberi')
        guide_tab.content = GuideScreen()
        tp.add_widget(guide_tab)

        # Quiz
        quiz_tab = TabbedPanelHeader(text='Quiz')
        quiz_tab.content = QuizScreen()
        tp.add_widget(quiz_tab)

        # İlerleme
        prog_tab = TabbedPanelHeader(text='ilerleme')
        prog_tab.content = ProgressScreen()
        tp.add_widget(prog_tab)

        root.add_widget(tp)
        return root

    def _hex(self, h):
        h = h.lstrip('#')
        return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4)) + (1,)

    def _on_change(self, *args):
        root = self.root_spinner.text or 'A'
        type_key = self.type_spinner.text or 'Minor Natural'
        self.current_scale = Scale(root, type_key)
        self.fretboard.set_scale(self.current_scale)
        self.status_label.text = f"Mevcut Gam: {root} {type_key}"

    def _on_box(self, box_num):
        self.current_box = box_num
        self.fretboard.set_box(box_num)
        colors = [(0.33, 0.33, 0.33, 1), (0.3, 0.8, 0.3, 1), (0.12, 0.59, 0.95, 1),
                  (0.61, 0.2, 0.78, 1), (1, 0.6, 0, 1), (0.96, 0.26, 0.21, 1)]
        for i, btn in enumerate(self.box_buttons):
            if i == box_num:
                btn.background_color = (1, 1, 1, 1)
                btn.color = (0, 0, 0, 1)
            else:
                btn.background_color = colors[i]
                btn.color = (1, 1, 1, 1)
        self.status_label.text = "Tum notalar" if box_num == 0 else f"Box {box_num} secili"

    def _change_bpm(self, delta):
        self.current_bpm = max(40, min(300, self.current_bpm + delta))
        self.bpm_label.text = str(self.current_bpm)

    def _start_practice(self, *args):
        if self.is_playing:
            return
        self.is_playing = True
        self.status_label.text = "Pratik basliyor..."

        notes = self.current_scale.get_scale_shape(self.current_box) if self.current_box > 0 else self.current_scale.get_fretboard_positions(1, 24)
        if not notes:
            self.status_label.text = "Not bulunamadi"
            self.is_playing = False
            return

        notes = sorted(notes, key=lambda x: (x['string'], x['fret']))

        def on_note(idx, ni):
            Clock.schedule_once(lambda dt, n=ni: self._update_note(n))

        def on_done():
            Clock.schedule_once(lambda dt: self._done())

        self.audio.play_sequence(notes, self.current_bpm, on_note, on_done)

    def _update_note(self, ni):
        self.note_info_label.text = f"{ni['note']}  Tel:{ni['string']+1}  Perde:{ni['fret']}"
        self.fretboard.set_highlight(ni['string'], ni['fret'])

    def _done(self):
        self.is_playing = False
        self.note_info_label.text = ''
        self.fretboard.clear_highlight()
        self.status_label.text = "Pratik tamamlandi!"

    def _stop_practice(self, *args):
        self.audio.stop()
        self.is_playing = False
        self.note_info_label.text = ''
        self.fretboard.clear_highlight()
        self.status_label.text = "Durduruldu"


if __name__ == '__main__':
    GamEgitimApp().run()
