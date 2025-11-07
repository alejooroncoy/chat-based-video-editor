import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_APP_API_URL || 'http://localhost:8000/api/v1';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface Video {
  id: string;
  filename: string;
  status: string;
  original_path?: string;
  processed_path?: string;
  original_url?: string;
  processed_url?: string;
  created_at: string;
  updated_at: string;
  duration?: number;
  size?: number;
}

export interface EditResult {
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

export interface VideoStatus {
  video: Video;
  edits: EditResult[];
  status: string;
}

export const uploadVideo = async (file: File): Promise<Video> => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await apiClient.post<Video>('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
};

export const editVideo = async (videoId: string, userPrompt: string): Promise<EditResult> => {
  const response = await apiClient.post<EditResult>('/edit', {
    video_id: videoId,
    user_prompt: userPrompt,
  });

  return response.data;
};

export const getVideo = async (videoId: string): Promise<Video> => {
  const response = await apiClient.get<Video>(`/video/${videoId}`);
  return response.data;
};

export const getVideoStatus = async (videoId: string): Promise<VideoStatus> => {
  const response = await apiClient.get<VideoStatus>(`/video/${videoId}/status`);
  return response.data;
};

export const getAllVideos = async (): Promise<Video[]> => {
  const response = await apiClient.get<Video[]>('/videos');
  return response.data;
};

export interface RestoreRequest {
  video_id: string;
  edit_type?: string;
  restore_all?: boolean;
}

export const restoreEdit = async (request: RestoreRequest): Promise<EditResult> => {
  const response = await apiClient.post<EditResult>('/restore', request);
  return response.data;
};

