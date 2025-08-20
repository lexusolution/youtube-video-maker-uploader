from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip, ColorClip
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import os
import sys
import os
from moviepy.config import change_settings
# Add these lines at the top after imports
IMAGEMAGICK_BINARY = os.getenv('IMAGEMAGICK_BINARY', 'C:\\Program Files\\ImageMagick-7.1.2-Q16-HDRI\\magick.exe')
change_settings({"IMAGEMAGICK_BINARY": IMAGEMAGICK_BINARY})

class YouTubeVideoMaker:
    def __init__(self):
        self.SCOPES = ['https://www.googleapis.com/auth/youtube.upload']
        self.API_SERVICE_NAME = 'youtube'
        self.API_VERSION = 'v3'
        self.CLIENT_SECRETS_FILE = 'client_secrets.json'
        
    def create_video(self, clips, output_path, size=(720, 480), duration=10):
        """Create a video from multiple clips"""
        try:
            # Create a white background
            background = ColorClip(size, color=(255, 255, 255), duration=duration)
            
            # Add background as the first clip
            all_clips = [background] + clips
            
            # Compose the video
            final_clip = CompositeVideoClip(all_clips)
            final_clip.write_videofile(output_path, fps=24)
            return True
        except Exception as e:
            print(f"Error creating video: {str(e)}")
            return False
        
    def get_youtube_service(self):
        """Get authenticated YouTube service"""
        try:
            if not os.path.exists(self.CLIENT_SECRETS_FILE):
                print(f"Error: {self.CLIENT_SECRETS_FILE} not found!")
                print("Please download the client secrets file from Google Cloud Console")
                return None
                
            flow = InstalledAppFlow.from_client_secrets_file(
                self.CLIENT_SECRETS_FILE, self.SCOPES)
            credentials = flow.run_local_server()
            return build(self.API_SERVICE_NAME, self.API_VERSION, credentials=credentials)
        except Exception as e:
            print(f"Error setting up YouTube service: {str(e)}")
            return None

    def upload_video(self, video_path, title, description, privacy_status='private'):
        """Upload video to YouTube"""
        try:
            if not os.path.exists(video_path):
                raise FileNotFoundError(f"Video file not found: {video_path}")
                
            youtube = self.get_youtube_service()
            if not youtube:
                return "Failed to initialize YouTube service"
            
            body = {
                'snippet': {
                    'title': title,
                    'description': description,
                    'tags': ['auto-generated']
                },
                'status': {
                    'privacyStatus': privacy_status
                }
            }
            
            insert_request = youtube.videos().insert(
                part=','.join(body.keys()),
                body=body,
                media_body=MediaFileUpload(
                    video_path, 
                    chunksize=-1, 
                    resumable=True
                )
            )
            
            response = insert_request.execute()
            return f"Video uploaded successfully! Video ID: {response['id']}"
        except Exception as e:
            return f"Error uploading video: {str(e)}"

if __name__ == "__main__":
    try:
        maker = YouTubeVideoMaker()
        
        # Create a simple video
        text_clip = TextClip("Hello YouTube!", fontsize=70, color='black')
        text_clip = text_clip.set_duration(10)
        text_clip = text_clip.set_position('center')
        
        # Create video
        clips = [text_clip]
        output_path = "my_video.mp4"
        
        if maker.create_video(clips, output_path):
            # Upload to YouTube
            response = maker.upload_video(
                output_path,
                "My Auto-Generated Video",
                "This video was created and uploaded automatically!"
            )
            print(response)
        else:
            print("Failed to create video")
            
    except Exception as e:
        print(f"An error occurred: {str(e)}")
        sys.exit(1)