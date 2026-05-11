import numpy as np
from scipy import signal


class AudioEffects:

    @staticmethod
    def chipmunk_effect(data, samplerate, intensity=1.5):
        effective_intensity = max(intensity, 1.2)
        new_length = int(len(data) / effective_intensity)

        if data.ndim > 1:
            resampled_channels = [
                signal.resample(data[:, i], new_length)
                for i in range(data.shape[1])
            ]
            resampled_data = np.column_stack(resampled_channels)
        else:
            resampled_data = signal.resample(data, new_length)

        return resampled_data

    @staticmethod
    def distortion_effect(data, intensity=0.5):
        threshold = 1.0 - (intensity * 0.95)
        threshold = max(threshold, 0.05)

        distorted = np.clip(data, -threshold, threshold)

        return (distorted / threshold) * 0.8

    @staticmethod
    def fade_in(data, samplerate, duration=1.5):
        num_samples = int(duration * samplerate)

        if num_samples > len(data):
            num_samples = len(data)

        fade_curve = np.power(
            np.linspace(0, 1, num_samples), 2
        ).reshape(-1, 1)

        if data.ndim > 1:
            fade_curve = np.tile(fade_curve, (1, data.shape[1]))

        processed = data.copy()
        processed[:num_samples] *= fade_curve

        return processed

    @staticmethod
    def fade_out(data, samplerate, duration=1.5):
        num_samples = int(duration * samplerate)

        if num_samples > len(data):
            num_samples = len(data)

        fade_curve = np.power(
            np.linspace(1, 0, num_samples), 2
        ).reshape(-1, 1)

        if data.ndim > 1:
            fade_curve = np.tile(fade_curve, (1, data.shape[1]))

        processed = data.copy()
        processed[-num_samples:] *= fade_curve

        return processed

    @staticmethod
    def adjust_volume(data, volume_factor):
        return np.clip(data * volume_factor, -1.0, 1.0)