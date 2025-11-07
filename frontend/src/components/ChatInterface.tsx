import React, { useState } from 'react';
import { editVideo } from '../services/apiService';
import { eventService, AppEventType } from '../services/eventService';

interface ChatInterfaceProps {
  videoId: string;
  onEditComplete?: () => void;
}

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

const ChatInterface: React.FC<ChatInterfaceProps> = ({ videoId, onEditComplete }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [processing, setProcessing] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || processing) return;

    const userMessage = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setProcessing(true);

    try {
      const result = await editVideo(videoId, userMessage);
      
      // Determinar el mensaje a mostrar
      let assistantMessage: string;
      if (result.info_message) {
        // Si hay un mensaje informativo del LLM, usarlo (respuesta conversacional)
        assistantMessage = result.info_message;
      } else if (result.status === 'completed') {
        // Si no hay mensaje informativo pero la edición fue exitosa, mostrar mensaje genérico
        assistantMessage = 'Edición completada exitosamente';
      } else {
        // Si hay error, mostrar el mensaje de error
        assistantMessage = `Error: ${result.error_message || 'Error desconocido'}`;
      }
      
      setMessages(prev => [
        ...prev,
        {
          role: 'assistant',
          content: assistantMessage
        }
      ]);
      
      // Emitir evento cuando se hizo un cambio real en el video (no solo informativo)
      if (result.type_response === 'made_change' && result.status === 'completed') {
        eventService.emit(AppEventType.VIDEO_EDIT_COMPLETED, { videoId });
        // También notificar al componente padre si existe el callback
        if (onEditComplete) {
          onEditComplete();
        }
      }
    } catch (error: any) {
      setMessages(prev => [
        ...prev,
        {
          role: 'assistant',
          content: `Error: ${error.message || 'Error al procesar la edición'}`
        }
      ]);
    } finally {
      setProcessing(false);
    }
  };

  return (
    <div className="bg-white p-5 rounded-lg shadow-md flex flex-col h-[500px]">
      <h2 className="m-0 mb-4 text-lg">Chat de Edición</h2>
      <div className="flex-1 overflow-y-auto mb-4 p-2.5 bg-gray-50 rounded">
        {messages.length === 0 ? (
          <div className="text-center text-gray-600 p-5">
            <p>Envía un comando para editar el video</p>
            <p className="mt-4 text-xs text-left bg-white p-2.5 rounded">
              Ejemplos:
              <br />• "Agrega subtítulos que digan 'Hola mundo' del segundo 0 al 5"
              <br />• "Cambia el color de los subtítulos a rojo"
              <br />• "Aumenta el tamaño de fuente a 32"
            </p>
          </div>
        ) : (
          messages.map((msg, idx) => (
            <div key={idx} className={`mb-2.5 flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-[70%] px-4 py-2.5 rounded-2xl break-words whitespace-pre-line ${
                msg.role === 'user' 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-gray-200 text-gray-800'
              }`}>
                {msg.content}
              </div>
            </div>
          ))
        )}
      </div>
      <form onSubmit={handleSubmit} className="flex gap-2.5">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Escribe tu comando de edición..."
          disabled={processing}
          className="flex-1 px-2.5 py-2.5 border border-gray-300 rounded text-sm disabled:bg-gray-100 disabled:cursor-not-allowed"
        />
        <button 
          type="submit" 
          disabled={processing || !input.trim()} 
          className="px-5 py-2.5 bg-blue-600 text-white border-none rounded cursor-pointer text-sm transition-colors hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
        >
          {processing ? 'Procesando...' : 'Enviar'}
        </button>
      </form>
    </div>
  );
};

export default ChatInterface;

