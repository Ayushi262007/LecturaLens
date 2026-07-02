from typing import Dict, Any, List
from backend.app.core.logger import logger

class TemporalAligner:
    """
    Service responsible for temporally linking speech segments with visual frames.
    Why it exists: Without temporal alignment, we cannot know what the speaker was pointing to or showing when they said a specific phrase.
    Responsibilities: Map visual slide/scene boundaries to specific speech transcript blocks based on overlapping timestamps.
    How it connects: Executed immediately after the Knowledge Loader.
    Future AI Modules: Essential for timeline-based UI interactions (e.g., clicking a transcript sentence to jump to the relevant video frame).
    """

    @staticmethod
    def align_modalities(speech_data: Dict[str, Any], vision_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Merges speech segments and vision scenes by checking for overlapping time boundaries.
        Returns a chronologically ordered list of fused blocks.
        """
        logger.info("Starting temporal alignment of speech and vision data.")
        
        # If either modality is missing entirely, we gracefully handle it by returning the available data 
        # as loosely structured blocks.
        speech_segments = speech_data.get("segments", [])
        vision_scenes = vision_data.get("scenes", [])
        
        if not speech_segments and not vision_scenes:
            logger.warning("No speech or vision data available for temporal alignment.")
            return []

        fused_blocks = []
        
        # We iterate over speech segments as the primary anchor, because educational
        # context is usually driven by spoken narration.
        for segment in speech_segments:
            start_time = segment.get("start", 0.0)
            end_time = segment.get("end", 0.0)
            
            # Find all visual scenes that overlap with this speech segment
            overlapping_scenes = [
                scene for scene in vision_scenes
                if TemporalAligner._is_overlapping(start_time, end_time, scene.get("start_time", 0.0), scene.get("end_time", 0.0))
            ]
            
            # Construct a fused block
            block = {
                "start_time": start_time,
                "end_time": end_time,
                "text": segment.get("text", ""),
                "speaker": segment.get("speaker", "UNKNOWN"),
                "visual_context": overlapping_scenes
            }
            fused_blocks.append(block)

        # Handle purely visual scenes where no one is speaking
        # (e.g., a silent demonstration for 2 minutes).
        assigned_scene_ids = {
            scene.get("scene_id") 
            for block in fused_blocks 
            for scene in block["visual_context"]
            if "scene_id" in scene
        }
        
        for scene in vision_scenes:
            if scene.get("scene_id") not in assigned_scene_ids:
                block = {
                    "start_time": scene.get("start_time", 0.0),
                    "end_time": scene.get("end_time", 0.0),
                    "text": "[SILENCE]",
                    "speaker": "NONE",
                    "visual_context": [scene]
                }
                fused_blocks.append(block)

        # Sort the final output chronologically to maintain linear time flow
        fused_blocks.sort(key=lambda x: x["start_time"])
        logger.debug(f"Successfully temporally aligned {len(fused_blocks)} fused blocks.")
        
        return fused_blocks

    @staticmethod
    def _is_overlapping(start1: float, end1: float, start2: float, end2: float) -> bool:
        """
        Helper method to determine if two time intervals intersect.
        Math: Maximum of starts must be less than Minimum of ends.
        """
        return max(start1, start2) < min(end1, end2)
