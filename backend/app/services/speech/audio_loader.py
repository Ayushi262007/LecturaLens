import librosa
import numpy as np
from pathlib import Path
from backend.app.core.logger import logger
from backend.app.core.exceptions import VideoProcessingError # We can rename or reuse this exception

class AudioLoader:
    """
    Service responsible for loading audio files from disk into memory.
    Why it exists: Downstream models (Faster-Whisper, Pyannote) often require raw waveforms or specific sample rates.
    Responsibilities: Load audio via librosa, enforce target sampling rate, return waveform arrays.
    How it connects: Called at the beginning of the Phase 3 Speech Pipeline.
    Future AI Modules: Useful for audio augmentation or feature extraction (MFCCs).
    """

    @staticmethod
    def load_audio(file_path: Path, target_sr: int = 16000) -> np.ndarray:
        """
        Loads an audio file and resamples it to the target sample rate.
        Returns the audio as a 1D numpy array.
        """
        if not file_path.exists():
            logger.error(f"Audio file not found: {file_path}")
            raise FileNotFoundError(f"Audio file {file_path} does not exist.")
            
        logger.info(f"Loading audio from {file_path.name} with target sample rate {target_sr}Hz")
        
        try:
            # librosa.load inherently converts to mono (mono=True by default) 
            # and resamples to sr=target_sr
            waveform, sr = librosa.load(str(file_path), sr=target_sr, mono=True)
            logger.debug(f"Audio loaded successfully. Duration: {len(waveform)/sr:.2f} seconds.")
            return waveform
        except Exception as e:
            logger.error(f"Failed to load audio file {file_path}: {e}")
            raise VideoProcessingError(f"Error loading audio file: {e}")
