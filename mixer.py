import numpy as np


class MultiTrackMixer:
    def __init__(self):
        self.tracks = []  # List of (data, samplerate, volume)

    def add_track(self, data, samplerate, volume=1.0):
        self.tracks.append({'data': data, 'samplerate': samplerate, 'volume': volume})

    def remove_track(self, index):
        if 0 <= index < len(self.tracks):
            self.tracks.pop(index)

    def set_track_volume(self, index, volume):
        if 0 <= index < len(self.tracks):
            self.tracks[index]['volume'] = volume

    def mix(self):
        if not self.tracks:
            return None, None

        target_sr = self.tracks[0]['samplerate']
        max_len = 0
        for track in self.tracks:
            max_len = max(max_len, len(track['data']))

        # Initialize output buffer (stereo)
        mixed_output = np.zeros((max_len, 2), dtype=np.float32)

        for track in self.tracks:
            data = track['data'] * track['volume']
            length = len(data)

            # Ensure data is stereo
            if data.ndim == 1:
                data = np.vstack((data, data)).T
            elif data.shape[1] == 1:
                data = np.hstack((data, data))

            mixed_output[:length, :] += data[:length, :2]

        max_val = np.max(np.abs(mixed_output))
        if max_val > 0:
            if max_val > 1.0:
                mixed_output /= max_val

        return mixed_output, target_sr