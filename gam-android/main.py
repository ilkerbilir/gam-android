"""
Gam Eğitim Uygulaması - Android (Toga/BeeWare)
"""

import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW, CENTER, LEFT, RIGHT

from core.scales import Scale, NOTES, SCALE_INTERVALS, SCALE_NAMES_TR
from core.audio_engine import AudioEngine, Metronome


class FretboardCanvas(toga.Canvas):
    """Klavye çizim canvas'ı"""
    
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.scale = None
        self.positions = []
        self.current_box = 0
        self.box_positions = []
        self.highlighted_note = None
        self.played_notes = []
        
        # Renkler
        self.colors = {
            'fretboard': '#8B5A2B',
            'string': '#B4B4B4',
            'note': '#32CD32',
            'root_note': '#DC143C',
            'text': '#FFFFFF',
        }
    
    def set_scale(self, scale):
        self.scale = scale
        if scale:
            self.positions = scale.get_fretboard_positions(1, 15)
        self.redraw()
    
    def set_box(self, box_number):
        self.current_box = box_number
        if self.scale and box_number > 0:
            self.box_positions = self.scale.get_scale_shape(box_number)
        else:
            self.box_positions = []
        self.redraw()
    
    def set_highlight(self, string, fret):
        if self.highlighted_note:
            self.played_notes.append(self.highlighted_note)
            if len(self.played_notes) > 5:
                self.played_notes.pop(0)
        self.highlighted_note = (string, fret)
        self.redraw()
    
    def clear_highlight(self):
        self.highlighted_note = None
        self.played_notes = []
        self.redraw()
    
    def draw(self, canvas, context):
        """Klavyeyi çiz"""
        if not self.scale:
            return
        
        width = canvas.width
        height = canvas.height
        
        # Arka plan
        context.set_fill_color('#282828')
        context.fill_rect(0, 0, width, height)
        
        # Boyutlar
        margin_left = 30
        margin_right = 15
        margin_top = 15
        margin_bottom = 25
        
        fretboard_width = width - margin_left - margin_right
        fretboard_height = height - margin_top - margin_bottom
        
        num_frets = 15
        fret_width = fretboard_width / num_frets
        string_height = fretboard_height / 5
        
        # Klavye arka planı
        context.set_fill_color(self.colors['fretboard'])
        context.fill_rect(margin_left, margin_top, fretboard_width, fretboard_height)
        
        # Telleri çiz
        string_names = ['E', 'A', 'D', 'G', 'B', 'e']
        string_thicknesses = [3.5, 2.8, 2.2, 1.6, 1.1, 0.6]
        
        for i in range(6):
            y = margin_top + (i * string_height)
            
            # Tel gölgesi
            context.set_stroke_color('#333333')
            context.set_line_width(string_thicknesses[i] + 1)
            context.move_to(margin_left, y + 1)
            context.line_to(width - margin_right, y + 1)
            context.stroke_path()
            
            # Tel
            context.set_stroke_color(self.colors['string'])
            context.set_line_width(string_thicknesses[i])
            context.move_to(margin_left, y)
            context.line_to(width - margin_right, y)
            context.stroke_path()
            
            # Tel ismi
            context.set_fill_color('#FFFFFF')
            context.set_font(size=11)
            context.draw_text(string_names[i], x=10, y=y - 5)
        
        # Perde çizgileri
        for fret in range(1, num_frets + 1):
            x = margin_left + ((fret - 1) * fret_width)
            
            context.set_stroke_color('#666666')
            context.set_line_width(1)
            context.move_to(x, margin_top)
            context.line_to(x, margin_top + fretboard_height)
            context.stroke_path()
            
            # Perde numarası
            context.set_fill_color('#FFFFFF')
            context.set_font(size=9)
            context.draw_text(str(fret), x=x + fret_width/2 - 3, y=height - 15)
        
        # Box arka planı
        if self.current_box > 0 and self.box_positions:
            frets = [pos['fret'] for pos in self.box_positions]
            min_fret = min(frets)
            max_fret = max(frets)
            
            box_colors = ['#32CD32', '#1E90FF', '#9932CC', '#FF8C00', '#DC143C']
            box_color = box_colors[self.current_box - 1]
            
            box_x1 = margin_left + ((min_fret - 1) * fret_width)
            box_x2 = margin_left + (max_fret * fret_width)
            
            # Box arka planı (şeffaf)
            context.set_fill_color(box_color + '40')
            context.fill_rect(box_x1, margin_top, box_x2 - box_x1, fretboard_height)
            
            # Box çerçevesi
            context.set_stroke_color(box_color)
            context.set_line_width(3)
            context.stroke_rect(box_x1, margin_top, box_x2 - box_x1, fretboard_height)
        
        # Gam notalarını çiz
        if self.positions:
            note_radius = 8
            for pos in self.positions:
                string = pos['string']
                fret = pos['fret']
                note = pos['note']
                is_root = pos['is_root']
                
                x = margin_left + ((fret - 1) * fret_width) + (fret_width / 2)
                y = margin_top + (string * string_height)
                
                # Renk
                if is_root:
                    color = self.colors['root_note']
                else:
                    if self.current_box > 0:
                        box_color = box_colors[self.current_box - 1] if self.current_box <= 5 else '#32CD32'
                        color = box_color
                    else:
                        color = self.colors['note']
                
                # Vurgulanan nota
                is_highlighted = (self.highlighted_note and 
                               self.highlighted_note[0] == string and 
                               self.highlighted_note[1] == fret)
                
                if is_highlighted:
                    # Glow efekti
                    context.set_fill_color('#FFFF0080')
                    context.fill_ellipse(x - note_radius - 5, y - note_radius - 5, 
                                        (note_radius + 5) * 2, (note_radius + 5) * 2)
                    color = '#FFFF00'
                
                # Noktayı çiz
                context.set_fill_color(color)
                context.fill_ellipse(x - note_radius, y - note_radius, 
                                    note_radius * 2, note_radius * 2)
                
                # Nota ismi
                context.set_fill_color('#FFFFFF')
                context.set_font(size=9, weight='bold')
                context.draw_text(note, x=x - 4, y=y - 4)


class GamEgitimApp(toga.App):
    """Ana uygulama sınıfı"""
    
    def __init__(self):
        super().__init__(
            formal_name='Gam Eğitim',
            app_name='gam-egitim',
            app_id='com.gam.app'
        )
        
        self.audio = AudioEngine()
        self.current_scale = Scale('A', 'Minor Natural')
        self.current_box = 0
        self.is_playing = False
        self.current_bpm = 120
    
    def startup(self):
        """Uygulamayı başlat"""
        
        # Ana box
        main_box = toga.Box(style=Pack(direction=COLUMN, padding=10))
        
        # Başlık
        title = toga.Label(
            '🎸 Gam Eğitim Uygulaması',
            style=Pack(padding=(0, 0, 10, 0), font_size=18, text_align=CENTER,
                      font_weight='bold')
        )
        main_box.add(title)
        
        # Gam seçimi
        scale_box = toga.Box(style=Pack(direction=ROW, padding=(0, 0, 5, 0)))
        
        # Kök nota seçimi
        root_label = toga.Label('Kök:', style=Pack(padding_right=5))
        self.root_select = toga.Selection(
            items=NOTES,
            style=Pack(width=80)
        )
        self.root_select.on_select = self.on_root_changed
        self.root_select.value = 'A'
        scale_box.add(root_label)
        scale_box.add(self.root_select)
        
        # Gam tipi seçimi
        type_label = toga.Label('Gam:', style=Pack(padding_left=10, padding_right=5))
        self.type_select = toga.Selection(
            items=list(SCALE_NAMES_TR.values()),
            style=Pack(width=150)
        )
        self.type_select.on_select = self.on_type_changed
        self.type_select.value = 'Minör Doğal'
        scale_box.add(type_label)
        scale_box.add(self.type_select)
        
        main_box.add(scale_box)
        
        # Klavye canvas'ı
        self.fretboard = FretboardCanvas(self)
        self.fretboard.style = Pack(height=200, padding=(0, 0, 5, 0))
        self.fretboard.set_scale(self.current_scale)
        main_box.add(self.fretboard)
        
        # Box seçimi
        box_label = toga.Label('Box Seçimi:', style=Pack(padding=(5, 0, 5, 0)))
        main_box.add(box_label)
        
        box_button_box = toga.Box(style=Pack(direction=ROW, padding=(0, 0, 5, 0)))
        
        box_names = ['Hepsi', 'Box 1', 'Box 2', 'Box 3', 'Box 4', 'Box 5']
        box_colors = ['#555555', '#32CD32', '#1E90FF', '#9932CC', '#FF8C00', '#DC143C']
        
        self.box_buttons = []
        for i, name in enumerate(box_names):
            btn = toga.Button(
                name,
                on_press=lambda x, idx=i: self.on_box_selected(idx),
                style=Pack(width=65, padding=2, background_color=box_colors[i])
            )
            self.box_buttons.append(btn)
            box_button_box.add(btn)
        
        main_box.add(box_button_box)
        
        # BPM kontrolü
        bpm_box = toga.Box(style=Pack(direction=ROW, padding=(5, 0, 5, 0)))
        
        bpm_label = toga.Label('BPM:', style=Pack(padding_right=5))
        self.bpm_label = toga.Label(str(self.current_bpm), 
                                   style=Pack(width=40, padding_right=5))
        
        bpm_down = toga.Button('-', on_press=lambda x: self.change_bpm(-5),
                              style=Pack(width=35))
        bpm_up = toga.Button('+', on_press=lambda x: self.change_bpm(5),
                            style=Pack(width=35))
        
        bpm_box.add(bpm_label)
        bpm_box.add(bpm_down)
        bpm_box.add(self.bpm_label)
        bpm_box.add(bpm_up)
        
        main_box.add(bpm_box)
        
        # Kontrol butonları
        control_box = toga.Box(style=Pack(direction=ROW, padding=(5, 0, 5, 0)))
        
        self.play_button = toga.Button(
            '▶️ BAŞLAT',
            on_press=self.start_practice,
            style=Pack(width=120, padding=5, background_color='#4CAF50')
        )
        
        self.stop_button = toga.Button(
            '⏹️ DURDUR',
            on_press=self.stop_practice,
            style=Pack(width=120, padding=5, background_color='#f44336')
        )
        
        control_box.add(self.play_button)
        control_box.add(self.stop_button)
        
        main_box.add(control_box)
        
        # Durum
        self.status_label = toga.Label(
            'Hazır - Gam Eğitim Uygulaması',
            style=Pack(padding=(10, 0, 0, 0), text_align=CENTER, color='#888888')
        )
        main_box.add(self.status_label)
        
        # Ana pencereyi ayarla
        self.main_window = toga.MainWindow(title=self.formal_name)
        self.main_window.content = main_box
        self.main_window.show()
    
    def on_root_changed(self, widget):
        """Kök nota değiştiğinde"""
        self.update_scale()
    
    def on_type_changed(self, widget):
        """Gam tipi değiştiğinde"""
        self.update_scale()
    
    def update_scale(self):
        """Gamı güncelle"""
        root = self.root_select.value
        if not root:
            root = 'A'
        
        # Türkçe isimden İngilizce anahtarı bul
        type_name = self.type_select.value
        scale_type = None
        for key, tr_name in SCALE_NAMES_TR.items():
            if tr_name == type_name:
                scale_type = key
                break
        
        if not scale_type:
            scale_type = 'Minor Natural'
        
        self.current_scale = Scale(root, scale_type)
        self.fretboard.set_scale(self.current_scale)
        
        self.status_label.text = f"Mevcut Gam: {root} {type_name}"
    
    def on_box_selected(self, box_num):
        """Box seçildiğinde"""
        self.current_box = box_num
        self.fretboard.set_box(box_num)
        
        if box_num == 0:
            self.status_label.text = "Tüm notalar gösteriliyor"
        else:
            self.status_label.text = f"Box {box_num} seçili"
    
    def change_bpm(self, delta):
        """BPM değiştir"""
        self.current_bpm = max(40, min(300, self.current_bpm + delta))
        self.bpm_label.text = str(self.current_bpm)
    
    def start_practice(self, widget):
        """Pratiği başlat"""
        if self.is_playing:
            return
        
        self.is_playing = True
        self.status_label.text = "🎵 Pratik başlıyor..."
        
        # Box pozisyonlarını al
        if self.current_box > 0:
            notes = self.current_scale.get_scale_shape(self.current_box)
        else:
            notes = self.current_scale.get_fretboard_positions(1, 15)
        
        if not notes:
            self.status_label.text = "⚠️ Bu gam için not bulunamadı"
            self.is_playing = False
            return
        
        # Notaları sırala
        notes = sorted(notes, key=lambda x: (x['string'], x['fret']))
        
        # Ses çal
        self.audio.play_sequence(notes, self.current_bpm, 
                                on_note_played=self.on_note_played,
                                on_finished=self.on_practice_finished)
    
    def on_note_played(self, index, note_info):
        """Her nota çalındığında"""
        self.fretboard.set_highlight(note_info['string'], note_info['fret'])
        self.status_label.text = f"▶️ {note_info['note']} (Tel: {note_info['string']+1}, Perde: {note_info['fret']})"
    
    def on_practice_finished(self):
        """Pratik bittiğinde"""
        self.is_playing = False
        self.fretboard.clear_highlight()
        self.status_label.text = "✅ Pratik tamamlandı!"
    
    def stop_practice(self, widget):
        """Pratiği durdur"""
        self.audio.stop()
        self.is_playing = False
        self.fretboard.clear_highlight()
        self.status_label.text = "⏹️ Durduruldu"


def main():
    return GamEgitimApp()


if __name__ == '__main__':
    app = main()
    app.main_loop()
