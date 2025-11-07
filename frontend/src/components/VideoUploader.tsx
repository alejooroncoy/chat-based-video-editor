import React, { useState } from 'react';
import { uploadVideo } from '../services/apiService';

interface VideoUploaderProps {
  onVideoUploaded: (video: any) => void;
}

const VideoUploader: React.FC<VideoUploaderProps> = ({ onVideoUploaded }) => {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  const processFile = async (file: File) => {
    if (!file.type.startsWith('video/')) {
      throw new Error('Por favor, selecciona un archivo de video');
    }

    setUploading(true);
    setError(null);

    try {
      const video = await uploadVideo(file);
      onVideoUploaded(video);
    } catch (err: any) {
      setError(err.message || 'Error al subir el video');
    } finally {
      setUploading(false);
    }
  };

  const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    await processFile(file);
  };

  const handleDragOver = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    event.stopPropagation();
    if (!uploading) {
      setIsDragging(true);
    }
  };

  const handleDragLeave = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragging(false);
  };

  const handleDrop = async (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragging(false);

    if (uploading) return;

    const file = event.dataTransfer.files?.[0];
    if (!file) return;

    await processFile(file);
  };

  return (
    <div className="bg-white p-5 rounded-lg shadow-md">
      <h2 className="m-0 mb-4 text-lg">Subir Video</h2>
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
          isDragging
            ? 'border-blue-500 bg-blue-50'
            : 'border-gray-300 bg-gray-50'
        } ${uploading ? 'opacity-50 pointer-events-none' : ''}`}
      >
        <div className="flex flex-col gap-2.5 items-center">
          <input
            type="file"
            accept="video/*"
            onChange={handleFileChange}
            disabled={uploading}
            id="video-upload"
            className="hidden"
          />
          <label 
            htmlFor="video-upload" 
            className={`inline-block px-5 py-2.5 rounded text-center cursor-pointer transition-colors ${
              uploading 
                ? 'bg-gray-400 cursor-not-allowed' 
                : 'bg-blue-600 hover:bg-blue-700'
            } text-white`}
          >
            {uploading ? 'Subiendo...' : 'Seleccionar Video'}
          </label>
          <p className="text-sm text-gray-500 mt-2">
            o arrastra y suelta un video aquí
          </p>
        </div>
      </div>
      {error && (
        <div className="mt-2.5 p-2.5 bg-red-100 text-red-800 rounded text-sm">
          {error}
        </div>
      )}
    </div>
  );
};

export default VideoUploader;

