"""
Gam Eğitim Uygulaması - Flet (Flutter tabanlı)
"""

import flet as ft
from core.scales import Scale, NOTES, SCALE_INTERVALS, SCALE_NAMES_TR
from core.audio_engine import AudioEngine


def main(page: ft.Page):
    page.title = "Gam Eğitim Uygulaması"
    page.theme_mode = ft.ThemeMode.DARK
    page.window.width = 1050
    page.window.height = 750
    page.padding = 10

    audio = AudioEngine()
    current_scale = [Scale('A', 'Minor Natural')]
    current_box = [0]
    is_playing = [False]
    current_bpm = [120]

    NUM_FRETS = 15
    STRING_NAMES = ['E', 'A', 'D', 'G', 'B', 'e']
    BOX_COLORS = ['#32CD32', '#1E90FF', '#9932CC', '#FF8C00', '#DC143C']

    fretboard_column = ft.Column(spacing=2)

    def draw_fretboard():
        fretboard_column.controls.clear()
        positions = current_scale[0].get_fretboard_positions(1, NUM_FRETS)
        box_positions = current_scale[0].get_scale_shape(current_box[0]) if current_box[0] > 0 else []

        for string_idx in range(6):
            row_controls = [
                ft.Container(
                    content=ft.Text(STRING_NAMES[string_idx], size=12, weight=ft.FontWeight.BOLD, color='#CCCCCC'),
                    width=28,
                    alignment=ft.Alignment(1, 0),
                    margin=ft.Margin(left=0, top=0, right=4, bottom=0),
                )
            ]

            for fret in range(1, NUM_FRETS + 1):
                note_info = None
                for pos in positions:
                    if pos['string'] == string_idx and pos['fret'] == fret:
                        note_info = pos
                        break

                if note_info:
                    is_root = note_info['is_root']
                    in_box = any(bp['string'] == string_idx and bp['fret'] == fret for bp in box_positions) if box_positions else False

                    if current_box[0] == 0:
                        color = '#DC143C' if is_root else '#32CD32'
                    elif in_box:
                        color = '#FF4444' if is_root else BOX_COLORS[current_box[0] - 1]
                    else:
                        color = '#444444'

                    cell = ft.Container(
                        content=ft.Text(note_info['note'], size=10, color='white', weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                        width=48,
                        height=28,
                        bgcolor=color,
                        border_radius=14,
                        alignment=ft.Alignment(0, 0),
                    )
                else:
                    cell = ft.Container(width=48, height=28, bgcolor='#2A2A2A', border_radius=3)

                row_controls.append(cell)

            fretboard_column.controls.append(ft.Row(controls=row_controls, spacing=2, vertical_alignment=ft.CrossAxisAlignment.CENTER))

        fret_labels = [ft.Container(width=28)]
        for fret in range(1, NUM_FRETS + 1):
            fret_labels.append(ft.Container(content=ft.Text(str(fret), size=9, color='#666666', text_align=ft.TextAlign.CENTER), width=48, alignment=ft.Alignment(0, 0)))
        fretboard_column.controls.append(ft.Row(controls=fret_labels, spacing=2))
        page.update()

    draw_fretboard()

    def update_scale(*args):
        root = root_dropdown.value or 'A'
        type_key = type_dropdown.value or 'Minor Natural'
        current_scale[0] = Scale(root, type_key)
        draw_fretboard()
        status_text.value = f"Mevcut Gam: {root} {SCALE_NAMES_TR.get(type_key, type_key)}"
        page.update()

    root_dropdown = ft.Dropdown(
        width=100,
        label="Kök",
        options=[ft.dropdown.Option(n) for n in NOTES],
        value="A",
        on_select=update_scale,
    )

    type_dropdown = ft.Dropdown(
        width=180,
        label="Gam Tipi",
        options=[ft.dropdown.Option(k) for k in SCALE_NAMES_TR.keys()],
        value="Minor Natural",
        on_select=update_scale,
    )

    def on_box_click(box_num):
        current_box[0] = box_num
        for i, btn in enumerate(box_buttons):
            if i == box_num:
                btn.bgcolor = '#FFFFFF'
                btn.content = ft.Text(box_names[i], size=11, color='#000000', weight=ft.FontWeight.BOLD)
            else:
                btn.bgcolor = BOX_BG_COLORS[i]
                btn.content = ft.Text(box_names[i], size=11, color='#FFFFFF', weight=ft.FontWeight.BOLD)
        draw_fretboard()
        page.update()

    box_names = ['Hepsi', 'Box 1', 'Box 2', 'Box 3', 'Box 4', 'Box 5']
    BOX_BG_COLORS = ['#555555'] + BOX_COLORS
    box_buttons = []
    for i, name in enumerate(box_names):
        btn = ft.Container(
            content=ft.Text(name, size=11, color='white', weight=ft.FontWeight.BOLD),
            width=65,
            height=32,
            bgcolor=BOX_BG_COLORS[i],
            border_radius=5,
            alignment=ft.Alignment(0, 0),
            on_click=lambda e, idx=i: on_box_click(idx),
            ink=True,
        )
        box_buttons.append(btn)

    bpm_display = ft.Text(str(current_bpm[0]), size=16, weight=ft.FontWeight.BOLD)

    def change_bpm(delta):
        current_bpm[0] = max(40, min(300, current_bpm[0] + delta))
        bpm_display.value = str(current_bpm[0])
        page.update()

    status_text = ft.Text("Hazır", size=12, color='#888888')
    note_info_text = ft.Text("", size=14, weight=ft.FontWeight.BOLD, color='#FFD700')

    def start_practice(e):
        if is_playing[0]:
            return
        is_playing[0] = True
        status_text.value = "Pratik basliyor..."
        page.update()

        notes = current_scale[0].get_scale_shape(current_box[0]) if current_box[0] > 0 else current_scale[0].get_fretboard_positions(1, NUM_FRETS)
        if not notes:
            status_text.value = "Bu gam icin not bulunamadi"
            is_playing[0] = False
            page.update()
            return

        notes = sorted(notes, key=lambda x: (x['string'], x['fret']))

        def on_note(idx, ni):
            note_info_text.value = f"{ni['note']}  Tel:{ni['string']+1}  Perde:{ni['fret']}"
            page.update()

        def on_done():
            is_playing[0] = False
            note_info_text.value = ""
            status_text.value = "Pratik tamamlandi!"
            page.update()

        audio.play_sequence(notes, current_bpm[0], on_note, on_done)

    def stop_practice(e):
        audio.stop()
        is_playing[0] = False
        note_info_text.value = ""
        status_text.value = "Durduruldu"
        page.update()

    play_btn = ft.Button("BASLAT", on_click=start_practice, bgcolor='#4CAF50', color='white', width=130, height=42)
    stop_btn = ft.Button("DURDUR", on_click=stop_practice, bgcolor='#f44336', color='white', width=130, height=42)

    main_column = ft.Column(
        controls=[
            ft.Text("GAM EGITIM UYGULAMASI", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(height=1),
            ft.Row(controls=[root_dropdown, type_dropdown], vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ft.Container(content=fretboard_column, bgcolor='#1A1A1A', border_radius=8, padding=8),
            ft.Row(controls=[
                ft.Text("Box:", size=12, weight=ft.FontWeight.BOLD, color='#CCCCCC'),
            ] + box_buttons, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ft.Row(
                controls=[
                    ft.Row(controls=[
                        ft.Text("BPM:", size=12, color='#CCCCCC'),
                        ft.Button("-", on_click=lambda e: change_bpm(-5), width=35, height=32),
                        bpm_display,
                        ft.Button("+", on_click=lambda e: change_bpm(5), width=35, height=32),
                    ]),
                    ft.Row(controls=[play_btn, stop_btn]),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            note_info_text,
            ft.Divider(height=1),
            status_text,
        ],
        scroll=ft.ScrollMode.AUTO,
        spacing=6,
    )

    page.add(main_column)


if __name__ == "__main__":
    ft.app(target=main)
