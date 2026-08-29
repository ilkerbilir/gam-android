"""Ses Üretimi ve Çalma Motoru - Gerçekçi Gitar Sesi"""

import numpy as np
import sounddevice as sd
from threading import Thread, Event
import time

# Notalar ve frekansları (A4 = 440Hz referans)
NOTES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

# Tel kalınlıkları ve özellikleri (mm cinsinden)
STRING_PROPS = {
    0: {'name': 'E6', 'thickness': 0.82, 'tension': 0.7, 'brightness': 0.3},  # En kalın
    1: {'name': 'A5', 'thickness': 1.02, 'tension': 0.75, 'brightness': 0.4},
    2: {'name': 'D4', 'thickness': 1.27, 'tension': 0.8, 'brightness': 0.5},
    3: {'name': 'G3', 'thickness': 0.97, 'tension': 0.85, 'brightness': 0.6},
    4: {'name': 'B2', 'thickness': 0.74, 'tension': 0.9, 'brightness': 0.7},
    5: {'name': 'E1', 'thickness': 0.53, 'tension': 0.95, 'brightness': 0.85},  # En ince
}

# Standart akord frekansları
STANDARD_TUNING = {
    0: 82.41,   # E2 (6. tel - en kalın)
    1: 110.00,  # A2 (5. tel)
    2: 146.83,  # D3 (4. tel)
    3: 196.00,  # G3 (3. tel)
    4: 246.94,  # B3 (2. tel)
    5: 329.63,  # E4 (1. tel - en ince)
}


def note_to_frequency(note, octave=4):
    """Nota ismini frekansa çevir"""
    note_idx = NOTES.index(note)
    a_idx = NOTES.index('A')  # A4 = 440Hz
    semitone_diff = note_idx - a_idx
    octave_diff = octave - 4
    freq = 440 * (2 ** ((semitone_diff + octave_diff * 12) / 12))
    return freq


def string_note_to_frequency(string_num, fret):
    """Tel ve perde numarasından frekans hesapla"""
    base_freq = STANDARD_TUNING[string_num]
    # Her perde yarım perde (semitone) yukarı çıkar
    freq = base_freq * (2 ** (fret / 12))
    return freq


def generate_guitar_tone(freq, duration=0.4, string_num=3, sample_rate=44100, volume=0.5):
    """
    Gerçekçi gitar tonu üret
    
    Özellikler:
    - Sawtooth (testere dişi) dalga formu
    - Bol harmonikler
    - Attack (saldırı) - telli saldırı
    - Decay (azalma) - zamanla sönme
    - Tel karakteri (kalınlığa göre)
    """
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    
    # Tel özelliklerini al
    props = STRING_PROPS.get(string_num, STRING_PROPS[3])
    brightness = props['brightness']
    tension = props['tension']
    
    # 1. Sawtooth dalga formu (gerçekçi telli enstrüman sesi)
    wave = np.zeros_like(t)
    harmonics = int(8 + brightness * 8)  # 8-16 arası harmonik
    
    for h in range(1, harmonics + 1):
        # Harmonik genliği: higher harmonics = brighter
        amplitude = (1.0 / h) * (1 + brightness * 0.5 * np.sin(h * 0.3))
        
        # Faz kayması (daha doğal ses için)
        phase = np.random.uniform(0, 0.1) if h > 1 else 0
        
        wave += amplitude * np.sin(2 * np.pi * freq * h * t + phase)
    
    # 2. Karakteristik harmonikler (gitarın özgü)
    # 5. ve 7. harmonikler (gitar tınlaması)
    wave += 0.15 * np.sin(2 * np.pi * freq * 5 * t) * np.exp(-t * 8)
    wave += 0.1 * np.sin(2 * np.pi * freq * 7 * t) * np.exp(-t * 10)
    
    # 3. Attack (saldırı) - telli saldırı
    # Başta keskin, sonra hızlı azalan
    attack_time = 0.003  # 3ms saldırı
    attack = np.ones_like(t)
    attack_mask = t < attack_time
    attack[attack_mask] = np.linspace(0, 1, attack_mask.sum())
    
    # Telli saldırı (pickup）
    pickup_attack = np.exp(-t * 15) * 0.3
    attack = attack * (1 + pickup_attack)
    
    wave *= attack
    
    # 4. Decay (azalma) - zamanla sönme
    # Kalın teller daha uzun süre çınlar
    decay_rate = 1.5 + (1 - tension) * 2  # Kalın tel = yavaş sönme
    decay = np.exp(-t * decay_rate)
    wave *= decay
    
    # 5. Sustain (sürme) - orta kısım
    sustain_level = 0.3 + tension * 0.3
    sustain = sustain_level + (1 - sustain_level) * np.exp(-t * 3)
    wave *= sustain
    
    # 6. Release (serbest bırakma) - sonda yumuşak bitiş
    release_start = duration * 0.85
    release_mask = t > release_start
    if release_mask.any():
        release = np.ones_like(t)
        release_t = (t[release_mask] - release_start) / (duration - release_start)
        release[release_mask] = 1 - release_t ** 2  # Kuadratik azalma
        wave *= release
    
    # 7. Hafif distortion (bozulma) - karakter ekler
    drive = 1.2 + brightness * 0.3
    wave = np.tanh(wave * drive)
    
    # 8. Rezonans (gövde tınlaması)
    resonance_freq = 80 + string_num * 20  # Tel kalınlığına göre
    resonance = 0.05 * np.sin(2 * np.pi * resonance_freq * t) * np.exp(-t * 5)
    wave += resonance
    
    # 9. Tel gürültüsü (çok hafif - tınlama hissi)
    noise = np.random.normal(0, 0.008, len(wave))
    noise_attack = np.exp(-t * 20)  # Sadece başta
    wave += noise * noise_attack
    
    # 10. Fade-in/out (pop sesini önler)
    fade_samples = int(0.005 * sample_rate)
    if fade_samples > 0 and len(wave) > fade_samples * 2:
        wave[:fade_samples] *= np.linspace(0, 1, fade_samples)
        wave[-fade_samples:] *= np.linspace(1, 0, fade_samples)
    
    # Ses seviyesi ve normalize
    wave = wave / (np.max(np.abs(wave)) + 1e-10)  # Normalize
    wave *= volume * 0.7  # Ses seviyesi
    
    return wave.astype(np.float32)


def generate_click(sample_rate=44100, volume=0.3):
    """Metronom click sesi üret"""
    duration = 0.04
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    
    # Ahşap click sesi (tiki)
    wave = np.sin(2 * np.pi * 1200 * t) * 0.6
    wave += np.sin(2 * np.pi * 800 * t) * 0.4
    wave *= np.exp(-t * 80)
    
    wave *= volume
    return wave.astype(np.float32)


def generate_downbeat(sample_rate=44100, volume=0.4):
    """Metronom vurgulu tik (downbeat) sesi üret"""
    duration = 0.06
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    
    # Daha yüksek, daha belirgin
    wave = np.sin(2 * np.pi * 1500 * t) * 0.5
    wave += np.sin(2 * np.pi * 2000 * t) * 0.3
    wave += np.sin(2 * np.pi * 1000 * t) * 0.2
    wave *= np.exp(-t * 60)
    
    wave *= volume
    return wave.astype(np.float32)


class AudioEngine:
    """Ses çalma motoru - Gerçekçi gitar sesi"""
    
    def __init__(self):
        self.is_playing = False
        self.sample_rate = 44100
        self.volume = 0.5
        self._stop_event = Event()
        self._thread = None
    
    def play_note(self, note, octave=4, duration=0.4, string_num=None):
        """Tek bir notayı eşzamanlı olarak çal"""
        freq = note_to_frequency(note, octave)
        if string_num is None:
            # Frekansa göre tel tahmini
            string_num = self._guess_string(freq)
        wave = generate_guitar_tone(freq, duration, string_num, self.sample_rate, self.volume)
        sd.play(wave, self.sample_rate)
    
    def play_note_async(self, note, octave=4, duration=0.4, string_num=None):
        """Notayı arka planda çal (bloklamadan)"""
        freq = note_to_frequency(note, octave)
        if string_num is None:
            string_num = self._guess_string(freq)
        wave = generate_guitar_tone(freq, duration, string_num, self.sample_rate, self.volume)
        sd.play(wave, self.sample_rate, blocking=False)
    
    def play_note_on_string(self, string_num, fret, duration=0.4):
        """Belirli bir telde ve perdede notayı çal"""
        freq = string_note_to_frequency(string_num, fret)
        wave = generate_guitar_tone(freq, duration, string_num, self.sample_rate, self.volume)
        sd.play(wave, self.sample_rate, blocking=False)
    
    def _guess_string(self, freq):
        """Frekansa göre en olası teli tahmin et"""
        min_diff = float('inf')
        best_string = 3
        for s, base_freq in STANDARD_TUNING.items():
            # Bu telden çalınabilecek frekans aralığı (0-24 perde)
            low = base_freq
            high = base_freq * (2 ** (24/12))
            if low <= freq <= high:
                # Bu telde mümkün
                diff = abs(freq - base_freq * (2 ** (round(12 * np.log2(freq/base_freq)) / 12)))
                if diff < min_diff:
                    min_diff = diff
                    best_string = s
        return best_string
    
    def play_click(self):
        """Metronom tik sesi çal"""
        wave = generate_click(self.sample_rate, self.volume * 0.5)
        sd.play(wave, self.sample_rate, blocking=False)
    
    def play_downbeat(self):
        """Metronom vurgulu tik sesi çal"""
        wave = generate_downbeat(self.sample_rate, self.volume * 0.6)
        sd.play(wave, self.sample_rate, blocking=False)
    
    def stop(self):
        """Çalmayı durdur"""
        sd.stop()
        self._stop_event.set()
    
    def set_volume(self, volume):
        """Ses seviyesini ayarla (0.0 - 1.0)"""
        self.volume = max(0.0, min(1.0, volume))
    
    def play_sequence(self, notes, bpm=120, on_note_played=None, on_finished=None):
        """Nota dizisini belirli bir tempoda çal"""
        if self.is_playing:
            return
        
        self.is_playing = True
        self._stop_event.clear()
        
        def _play_thread():
            interval = 60.0 / bpm
            
            for i, note_info in enumerate(notes):
                if self._stop_event.is_set():
                    break
                
                note = note_info['note']
                string_num = note_info.get('string', 3)
                fret = note_info.get('fret', 0)
                
                # Tel ve perdeden çal
                self.play_note_on_string(string_num, fret, duration=interval * 0.9)
                
                if on_note_played:
                    on_note_played(i, note_info)
                
                time.sleep(interval)
            
            self.is_playing = False
            if on_finished:
                on_finished()
        
        self._thread = Thread(target=_play_thread, daemon=True)
        self._thread.start()
    
    def play_scale(self, scale, box_positions=None, bpm=120, 
                   direction='both', on_note_played=None, on_beat=None):
        """Gamı çal"""
        if box_positions:
            notes = sorted(box_positions, key=lambda x: (x['string'], x['fret']))
        else:
            notes = scale.get_fretboard_positions(1, 24)
            notes = sorted(notes, key=lambda x: (x['string'], x['fret']))
        
        if not notes:
            return
        
        if direction == 'down':
            notes = list(reversed(notes))
        elif direction == 'both':
            notes = notes + list(reversed(notes))
        
        self.play_sequence(notes, bpm, on_note_played)
    
    def is_busy(self):
        """Ses çalınıyor mu?"""
        return self.is_playing


class Metronome:
    """Metronom sınıfı"""
    
    def __init__(self, audio_engine):
        self.audio_engine = audio_engine
        self.bpm = 120
        self.is_running = False
        self.beat_count = 0
        self._stop_event = Event()
        self._thread = None
        self.on_tick = None
    
    def start(self, bpm=120):
        """Metronomu başlat"""
        if self.is_running:
            return
        
        self.bpm = bpm
        self.is_running = True
        self.beat_count = 0
        self._stop_event.clear()
        
        def _metronome_thread():
            interval = 60.0 / self.bpm
            
            while not self._stop_event.is_set():
                if self.beat_count % 4 == 0:
                    self.audio_engine.play_downbeat()
                else:
                    self.audio_engine.play_click()
                
                self.beat_count += 1
                
                if self.on_tick:
                    self.on_tick(self.beat_count)
                
                time.sleep(interval)
        
        self._thread = Thread(target=_metronome_thread, daemon=True)
        self._thread.start()
    
    def stop(self):
        """Metronomu durdur"""
        self.is_running = False
        self._stop_event.set()
    
    def set_bpm(self, bpm):
        """BPM ayarla"""
        self.bpm = max(40, min(300, bpm))
    
    def get_beat(self):
        """Mevcut vuruşu döndür (1-4 arası)"""
        return (self.beat_count % 4) + 1


if __name__ == "__main__":
    # Test
    engine = AudioEngine()
    
    print("Test: Gitar sesi - A notası (3. tel, 2. perde)...")
    engine.play_note_on_string(2, 2, 0.8)
    time.sleep(1.0)
    
    print("Test: Gitar sesi - E notası (1. tel, açık)...")
    engine.play_note_on_string(5, 0, 0.8)
    time.sleep(1.0)
    
    print("Test: Click sesi...")
    engine.play_click()
    time.sleep(0.2)
    
    print("Test tamamlandı!")
