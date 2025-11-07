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
  processing_time?: number;
}

export interface SubtitleConfig {
  text: string;
  start_time: number;
  end_time: number;
  font_size: number;
  font_style: 'normal' | 'bold' | 'italic' | 'bold_italic';
  font_color: 'white' | 'black' | 'red' | 'blue' | 'green' | 'yellow';
  position_x?: number;
  position_y?: number;
}

export interface EditCommand {
  video_id: string;
  edit_type: string;
  subtitles?: SubtitleConfig[];
  font_style?: string;
  font_size?: number;
  font_color?: string;
  user_prompt: string;
}

