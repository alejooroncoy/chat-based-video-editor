import { useState } from 'react';
import VideoUploader from './components/VideoUploader';
import ChatInterface from './components/ChatInterface';
import VideoPlayer from './components/VideoPlayer';
import EditHistory from './components/EditHistory';
import { getVideoStatus } from './services/apiService';

interface Video {
  id: string;
  filename: string;
  status: string;
  original_path?: string;
  processed_path?: string;
  original_url?: string;
  processed_url?: string;
}

function App() {
  const [currentVideo, setCurrentVideo] = useState<Video | null>(null);

  // Actualizar el video cuando se completa una edición (usando eventos)
  const handleEditComplete = async () => {
    if (currentVideo) {
      try {
        const status = await getVideoStatus(currentVideo.id);
        setCurrentVideo(status.video);
      } catch (error) {
        console.error('Error al actualizar video:', error);
      }
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-blue-50 to-purple-50">
      <header className="bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 shadow-xl relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-r from-white/10 via-transparent to-white/10 animate-pulse"></div>
        <div className="max-w-7xl mx-auto px-6 py-8 relative z-10">
          <h1 className="m-0 text-4xl md:text-5xl font-extrabold text-white text-center tracking-tight drop-shadow-lg">
            🎬 Editor de Video Basado en Chat
          </h1>
          <p className="mt-3 text-center text-indigo-50 text-base md:text-lg font-medium">
            Edita tus videos con comandos de texto simples
          </p>
        </div>
      </header>
      <main className="flex max-w-7xl mx-auto p-6 gap-6">
        <div className="flex-none w-[320px] flex flex-col gap-6">
          <VideoUploader onVideoUploaded={setCurrentVideo} />
          {currentVideo && <EditHistory videoId={currentVideo.id} onRestore={handleEditComplete} />}
        </div>
        <div className="flex-1 flex flex-col gap-6">
          {currentVideo ? (
            <>
              <VideoPlayer video={currentVideo} />
              <ChatInterface videoId={currentVideo.id} onEditComplete={handleEditComplete} />
            </>
          ) : (
            <div className="flex flex-col items-center justify-center h-96 bg-white rounded-xl shadow-lg border-2 border-dashed border-gray-300 text-gray-500 transition-all hover:border-indigo-400 hover:bg-indigo-50">
              <div className="text-6xl mb-4">📹</div>
              <p className="text-xl font-semibold mb-2">Sube un video para comenzar</p>
              <p className="text-sm text-gray-400">Selecciona un archivo de video para empezar a editarlo</p>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;

