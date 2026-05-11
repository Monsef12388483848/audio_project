import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class AudioVisualizer:
    def __init__(self, parent_frame):
        self.parent_frame = parent_frame
        self.fig, (self.ax_wave, self.ax_spec) = plt.subplots(2, 1, figsize=(6, 4))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.parent_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)

        self.ax_wave.set_title("Waveform (Time Domain)")
        self.ax_spec.set_title("Spectrogram (Frequency Domain)")
        self.fig.tight_layout()

    def update_plots(self, data, samplerate):
        self.ax_wave.clear()
        self.ax_spec.clear()

        data = np.asarray(data)
        if data.ndim > 1:
            vis_data = data[:, 0]
        else:
            vis_data = data

        time = np.linspace(0, len(vis_data) / samplerate, num=len(vis_data))
        self.ax_wave.plot(time, vis_data, color='blue')
        self.ax_wave.set_title("Waveform (Time Domain)")
        self.ax_wave.set_xlabel("Time (s)")
        self.ax_wave.set_ylabel("Amplitude")

        if len(vis_data) > 256:
            self.ax_spec.specgram(vis_data, Fs=samplerate, cmap='viridis')
        else:
            self.ax_spec.plot([0], [0])

        self.ax_spec.set_title("Spectrogram (Frequency Domain)")
        self.ax_spec.set_xlabel("Time (s)")
        self.ax_spec.set_ylabel("Frequency (Hz)")

        self.fig.tight_layout()
        self.canvas.draw()

    def save_visualization(self, file_path):
        self.fig.savefig(file_path)