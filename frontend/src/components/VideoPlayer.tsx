import React, { useState, useEffect, useCallback } from 'react';
import ReactPlayer from 'react-player';
import { getVideoStatus } from '../services/apiService';
import { eventService, AppEventType } from '../services/eventService';
import type { VideoEditCompletedEvent } from '../services/eventService';

interface Video {
  id: string;
  filename: string;
  status: string;
  original_path?: string;
  processed_path?: string;
  original_url?: string;
  processed_url?: string;
}

interface VideoPlayerProps {
  video: Video;
}

const VideoPlayer: React.FC<VideoPlayerProps> = ({ video }) => {
  const [videoUrl, setVideoUrl] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  // Función para cargar el video
  const loadVideo = useCallback(async () => {
    try {
      const status = await getVideoStatus(video.id);
      // Usar URLs públicas (processed_url tiene prioridad sobre original_url)
      const url = status.video.processed_url || status.video.original_url;
      if (url) {
        setVideoUrl(url);
      } else {
        // Fallback a paths si no hay URLs públicas
        setVideoUrl(status.video.processed_path || status.video.original_path || null);
      }
    } catch (error) {
      console.error('Error al cargar video:', error);
    } finally {
      setLoading(false);
    }
  }, [video.id]);

  // useEffect para cargar el video inicial
  useEffect(() => {
    loadVideo();
  }, []);

  // useEffect para suscribirse a eventos de edición completada
  useEffect(() => {
    const subscription = eventService.on<VideoEditCompletedEvent>(
      AppEventType.VIDEO_EDIT_COMPLETED,
      (event) => {
        console.log('Video edit completed event:', event);
        // Solo actualizar si el evento es para este video
        if (event.videoId === video.id) {
          loadVideo();
        }
      }
    );
    
    return () => {
      subscription.unsubscribe();
    };
  }, [video.id]);

  if (loading) {
    return (
      <div className="bg-white p-5 rounded-lg shadow-md">
        <div className="flex items-center justify-center h-96 text-gray-600">Cargando video...</div>
      </div>
    );
  }

  const statusColors: Record<string, string> = {
    uploaded: 'text-blue-600',
    processing: 'text-yellow-500',
    completed: 'text-green-600',
    failed: 'text-red-600',
  };

  return (
    <div className="bg-white p-5 rounded-lg shadow-md">
      <h2 className="m-0 mb-4 text-lg">{video.filename}</h2>
      <div className="relative w-full pt-[56.25%] bg-black rounded overflow-hidden">
        <div className="absolute top-0 left-0 w-full h-full">
          {videoUrl ? (
            <ReactPlayer
              url={videoUrl}
              controls
              width="100%"
              height="100%"
              playing={false}
            />
          ) : (
            <div className="flex items-center justify-center h-full text-gray-600">
              Video no disponible
            </div>
          )}
        </div>
      </div>
      <div className="mt-4 text-sm text-gray-600">
        Estado: <span className={statusColors[video.status] || 'text-gray-600'}>{video.status}</span>
      </div>
    </div>
  );
};

export default VideoPlayer;

