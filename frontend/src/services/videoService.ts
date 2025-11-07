import { Video, EditResult, getVideoStatus, getAllVideos } from './apiService';

export class VideoService {
  /**
   * Obtiene el estado actualizado de un video
   */
  async getVideoStatus(videoId: string) {
    return await getVideoStatus(videoId);
  }

  /**
   * Obtiene todos los videos
   */
  async getAllVideos(): Promise<Video[]> {
    return await getAllVideos();
  }

  /**
   * Verifica si un video está procesado
   */
  isVideoProcessed(video: Video): boolean {
    return video.status === 'completed' && !!video.processed_path;
  }

  /**
   * Obtiene la URL del video para reproducir
   * Prioriza las URLs públicas sobre los paths
   */
  getVideoUrl(video: Video): string | null {
    // Si hay URL procesada, usarla (tiene prioridad)
    if (video.processed_url) {
      return video.processed_url;
    }
    // Si hay URL original, usarla
    if (video.original_url) {
      return video.original_url;
    }
    // Fallback a paths (para compatibilidad)
    if (this.isVideoProcessed(video)) {
      return video.processed_path || null;
    }
    return video.original_path || null;
  }

  /**
   * Formatea la fecha de creación
   */
  formatDate(dateString: string): string {
    return new Date(dateString).toLocaleString('es-ES');
  }

  /**
   * Obtiene el estado de las ediciones de un video
   */
  async getVideoEdits(videoId: string): Promise<EditResult[]> {
    const status = await getVideoStatus(videoId);
    return status.edits || [];
  }
}

export const videoService = new VideoService();

