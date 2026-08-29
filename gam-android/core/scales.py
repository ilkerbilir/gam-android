"""Gam verileri ve mantığı - Scale Data and Logic"""

# Notalar ve perde numaraları
NOTES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

# Gam tipleri ve aralıkları (semiton cinsinden)
SCALE_INTERVALS = {
    'Major':           [0, 2, 4, 5, 7, 9, 11],
    'Minor Natural':   [0, 2, 3, 5, 7, 8, 10],
    'Minor Harmonic':  [0, 2, 3, 5, 7, 8, 11],
    'Minor Melodic':   [0, 2, 3, 5, 7, 9, 11],
    'Pentatonic Major':[0, 2, 4, 7, 9],
    'Pentatonic Minor':[0, 3, 5, 7, 10],
    'Blues':           [0, 3, 5, 6, 7, 10],
    'Dorian':          [0, 2, 3, 5, 7, 9, 10],
    'Mixolydian':      [0, 2, 4, 5, 7, 9, 10],
}

# Gam isimleri (Türkçe)
SCALE_NAMES_TR = {
    'Major': 'Majör',
    'Minor Natural': 'Minör Doğal',
    'Minor Harmonic': 'Minör Harmonik',
    'Minor Melodic': 'Minör Melodik',
    'Pentatonic Major': 'Pentatonik Majör',
    'Pentatonic Minor': 'Pentatonik Minör',
    'Blues': 'Blues',
    'Dorian': 'Dorien',
    'Mixolydian': 'Miksolidien',
}

# Parmak isimleri
FINGER_NAMES = {
    0: 'Açık (0)',
    1: 'İşaret',
    2: 'Orta',
    3: 'Yüzük',
    4: 'Küçük',
    5: 'Küçük (uzatma)',
}

class Scale:
    """Gam sınıfı"""
    
    def __init__(self, root: str, scale_type: str):
        """
        root: Kök notası (örn: 'A')
        scale_type: Gam tipi (örn: 'Minor Natural')
        """
        self.root = root.upper()
        self.scale_type = scale_type
        self.intervals = SCALE_INTERVALS[scale_type]
        self.notes = self._calculate_notes()
    
    def _calculate_notes(self):
        """Gam notalarını hesapla"""
        root_idx = NOTES.index(self.root)
        notes = []
        for interval in self.intervals:
            note_idx = (root_idx + interval) % 12
            notes.append(NOTES[note_idx])
        return notes
    
    def get_note_at_fret(self, string: int, fret: int) -> str:
        """Belirli tele ve perdeye gelen notayı bul"""
        # Standart akord: E A D G B E (kalından inceye)
        string_notes = [4, 9, 2, 7, 11, 4]  # E=4, A=9, D=2, G=7, B=11, E=4
        note_idx = (string_notes[string] + fret) % 12
        return NOTES[note_idx]
    
    def get_fretboard_positions(self, start_fret=1, end_fret=24):
        """Klavye üzerindeki gam pozisyonlarını bul"""
        positions = []
        for string in range(6):
            for fret in range(start_fret, end_fret + 1):
                note = self.get_note_at_fret(string, fret)
                if note in self.notes:
                    positions.append({
                        'string': string,
                        'fret': fret,
                        'note': note,
                        'is_root': note == self.root,
                        'degree': self.notes.index(note) + 1
                    })
        return positions
    
    def get_scale_shape(self, box_number=1):
        """
        5'li gam kalıplarını döndür (Box 1-5)
        Her box 4-5 perde genişliğinde
        box_number: 1-5 arası
        """
        if box_number < 1 or box_number > 5:
            return []
        
        # Kök notanın 6. teldeki (E) pozisyonunu bul
        root_fret = self._find_root_on_string(6)
        
        # Box başlangıç perdesini hesapla
        # Box 1: root'un olduğu box
        box_start = root_fret + (box_number - 1) * 3
        box_end = box_start + 4
        
        shape = []
        for string in range(6):
            for fret in range(box_start, box_end + 1):
                note = self.get_note_at_fret(string, fret)
                if note in self.notes:
                    shape.append({
                        'string': string,
                        'fret': fret,
                        'note': note,
                        'is_root': note == self.root
                    })
        return shape
    
    def _find_root_on_string(self, string_num):
        """Belirli bir telde kök notanın ilk pozisyonunu bul"""
        string_notes = [4, 9, 2, 7, 11, 4]  # E A D G B E
        root_idx = NOTES.index(self.root)
        open_note = string_notes[string_num - 1]
        
        for fret in range(25):
            if (open_note + fret) % 12 == root_idx:
                return fret
        return 0
    
    def get_box_info(self, box_number=1):
        """Box hakkında bilgi döndür"""
        shape = self.get_scale_shape(box_number)
        if not shape:
            return None
        
        frets = [pos['fret'] for pos in shape]
        min_fret = min(frets)
        max_fret = max(frets)
        root_count = sum(1 for pos in shape if pos['is_root'])
        
        return {
            'box_number': box_number,
            'min_fret': min_fret,
            'max_fret': max_fret,
            'note_count': len(shape),
            'root_count': root_count,
            'shape': shape
        }
    
    def __str__(self):
        return f"{self.root} {SCALE_NAMES_TR.get(self.scale_type, self.scale_type)}: {' - '.join(self.notes)}"


def get_all_scales():
    """Tüm gamları döndür"""
    scales = []
    for root in NOTES:
        for scale_type in SCALE_INTERVALS.keys():
            scales.append(Scale(root, scale_type))
    return scales


def get_scale_by_name(root: str, scale_type: str):
    """İsme göre gam döndür"""
    return Scale(root, scale_type)


if __name__ == "__main__":
    # Test
    a_minor = Scale('A', 'Minor Natural')
    print(a_minor)
    print(f"Notalar: {a_minor.notes}")
    print(f"Pozisyonlar: {len(a_minor.get_fretboard_positions())}")
