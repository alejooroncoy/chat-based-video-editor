import { Subject } from 'rxjs';

/**
 * Eventos del sistema
 */
export const AppEventType = {
  VIDEO_EDIT_COMPLETED: 'video_edit_completed',
  VIDEO_UPDATED: 'video_updated',
} as const;

export type AppEventType = typeof AppEventType[keyof typeof AppEventType];

/**
 * Datos del evento de edición completada
 */
export interface VideoEditCompletedEvent {
  videoId: string;
}

/**
 * Servicio de eventos usando RxJS
 */
class EventService {
  private events = new Subject<{ type: AppEventType; data: any }>();

  /**
   * Emite un evento
   */
  emit(type: AppEventType, data: any): void {
    this.events.next({ type, data });
  }

  /**
   * Suscribe a un tipo de evento específico
   */
  on<T = any>(eventType: AppEventType, callback: (data: T) => void) {
    return this.events.subscribe((event) => {
      if (event.type === eventType) {
        callback(event.data);
      }
    });
  }

  /**
   * Suscribe a todos los eventos
   */
  subscribe(callback: (event: { type: AppEventType; data: unknown }) => void) {
    return this.events.subscribe(callback);
  }
}

export const eventService = new EventService();

