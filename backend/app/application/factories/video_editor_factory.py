from typing import Dict
from app.domain.entities.edit_command import EditType
from app.application.strategies.edit_strategy import IEditStrategy
from app.application.strategies.subtitle_strategy import SubtitleStrategy
from app.application.strategies.font_style_strategy import FontStyleStrategy
from app.application.strategies.font_size_strategy import FontSizeStrategy
from app.application.strategies.font_color_strategy import FontColorStrategy
from app.application.strategies.volume_strategy import VolumeStrategy
from app.application.strategies.saturation_strategy import SaturationStrategy
from app.application.strategies.brightness_strategy import BrightnessStrategy
from app.application.strategies.contrast_strategy import ContrastStrategy
from app.domain.interfaces.video_processor import IVideoProcessor


class VideoEditorFactory:
    """Factory para crear estrategias de edición de video"""
    
    def __init__(self, video_processor: IVideoProcessor):
        self._video_processor = video_processor
        self._strategies: Dict[str, IEditStrategy] = {}
        self._initialize_strategies()
    
    def _initialize_strategies(self):
        """Inicializa todas las estrategias disponibles"""
        self._strategies[EditType.ADD_SUBTITLES] = SubtitleStrategy(self._video_processor)
        self._strategies[EditType.MODIFY_SUBTITLES] = SubtitleStrategy(self._video_processor)
        self._strategies[EditType.CHANGE_FONT_STYLE] = FontStyleStrategy(self._video_processor)
        self._strategies[EditType.CHANGE_FONT_SIZE] = FontSizeStrategy(self._video_processor)
        self._strategies[EditType.CHANGE_FONT_COLOR] = FontColorStrategy(self._video_processor)
        self._strategies[EditType.CHANGE_VOLUME] = VolumeStrategy(self._video_processor)
        self._strategies[EditType.CHANGE_SATURATION] = SaturationStrategy(self._video_processor)
        self._strategies[EditType.CHANGE_BRIGHTNESS] = BrightnessStrategy(self._video_processor)
        self._strategies[EditType.CHANGE_CONTRAST] = ContrastStrategy(self._video_processor)
    
    def get_strategy(self, edit_type: EditType) -> IEditStrategy:
        """Obtiene la estrategia apropiada para el tipo de edición"""
        strategy = self._strategies.get(edit_type)
        if not strategy:
            raise ValueError(f"No hay estrategia disponible para el tipo de edición: {edit_type}")
        return strategy
    
    def get_strategy_by_type(self, edit_type: str) -> IEditStrategy:
        """Obtiene la estrategia por tipo de edición (string)"""
        try:
            edit_type_enum = EditType(edit_type)
            return self.get_strategy(edit_type_enum)
        except ValueError:
            raise ValueError(f"Tipo de edición inválido: {edit_type}")

