from typing import List, Optional
import ffmpeg
import os
import subprocess
from app.domain.entities.subtitle_config import SubtitleConfig
from app.domain.entities.edit_result import EditResult
from app.domain.entities.video import VideoStatus
from app.domain.interfaces.video_processor import IVideoProcessor
from app.core.config import settings
from app.core.exceptions import VideoProcessingException
from app.infrastructure.video.subtitle_generator import SubtitleGenerator
import uuid
from datetime import datetime


class FFmpegVideoProcessor(IVideoProcessor):
    """Procesador de video usando FFmpeg"""
    
    def __init__(self):
        self._ffmpeg_path = settings.FFMPEG_PATH
        self._subtitle_generator = SubtitleGenerator()
    
    async def add_subtitles(
        self,
        video_path: str,
        subtitles: List[SubtitleConfig],
        output_path: str
    ) -> EditResult:
        """Agrega subtítulos a un video"""
        try:
            # Generar archivo de subtítulos ASS (mejor soporte de estilos)
            subtitle_file = f"/tmp/subtitles_{uuid.uuid4()}.ass"
            self._subtitle_generator.generate_ass(subtitles, subtitle_file)
            
            # Procesar video con FFmpeg
            input_video = ffmpeg.input(video_path)
            
            # Aplicar subtítulos con filtro subtitles
            video_with_subs = ffmpeg.filter(
                input_video,
                'subtitles',
                subtitle_file,
                force_style='FontSize=24'
            )
            
            # Configurar salida
            output = ffmpeg.output(
                video_with_subs,
                output_path,
                vcodec='libx264',
                acodec='copy'
            )
            
            # Ejecutar
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            ffmpeg.run(output, overwrite_output=True, quiet=True)
            
            # Limpiar archivo temporal
            if os.path.exists(subtitle_file):
                os.remove(subtitle_file)
            
            return EditResult(
                id=str(uuid.uuid4()),
                video_id="",  # Se completará después
                status=VideoStatus.COMPLETED,
                output_path=output_path,
                type_response="made_change",  # Este resultado se reemplazará por las estrategias
                created_at=datetime.now()
            )
            
        except Exception as e:
            raise VideoProcessingException(f"Error al agregar subtítulos: {str(e)}")
    
    async def modify_subtitles(
        self,
        video_path: str,
        subtitles: List[SubtitleConfig],
        output_path: str
    ) -> EditResult:
        """Modifica subtítulos existentes en un video"""
        # Por ahora, es lo mismo que agregar (sobrescribe)
        return await self.add_subtitles(video_path, subtitles, output_path)
    
    async def get_video_info(self, video_path: str) -> dict:
        """Obtiene información del video"""
        try:
            probe = ffmpeg.probe(video_path)
            video_stream = next(
                (stream for stream in probe['streams'] if stream['codec_type'] == 'video'),
                None
            )
            audio_stream = next(
                (stream for stream in probe['streams'] if stream['codec_type'] == 'audio'),
                None
            )
            
            duration = float(probe['format'].get('duration', 0))
            size = int(probe['format'].get('size', 0))
            
            info = {
                'duration': duration,
                'size': size,
                'format': probe['format'].get('format_name', 'unknown')
            }
            
            if video_stream:
                info['width'] = int(video_stream.get('width', 0))
                info['height'] = int(video_stream.get('height', 0))
                info['codec'] = video_stream.get('codec_name', 'unknown')
                info['fps'] = eval(video_stream.get('r_frame_rate', '0/1'))
            
            if audio_stream:
                info['audio_codec'] = audio_stream.get('codec_name', 'unknown')
                info['sample_rate'] = int(audio_stream.get('sample_rate', 0))
            
            return info
            
        except Exception as e:
            raise VideoProcessingException(f"Error al obtener información del video: {str(e)}")
    
    async def change_volume(
        self,
        video_path: str,
        volume: float,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        output_path: str = None
    ) -> EditResult:
        """Cambia el volumen del audio del video"""
        try:
            input_video = ffmpeg.input(video_path)
            
            # Para rangos de tiempo específicos, necesitaríamos usar atrim y concat
            # Por simplicidad, si se especifican tiempos, aplicamos el volumen en todo el video
            # TODO: Implementar cambio de volumen en rangos específicos usando atrim y concat
            audio = input_video['a']
            audio_modified = ffmpeg.filter(audio, 'volume', volume=volume)
            video_output = input_video['v']
            
            output = ffmpeg.output(
                video_output,
                audio_modified,
                output_path,
                vcodec='copy',  # Copiar video sin re-encodear
                acodec='aac'    # Re-encodear audio con el nuevo volumen
            )
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            ffmpeg.run(output, overwrite_output=True, quiet=True)
            
            return EditResult(
                id=str(uuid.uuid4()),
                video_id="",
                status=VideoStatus.COMPLETED,
                output_path=output_path,
                type_response="made_change",
                created_at=datetime.now()
            )
        except Exception as e:
            raise VideoProcessingException(f"Error al cambiar volumen: {str(e)}")
    
    def _apply_filter_to_time_range(
        self,
        video_path: str,
        filter_name: str,
        filter_params: dict,
        start_time: float,
        end_time: float,
        output_path: str
    ):
        """Aplica un filtro solo a un rango específico de tiempo dividiendo y concatenando"""
        # Obtener duración del video
        probe = ffmpeg.probe(video_path)
        duration = float(probe['format'].get('duration', 0))
        has_audio = self._has_audio(video_path)
        
        if start_time == 0:
            # Caso 1: rango al principio (2 segmentos)
            # Usar múltiples inputs del mismo archivo para evitar reutilizar streams
            input1 = ffmpeg.input(video_path)
            input2 = ffmpeg.input(video_path)
            
            # Segmento 1: rango modificado (0 a end_time)
            video_filtered = ffmpeg.filter(input1['v'], filter_name, **filter_params)
            video_seg1 = ffmpeg.trim(video_filtered, start=0, end=end_time)
            video_seg1 = ffmpeg.setpts(video_seg1, 'PTS-STARTPTS')
            
            # Segmento 2: resto sin modificar (end_time a duration)
            video_seg2 = ffmpeg.trim(input2['v'], start=end_time, end=duration)
            video_seg2 = ffmpeg.setpts(video_seg2, 'PTS-STARTPTS')
            
            if has_audio:
                audio_seg1 = ffmpeg.trim(input1['a'], start=0, end=end_time)
                audio_seg1 = ffmpeg.filter(audio_seg1, 'asetpts', expr='PTS-STARTPTS')
                audio_seg2 = ffmpeg.trim(input2['a'], start=end_time, end=duration)
                audio_seg2 = ffmpeg.filter(audio_seg2, 'asetpts', expr='PTS-STARTPTS')
                # Concatenar con audio
                video_modified = ffmpeg.concat(video_seg1, audio_seg1, video_seg2, audio_seg2, v=1, a=1)
            else:
                # Concatenar solo video
                video_modified = ffmpeg.concat(video_seg1, video_seg2, v=1, a=0)
        elif end_time >= duration:
            # Caso 2: rango al final (2 segmentos)
            # Usar múltiples inputs del mismo archivo para evitar reutilizar streams
            input1 = ffmpeg.input(video_path)
            input2 = ffmpeg.input(video_path)
            
            # Segmento 1: principio sin modificar (0 a start_time)
            video_seg1 = ffmpeg.trim(input1['v'], start=0, end=start_time)
            video_seg1 = ffmpeg.setpts(video_seg1, 'PTS-STARTPTS')
            
            # Segmento 2: rango modificado (start_time a duration)
            video_filtered = ffmpeg.filter(input2['v'], filter_name, **filter_params)
            video_seg2 = ffmpeg.trim(video_filtered, start=start_time, end=duration)
            video_seg2 = ffmpeg.setpts(video_seg2, 'PTS-STARTPTS')
            
            if has_audio:
                audio_seg1 = ffmpeg.trim(input1['a'], start=0, end=start_time)
                audio_seg1 = ffmpeg.filter(audio_seg1, 'asetpts', expr='PTS-STARTPTS')
                audio_seg2 = ffmpeg.trim(input2['a'], start=start_time, end=duration)
                audio_seg2 = ffmpeg.filter(audio_seg2, 'asetpts', expr='PTS-STARTPTS')
                # Concatenar con audio
                video_modified = ffmpeg.concat(video_seg1, audio_seg1, video_seg2, audio_seg2, v=1, a=1)
            else:
                # Concatenar solo video
                video_modified = ffmpeg.concat(video_seg1, video_seg2, v=1, a=0)
        else:
            # Caso 3: rango en el medio (3 segmentos)
            # Usar múltiples inputs del mismo archivo para evitar reutilizar streams
            input1 = ffmpeg.input(video_path)
            input2 = ffmpeg.input(video_path)
            input3 = ffmpeg.input(video_path)
            
            # Segmento 1: principio sin modificar (0 a start_time)
            video_seg1 = ffmpeg.trim(input1['v'], start=0, end=start_time)
            video_seg1 = ffmpeg.setpts(video_seg1, 'PTS-STARTPTS')
            
            # Segmento 2: rango modificado (start_time a end_time)
            video_filtered = ffmpeg.filter(input2['v'], filter_name, **filter_params)
            video_seg2 = ffmpeg.trim(video_filtered, start=start_time, end=end_time)
            video_seg2 = ffmpeg.setpts(video_seg2, 'PTS-STARTPTS')
            
            # Segmento 3: resto sin modificar (end_time a duration)
            video_seg3 = ffmpeg.trim(input3['v'], start=end_time, end=duration)
            video_seg3 = ffmpeg.setpts(video_seg3, 'PTS-STARTPTS')
            
            if has_audio:
                audio_seg1 = ffmpeg.trim(input1['a'], start=0, end=start_time)
                audio_seg1 = ffmpeg.filter(audio_seg1, 'asetpts', expr='PTS-STARTPTS')
                audio_seg2 = ffmpeg.trim(input2['a'], start=start_time, end=end_time)
                audio_seg2 = ffmpeg.filter(audio_seg2, 'asetpts', expr='PTS-STARTPTS')
                audio_seg3 = ffmpeg.trim(input3['a'], start=end_time, end=duration)
                audio_seg3 = ffmpeg.filter(audio_seg3, 'asetpts', expr='PTS-STARTPTS')
                
                # Concatenar en dos pasos para evitar el error de múltiples aristas
                # Primero concatenar segmentos 1 y 2
                video_temp = ffmpeg.concat(video_seg1, audio_seg1, video_seg2, audio_seg2, v=1, a=1)
                # Luego concatenar el resultado con el segmento 3
                video_modified = ffmpeg.concat(
                    video_temp['v'],
                    video_temp['a'],
                    video_seg3,
                    audio_seg3,
                    v=1,
                    a=1
                )
            else:
                # Concatenar solo video en dos pasos
                video_temp = ffmpeg.concat(video_seg1, video_seg2, v=1, a=0)
                video_modified = ffmpeg.concat(video_temp, video_seg3, v=1, a=0)
        
        return video_modified
    
    async def change_saturation(
        self,
        video_path: str,
        saturation: float,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        output_path: str = None
    ) -> EditResult:
        """Cambia la saturación del video"""
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            has_audio = self._has_audio(video_path)
            
            # Si se especifican tiempos, aplicar solo al rango
            if start_time is not None and end_time is not None:
                video_modified = self._apply_filter_to_time_range(
                    video_path,
                    'eq',
                    {'saturation': saturation},
                    start_time,
                    end_time,
                    output_path
                )
                # El resultado de concat puede tener o no audio
                if has_audio:
                    output = ffmpeg.output(
                        video_modified['v'],
                        video_modified['a'],
                        output_path,
                        vcodec='libx264',
                        acodec='copy'
                    )
                else:
                    output = ffmpeg.output(
                        video_modified,
                        output_path,
                        vcodec='libx264'
                    )
            else:
                # Cambiar saturación en todo el video
                input_video = ffmpeg.input(video_path)
                video_modified = ffmpeg.filter(
                    input_video['v'],
                    'eq',
                    saturation=saturation
                )
                if has_audio:
                    output = ffmpeg.output(
                        video_modified,
                        input_video['a'],
                        output_path,
                        vcodec='libx264',
                        acodec='copy'
                    )
                else:
                    output = ffmpeg.output(
                        video_modified,
                        output_path,
                        vcodec='libx264'
                    )
            
            ffmpeg.run(output, overwrite_output=True, quiet=True)
            
            return EditResult(
                id=str(uuid.uuid4()),
                video_id="",
                status=VideoStatus.COMPLETED,
                output_path=output_path,
                type_response="made_change",
                created_at=datetime.now()
            )
        except ffmpeg.Error as e:
            error_msg = e.stderr.decode('utf-8') if e.stderr else str(e)
            raise VideoProcessingException(f"Error al cambiar saturación: {error_msg}")
        except Exception as e:
            raise VideoProcessingException(f"Error al cambiar saturación: {str(e)}")
    
    def _has_audio(self, video_path: str) -> bool:
        """Verifica si el video tiene stream de audio"""
        try:
            probe = ffmpeg.probe(video_path)
            audio_stream = next(
                (stream for stream in probe['streams'] if stream['codec_type'] == 'audio'),
                None
            )
            return audio_stream is not None
        except Exception:
            return False

    async def change_brightness(
        self,
        video_path: str,
        brightness: float,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        output_path: str = None
    ) -> EditResult:
        """Cambia el brillo del video (total o por rango de tiempo)."""
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            input_video = ffmpeg.input(video_path)
            video = input_video.video
            has_audio = self._has_audio(video_path)

            # Si no hay rango, aplicar brillo a todo el video
            if start_time is None or end_time is None:
                video = ffmpeg.filter(video, 'eq', brightness=brightness)
                if has_audio:
                    audio = input_video.audio
                    output = ffmpeg.output(video, audio, output_path, vcodec='libx264', acodec='copy')
                else:
                    output = ffmpeg.output(video, output_path, vcodec='libx264')
            else:
                # Cortar en tres partes: antes, rango, después
                before = video.filter('trim', end=start_time).filter('setpts', 'PTS-STARTPTS')
                middle = (
                    video.filter('trim', start=start_time, end=end_time)
                    .filter('setpts', 'PTS-STARTPTS')
                    .filter('eq', brightness=brightness)
                )
                after = video.filter('trim', start=end_time).filter('setpts', 'PTS-STARTPTS')

                # Unir video
                video_concat = ffmpeg.concat(before, middle, after, v=1, a=0)

                if has_audio:
                    audio = input_video.audio
                    before_a = audio.filter('atrim', end=start_time).filter('asetpts', 'PTS-STARTPTS')
                    middle_a = (
                        audio.filter('atrim', start=start_time, end=end_time)
                        .filter('asetpts', 'PTS-STARTPTS')
                    )
                    after_a = audio.filter('atrim', start=end_time).filter('asetpts', 'PTS-STARTPTS')
                    audio_concat = ffmpeg.concat(before_a, middle_a, after_a, v=0, a=1)
                    output = ffmpeg.output(video_concat, audio_concat, output_path, vcodec='libx264', acodec='aac')
                else:
                    output = ffmpeg.output(video_concat, output_path, vcodec='libx264')

            ffmpeg.run(output, overwrite_output=True, quiet=False)

            return EditResult(
                id=str(uuid.uuid4()),
                video_id="",
                status=VideoStatus.COMPLETED,
                output_path=output_path,
                type_response="made_change",
                created_at=datetime.now()
            )

        except ffmpeg.Error as e:
            error_msg = e.stderr.decode('utf-8') if e.stderr else str(e)
            raise VideoProcessingException(f"Error al cambiar brillo: {error_msg}")
        except Exception as e:
            raise VideoProcessingException(f"Error al cambiar brillo: {str(e)}")
    
    async def change_contrast(
        self,
        video_path: str,
        contrast: float,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        output_path: str = None
    ) -> EditResult:
        """Cambia el contraste del video"""
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            has_audio = self._has_audio(video_path)
            
            # Si se especifican tiempos, aplicar solo al rango
            if start_time is not None and end_time is not None:
                video_modified = self._apply_filter_to_time_range(
                    video_path,
                    'eq',
                    {'contrast': contrast},
                    start_time,
                    end_time,
                    output_path
                )
                # El resultado de concat puede tener o no audio
                if has_audio:
                    output = ffmpeg.output(
                        video_modified['v'],
                        video_modified['a'],
                        output_path,
                        vcodec='libx264',
                        acodec='copy'
                    )
                else:
                    output = ffmpeg.output(
                        video_modified,
                        output_path,
                        vcodec='libx264'
                    )
            else:
                # Cambiar contraste en todo el video
                input_video = ffmpeg.input(video_path)
                video_modified = ffmpeg.filter(
                    input_video['v'],
                    'eq',
                    contrast=contrast
                )
                if has_audio:
                    output = ffmpeg.output(
                        video_modified,
                        input_video['a'],
                        output_path,
                        vcodec='libx264',
                        acodec='copy'
                    )
                else:
                    output = ffmpeg.output(
                        video_modified,
                        output_path,
                        vcodec='libx264'
                    )
            
            ffmpeg.run(output, overwrite_output=True, quiet=True)
            
            return EditResult(
                id=str(uuid.uuid4()),
                video_id="",
                status=VideoStatus.COMPLETED,
                output_path=output_path,
                type_response="made_change",
                created_at=datetime.now()
            )
        except ffmpeg.Error as e:
            error_msg = e.stderr.decode('utf-8') if e.stderr else str(e)
            raise VideoProcessingException(f"Error al cambiar contraste: {error_msg}")
        except Exception as e:
            raise VideoProcessingException(f"Error al cambiar contraste: {str(e)}")

