import numpy as np
import sounddevice as sd
import soundfile as sf
import threading


class AudioEngine:
    def __init__(self):
        self.sample_rate = 44100
        self.channels = 2
        self.recording = False
        self.recorded_data = []
        self.stream = None
        self.playback_thread = None
        self.is_playing = False

    def start_recording(self):
        self.recording = True
        self.recorded_data = []

        def callback(indata, frames, time, status):
            if self.recording:
                self.recorded_data.append(indata.copy())

        self.stream = sd.InputStream(samplerate=self.sample_rate, channels=self.channels, callback=callback)
        self.stream.start()

    def stop_recording(self):
        self.recording = False
        if self.stream:
            self.stream.stop()
            self.stream.close()
        if self.recorded_data:
            return np.concatenate(self.recorded_data, axis=0)
        return None

    def play_audio(self, data, samplerate=None):
        if samplerate is None:
            samplerate = self.sample_rate

        def play():
            self.is_playing = True
            sd.play(data, samplerate)
            sd.wait()
            self.is_playing = False

        self.playback_thread = threading.Thread(target=play)
        self.playback_thread.start()

    def stop_playback(self):
        sd.stop()
        self.is_playing = False

    def load_audio(self, file_path):
        data, samplerate = sf.read(file_path)
        return data, samplerate

    def save_audio(self, file_path, data, samplerate):
        sf.write(file_path, data, samplerate)

    def cut_audio(self, data, start_ms, end_ms, samplerate):
        start_sample = int((start_ms / 1000) * samplerate)
        end_sample = int((end_ms / 1000) * samplerate)
        return data[start_sample:end_sample]

    def repeat_audio(self, data, times):
        return np.tile(data, (times, 1))

    def synthesize_tone(self, frequency, duration, wave_type='sine'):
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        if wave_type == 'sine':
            tone = np.sin(frequency * t * 2 * np.pi)
        elif wave_type == 'square':
            tone = np.sign(np.sin(frequency * t * 2 * np.pi))
        elif wave_type == 'sawtooth':
            tone = 2 * (t * frequency - np.floor(0.5 + t * frequency))

        tone = np.vstack((tone, tone)).T
        return tone.astype(np.float32)