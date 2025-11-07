import React, { useState, useEffect } from 'react';
import { getVideoStatus, restoreEdit } from '../services/apiService';
import { eventService, AppEventType } from '../services/eventService';

interface EditHistoryProps {
  videoId: string;
  onRestore?: () => void; // Callback cuando se restaura un cambio
}

interface Edit {
  id: string;
  video_id: string;
  status: string;
  output_path?: string;
  error_message?: string;
  info_message?: string;
  type_response: 'informative' | 'made_change';
  created_at: string;
  edit_type?: string;
  edit_parameters?: Record<string, any>;
}

const EditHistory: React.FC<EditHistoryProps> = ({ videoId, onRestore }) => {
  const [edits, setEdits] = useState<Edit[]>([]);
  const [loading, setLoading] = useState(true);
  const [restoring, setRestoring] = useState<string | null>(null); // ID de la edición que se está restaurando

  useEffect(() => {
    const loadEdits = async () => {
      try {
        const status = await getVideoStatus(videoId);
        setEdits(status.edits || []);
      } catch (error) {
        console.error('Error al cargar historial:', error);
      } finally {
        setLoading(false);
      }
    };

    loadEdits();
    const interval = setInterval(loadEdits, 5000); // Actualizar cada 5 segundos
    return () => clearInterval(interval);
  }, [videoId]);

  const statusStyles: Record<string, { border: string; bg: string }> = {
    completed: { border: 'border-green-600', bg: 'bg-green-50' },
    failed: { border: 'border-red-600', bg: 'bg-red-50' },
    processing: { border: 'border-yellow-500', bg: 'bg-yellow-50' },
  };

  const getEditTypeName = (editType?: string): string => {
    if (!editType) return '';
    const names: Record<string, string> = {
      'change_brightness': 'Brillo',
      'change_volume': 'Volumen',
      'change_saturation': 'Saturación',
      'change_contrast': 'Contraste',
      'add_subtitles': 'Subtítulos',
      'modify_subtitles': 'Modificar Subtítulos',
      'change_font_size': 'Tamaño de Fuente',
      'change_font_style': 'Estilo de Fuente',
      'change_font_color': 'Color de Fuente',
    };
    return names[editType] || editType.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  };

  const handleRestore = async (editType?: string) => {
    if (!window.confirm(`¿Estás seguro de que quieres restaurar ${editType ? `el cambio de ${getEditTypeName(editType)}` : 'todos los cambios'}?`)) {
      return;
    }

    setRestoring(editType || 'all');
    try {
      await restoreEdit({
        video_id: videoId,
        edit_type: editType,
        restore_all: !editType,
      });
      
      // Recargar el historial
      const status = await getVideoStatus(videoId);
      setEdits(status.edits || []);
      
      // Notificar al componente padre
      if (onRestore) {
        onRestore();
      }
      
      alert('Cambio restaurado exitosamente');

      eventService.emit(AppEventType.VIDEO_EDIT_COMPLETED, { videoId });
    } catch (error: any) {
      console.error('Error al restaurar:', error);
      alert(`Error al restaurar: ${error.response?.data?.detail || error.message}`);
    } finally {
      setRestoring(null);
    }
  };

  // Obtener tipos de edición únicos de las ediciones exitosas
  const getUniqueEditTypes = (): string[] => {
    const types = new Set<string>();
    edits.forEach(edit => {
      if (edit.status === 'completed' && edit.type_response === 'made_change' && edit.edit_type) {
        types.add(edit.edit_type);
      }
    });
    return Array.from(types);
  };

  if (loading) {
    return (
      <div className="bg-white p-5 rounded-lg shadow-md max-h-96 overflow-y-auto">
        <div className="text-center text-gray-600 p-5">Cargando...</div>
      </div>
    );
  }

  const uniqueEditTypes = getUniqueEditTypes();
  const hasEdits = edits.some(e => e.status === 'completed' && e.type_response === 'made_change');

  return (
    <div className="bg-white p-5 rounded-lg shadow-md max-h-96 overflow-y-auto">
      <h2 className="m-0 mb-4 text-lg">Historial de Ediciones</h2>
      
      {/* Botones de restauración */}
      {hasEdits && (
        <div className="mb-4 p-3 bg-blue-50 rounded-lg border border-blue-200">
          <div className="text-sm font-semibold mb-2 text-blue-900">Restaurar Cambios:</div>
          <div className="flex flex-wrap gap-2">
            {uniqueEditTypes.map((editType) => (
              <button
                key={editType}
                onClick={() => handleRestore(editType)}
                disabled={restoring === editType}
                className="px-3 py-1 text-xs bg-blue-600 text-white rounded hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
              >
                {restoring === editType ? 'Restaurando...' : `Restaurar ${getEditTypeName(editType)}`}
              </button>
            ))}
            <button
              onClick={() => handleRestore()}
              disabled={restoring === 'all'}
              className="px-3 py-1 text-xs bg-red-600 text-white rounded hover:bg-red-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
            >
              {restoring === 'all' ? 'Restaurando...' : 'Restaurar Todo'}
            </button>
          </div>
        </div>
      )}

      {edits.length === 0 ? (
        <div className="text-center text-gray-600 p-5">No hay ediciones aún</div>
      ) : (
        <div className="flex flex-col gap-2.5">
          {edits.map((edit) => {
            const style = statusStyles[edit.status] || { border: 'border-gray-300', bg: 'bg-gray-50' };
            return (
              <div key={edit.id} className={`p-2.5 rounded border-l-4 ${style.border} ${style.bg}`}>
                <div className="flex justify-between items-center mb-1">
                  <div className="flex flex-col">
                    <span className="font-bold uppercase text-xs">{edit.status}</span>
                    {edit.edit_type && (
                      <span className="text-xs text-gray-500 mt-1">
                        {getEditTypeName(edit.edit_type)}
                      </span>
                    )}
                  </div>
                  <span className="text-xs text-gray-600">
                    {new Date(edit.created_at).toLocaleString()}
                  </span>
                </div>
                {edit.error_message && (
                  <div className="mt-1 text-xs text-red-800">{edit.error_message}</div>
                )}
                {edit.info_message && (
                  <div className="mt-1 text-xs text-blue-800">{edit.info_message}</div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default EditHistory;

