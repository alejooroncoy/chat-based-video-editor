from typing import List
from app.domain.entities.subtitle_config import SubtitleConfig
import os


class SubtitleGenerator:
    """Generador de archivos de subtítulos en formato SRT"""
    
    @staticmethod
    def generate_srt(subtitles: List[SubtitleConfig], output_path: str) -> str:
        """Genera un archivo SRT a partir de una lista de SubtitleConfig"""
        srt_content = []
        
        for index, subtitle in enumerate(subtitles, start=1):
            start_time = SubtitleGenerator._format_timestamp(subtitle.start_time)
            end_time = SubtitleGenerator._format_timestamp(subtitle.end_time)
            
            srt_content.append(f"{index}")
            srt_content.append(f"{start_time} --> {end_time}")
            srt_content.append(f"{subtitle.text}")
            srt_content.append("")
        
        srt_text = "\n".join(srt_content)
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(srt_text)
        
        return output_path
    
    @staticmethod
    def _format_timestamp(seconds: float) -> str:
        """Convierte segundos a formato SRT (HH:MM:SS,mmm)"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        milliseconds = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"
    
    @staticmethod
    def generate_ass(subtitles: List[SubtitleConfig], output_path: str) -> str:
        """Genera un archivo ASS (Advanced SubStation Alpha) con estilos"""
        ass_header = """[Script Info]
Title: Video Subtitles
ScriptType: v4.00+

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,24,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2,0,2,10,10,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        
        ass_content = [ass_header]
        
        for subtitle in subtitles:
            start_time = SubtitleGenerator._format_timestamp_ass(subtitle.start_time)
            end_time = SubtitleGenerator._format_timestamp_ass(subtitle.end_time)
            
            # Construir estilo inline
            style_tags = []
            if subtitle.font_style == "bold":
                style_tags.append("\\b1")
            elif subtitle.font_style == "italic":
                style_tags.append("\\i1")
            elif subtitle.font_style == "bold_italic":
                style_tags.append("\\b1\\i1")
            
            # Color (formato ASS: \c&HBBGGRR& donde BBGGRR es BGR)
            color_map = {
                "white": "&H00FFFFFF&",
                "black": "&H00000000&",
                "red": "&H000000FF&",
                "blue": "&H00FF0000&",
                "green": "&H0000FF00&",
                "yellow": "&H0000FFFF&"
            }
            color = color_map.get(subtitle.font_color, "&H00FFFFFF&")
            style_tags.append(f"\\c{color}")
            
            # Tamaño
            style_tags.append(f"\\fs{subtitle.font_size}")
            
            # Construir el texto con los códigos de formato dentro de llaves
            if style_tags:
                style_str = "".join(style_tags)
                # Los códigos de formato ASS deben estar dentro de llaves {}
                text = f"{{{style_str}}}{subtitle.text}"
            else:
                text = subtitle.text
            
            ass_content.append(f"Dialogue: 0,{start_time},{end_time},Default,,0,0,0,,{text}")
        
        ass_text = "\n".join(ass_content)
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(ass_text)
        
        return output_path
    
    @staticmethod
    def _format_timestamp_ass(seconds: float) -> str:
        """Convierte segundos a formato ASS (H:MM:SS.cc)"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        centiseconds = int((seconds % 1) * 100)
        
        return f"{hours}:{minutes:02d}:{secs:02d}.{centiseconds:02d}"

