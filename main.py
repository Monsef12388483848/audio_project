import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import numpy as np
from engine import AudioEngine
from effects import AudioEffects
from mixer import MultiTrackMixer
from visualizer import AudioVisualizer
import os


class AudioApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Digital Audio Processor - Project 2")
        self.root.geometry("1100x850")
        self.root.configure(bg="#f0f2f5")

        self.engine = AudioEngine()
        self.effects = AudioEffects()
        self.mixer = MultiTrackMixer()

        self.current_audio = None
        self.current_sr = 44100

        self.setup_ui()

    def setup_ui(self):
        style = ttk.Style()
        style.theme_use('clam')

        self.main_frame = tk.Frame(self.root, bg="#f0f2f5")
        self.main_frame.pack(fill='both', expand=True, padx=15, pady=15)

        self.control_panel = tk.LabelFrame(
            self.main_frame,
            text="Control Panel",
            font=("Arial", 11, "bold"),
            bg="#ffffff",
            padx=10,
            pady=10
        )
        self.control_panel.pack(side='left', fill='y', padx=5, pady=5)

        input_frame = tk.LabelFrame(self.control_panel, text="1. Audio Input", bg="#ffffff")
        input_frame.pack(fill='x', pady=5, padx=5)

        tk.Button(
            input_frame,
            text="Record Audio",
            command=self.toggle_record,
            bg="#d9534f",
            fg="white",
            font=("Arial", 9, "bold")
        ).pack(fill='x', pady=2, padx=5)

        tk.Button(
            input_frame,
            text="Import Audio File",
            command=self.import_audio,
            bg="#0275d8",
            fg="white",
            font=("Arial", 9, "bold")
        ).pack(fill='x', pady=2, padx=5)

        playback_frame = tk.LabelFrame(self.control_panel, text="2. Playback Control", bg="#ffffff")
        playback_frame.pack(fill='x', pady=5, padx=5)

        tk.Button(
            playback_frame,
            text="▶ Play",
            command=self.play_audio,
            bg="#5cb85c",
            fg="white",
            font=("Arial", 9, "bold")
        ).pack(side='left', fill='x', expand=True, pady=3, padx=2)

        tk.Button(
            playback_frame,
            text="⏹ Stop",
            command=self.stop_audio,
            bg="#f0ad4e",
            fg="white",
            font=("Arial", 9, "bold")
        ).pack(side='left', fill='x', expand=True, pady=3, padx=2)

        tk.Button(
            playback_frame,
            text="⏸️ pause",
            command=self.pause_audio,
            bg="#f0ad4e",
            fg="white",
            font=("Arial", 9, "bold")
        ).pack(side='left', fill='x', expand=True, pady=3, padx=2)

        effects_frame = tk.LabelFrame(self.control_panel, text="3. Sound Effects", bg="#ffffff")
        effects_frame.pack(fill='x', pady=5, padx=5)

        tk.Button(effects_frame, text="Chipmunk Effect", command=self.apply_chipmunk).pack(fill='x', pady=2)
        tk.Button(effects_frame, text="Distortion", command=self.apply_distortion).pack(fill='x', pady=2)
        tk.Button(effects_frame, text="Fade In", command=self.apply_fade_in).pack(fill='x', pady=2)
        tk.Button(effects_frame, text="Fade Out", command=self.apply_fade_out).pack(fill='x', pady=2)

        tk.Label(effects_frame, text="Effect Intensity:", bg="#ffffff").pack(pady=(5, 0))

        self.intensity_slider = tk.Scale(
            effects_frame,
            from_=0.1,
            to=2.0,
            resolution=0.1,
            orient='horizontal',
            bg="#ffffff"
        )
        self.intensity_slider.set(1.0)
        self.intensity_slider.pack(fill='x', padx=5)

        edit_frame = tk.LabelFrame(self.control_panel, text="4. Edit Audio", bg="#ffffff")
        edit_frame.pack(fill='x', pady=5, padx=5)

        tk.Button(edit_frame, text="Trim (First 5s)", command=self.trim_audio).pack(fill='x', pady=2, padx=5)
        tk.Button(edit_frame, text="Repeat (2x)", command=self.repeat_audio).pack(fill='x', pady=2, padx=5)

        synth_frame = tk.LabelFrame(self.control_panel, text="5. Basic Synthesis", bg="#ffffff")
        synth_frame.pack(fill='x', pady=5, padx=5)

        tk.Button(synth_frame, text="Generate Sine Tone", command=self.generate_tone).pack(fill='x', pady=2, padx=5)

        mixer_frame = tk.LabelFrame(self.control_panel, text="6. Multi-Track Mixer", bg="#ffffff")
        mixer_frame.pack(fill='x', pady=5, padx=5)

        tk.Button(mixer_frame, text="Add Track to Mixer", command=self.add_to_mixer).pack(fill='x', pady=2, padx=5)
        tk.Button(mixer_frame, text="Mix & Play Output", command=self.mix_and_play).pack(fill='x', pady=2, padx=5)

        export_frame = tk.LabelFrame(self.control_panel, text="7. Export & Save", bg="#ffffff")
        export_frame.pack(fill='x', pady=5, padx=5)

        tk.Button(
            export_frame,
            text="Export Output",
            command=self.export_audio,
            bg="#292b2c",
            fg="white",
            font=("Arial", 9, "bold")
        ).pack(fill='x', pady=2, padx=5)

        tk.Button(
            export_frame,
            text="Save Visualization",
            command=self.save_vis,
            bg="#292b2c",
            fg="white",
            font=("Arial", 9, "bold")
        ).pack(fill='x', pady=2, padx=5)

        self.vis_panel = tk.LabelFrame(
            self.main_frame,
            text="Audio Visualizer",
            font=("Arial", 11, "bold"),
            bg="#ffffff"
        )
        self.vis_panel.pack(side='right', fill='both', expand=True, padx=10, pady=5)

        self.visualizer = AudioVisualizer(self.vis_panel)

    def toggle_record(self):
        if not self.engine.recording:
            self.engine.start_recording()
            messagebox.showinfo("Recording", "Recording started...")
        else:
            data = self.engine.stop_recording()
            if data is not None:
                self.current_audio = data
                self.current_sr = self.engine.sample_rate
                self.update_vis()
                messagebox.showinfo("Recording", "Recording stopped and loaded.")

    def import_audio(self):
        file_path = filedialog.askopenfilename(filetypes=[("Audio Files", "*.wav *.mp3 *.flac")])
        if file_path:
            try:
                self.current_audio, self.current_sr = self.engine.load_audio(file_path)
                self.update_vis()
                messagebox.showinfo("Success", "File imported successfully.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load audio: {e}")

    def play_audio(self):
        if self.current_audio is not None:
            self.engine.play_audio(self.current_audio, self.current_sr)
        else:
            messagebox.showwarning("Warning", "No audio loaded.")

    def stop_audio(self):
        self.engine.stop_playback()

    def pause_audio(self):
        self.engine.r

    def update_vis(self):
        if self.current_audio is not None:
            self.visualizer.update_plots(self.current_audio, self.current_sr)

    def apply_chipmunk(self):
        if self.current_audio is not None:
            intensity = self.intensity_slider.get()
            self.current_audio = self.effects.chipmunk_effect(
                self.current_audio,
                self.current_sr,
                intensity
            )
            self.update_vis()

    def apply_distortion(self):
        if self.current_audio is not None:
            intensity = self.intensity_slider.get() / 2.0
            self.current_audio = self.effects.distortion_effect(self.current_audio, intensity)
            self.update_vis()

    def apply_fade_in(self):
        if self.current_audio is not None:
            self.current_audio = self.effects.fade_in(self.current_audio, self.current_sr)
            self.update_vis()

    def apply_fade_out(self):
        if self.current_audio is not None:
            self.current_audio = self.effects.fade_out(self.current_audio, self.current_sr)
            self.update_vis()

    def trim_audio(self):
        if self.current_audio is not None:
            self.current_audio = self.engine.cut_audio(self.current_audio, 0, 5000, self.current_sr)
            self.update_vis()

    def repeat_audio(self):
        if self.current_audio is not None:
            self.current_audio = self.engine.repeat_audio(self.current_audio, 2)
            self.update_vis()

    def generate_tone(self):
        self.current_audio = self.engine.synthesize_tone(440, 2.0, 'sine')
        self.current_sr = 44100
        self.update_vis()

    def add_to_mixer(self):
        if self.current_audio is not None:
            self.mixer.add_track(self.current_audio, self.current_sr)
            messagebox.showinfo("Mixer", "Track added successfully.")

    def mix_and_play(self):
        mixed_data, sr = self.mixer.mix()
        if mixed_data is not None:
            self.current_audio = mixed_data
            self.current_sr = sr
            self.update_vis()
            self.play_audio()
        else:
            messagebox.showwarning("Warning", "Mixer is empty.")

    def export_audio(self):
        if self.current_audio is not None:
            file_path = filedialog.asksaveasfilename(defaultextension=".wav")
            if file_path:
                self.engine.save_audio(file_path, self.current_audio, self.current_sr)
                messagebox.showinfo("Export", "Audio exported successfully.")
        else:
            messagebox.showwarning("Warning", "No audio to export.")

    def save_vis(self):
        if self.current_audio is not None:
            file_path = filedialog.asksaveasfilename(defaultextension=".png")
            if file_path:
                self.visualizer.save_visualization(file_path)
                messagebox.showinfo("Export", "Visualization saved successfully.")
        else:
            messagebox.showwarning("Warning", "No visualization to save.")


if __name__ == "__main__":
    root = tk.Tk()
    app = AudioApp(root)
    root.mainloop()