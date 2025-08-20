"""
YouTube Multi-Channel Uploader
=============================

A professional YouTube uploader that supports multiple brand channels with 
separate authentication, daily upload limits, thumbnail management, and 
comprehensive configuration options.

Author: Claude AI Assistant
Purpose: Automate video uploads to multiple YouTube brand channels
Features:
- Multi-brand channel support with separate authentication
- Daily upload limits (10 videos per day)
- Automatic thumbnail detection and upload
- Playlist integration
- Per-video and global configuration
- Interactive menu system
"""

# Import required libraries for Google authentication and YouTube API
from google_auth_oauthlib.flow import InstalledAppFlow  # OAuth2 flow for authentication
from google.auth.transport.requests import Request      # For refreshing expired tokens
from google.oauth2.credentials import Credentials       # OAuth2 credentials handling
from googleapiclient.discovery import build             # YouTube API client builder
from googleapiclient.http import MediaFileUpload        # For uploading video files
import os                                                # File system operations
import shutil                                           # File moving operations
import json                                             # JSON configuration files
import pickle                                           # Credential storage
from datetime import datetime, date                     # Date/time for logging
from PIL import Image                                   # Image processing for thumbnails

class YouTubeUploader:
    """
    Main class for handling YouTube uploads to multiple brand channels.
    
    This class manages:
    - Authentication for multiple brand channels
    - Video uploads with metadata and thumbnails
    - Daily upload limits and tracking
    - Configuration management
    - File organization and cleanup
    """
    
    def __init__(self):
        """
        Initialize the YouTube uploader with all necessary configurations.
        Sets up folder structure and loads existing configurations.
        """
        
        # YouTube API configuration - these permissions allow full upload control
        self.SCOPES = [
            'https://www.googleapis.com/auth/youtube.upload',     # Upload videos
            'https://www.googleapis.com/auth/youtube',            # Full YouTube access
            'https://www.googleapis.com/auth/youtube.force-ssl'   # Secure connections
        ]
        self.API_SERVICE_NAME = 'youtube'    # YouTube API service name
        self.API_VERSION = 'v3'              # API version (current stable)
        
        # File and folder paths - organized structure for easy management
        self.CLIENT_SECRETS_FILE = 'client_secrets.json'    # Google API credentials
        self.UPLOAD_FOLDER = 'upload'                       # Videos waiting to be uploaded
        self.FINISHED_FOLDER = 'finished'                   # Successfully uploaded videos
        self.THUMBNAILS_FOLDER = 'thumbnails'               # Thumbnail images
        self.CREDENTIALS_FOLDER = 'credentials'             # Authentication files per channel
        self.UPLOAD_LOG_FILE = 'upload_log.json'           # Daily upload tracking
        self.CONFIG_FILE = 'upload_config.json'            # Default upload settings
        self.CHANNELS_FILE = 'channels.json'               # Channel configurations
        
        # Upload limits - YouTube allows limited uploads per day
        self.MAX_UPLOADS_PER_DAY = 10  # Conservative limit to avoid API quotas
        
        # Create all necessary folders automatically
        # exist_ok=True means no error if folder already exists
        os.makedirs(self.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(self.FINISHED_FOLDER, exist_ok=True)
        os.makedirs(self.THUMBNAILS_FOLDER, exist_ok=True)
        os.makedirs(self.CREDENTIALS_FOLDER, exist_ok=True)
        
        # Load existing configurations or create defaults
        self.default_config = self.load_default_config()  # Global upload settings
        self.channels = self.load_channels()              # Brand channel list
        self.current_channel = None                       # Currently selected channel
    
    def load_default_config(self):
        """
        Load default upload configuration from file or create new one.
        
        This sets up the standard settings that will be used for all uploads
        unless overridden by video-specific configuration files.
        
        Returns:
            dict: Configuration dictionary with default upload settings
        """
        default_config = {
            "title": "{filename}",
            "description": "Video uploaded automatically\n\n🔔 Like and Subscribe for more content!",
            "tags": ["video", "content"],
            "keywords": "",
            "privacy_status": "private",
            "category_id": "22",  # People & Blogs
            "language": "en",
            "license": "youtube",
            "playlist_id": None,
            "thumbnail": None,
            "recording_date": None,
            "embeddable": True,
            "public_stats_viewable": True,
            "made_for_kids": False,
            "auto_levels": True,
            "stabilize": False
        }
        
        if os.path.exists(self.CONFIG_FILE):
            try:
                with open(self.CONFIG_FILE, 'r') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except (json.JSONDecodeError, FileNotFoundError):
                pass
        else:
            # Create default config file
            self.save_config(default_config)
        
        return default_config
    
    def save_config(self, config):
        """Save configuration to file"""
        with open(self.CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
    
    def load_channels(self):
        """Load saved channel configurations"""
        if os.path.exists(self.CHANNELS_FILE):
            try:
                with open(self.CHANNELS_FILE, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                pass
        
        # Default channels structure
        return {
            "channels": [],
            "default_channel": None
        }
    
    def save_channels(self):
        """Save channel configurations"""
        with open(self.CHANNELS_FILE, 'w') as f:
            json.dump(self.channels, f, indent=2)
    
    def add_channel(self, channel_name, channel_id=None, description=""):
        """
        Add a new brand channel to the configuration.
        
        This registers a new YouTube brand channel for uploading. Each channel
        will have its own authentication file and can be selected for uploads.
        
        Args:
            channel_name (str): Display name for the channel (e.g., "Health Motivation")
            channel_id (str, optional): YouTube channel ID (UCxxxxxxxxx)
            description (str, optional): Description of the channel's purpose
            
        Returns:
            bool: True if channel was added successfully, False if already exists
        """
        # Check if channel already exists
        for channel in self.channels["channels"]:
            if channel["name"] == channel_name:
                print(f"Channel '{channel_name}' already exists")
                return False
        
        new_channel = {
            "name": channel_name,
            "id": channel_id,
            "description": description,
            "credential_file": f"{self.CREDENTIALS_FOLDER}/youtube_token_{channel_name.replace(' ', '_')}.pickle",
            "authenticated": False
        }
        
        self.channels["channels"].append(new_channel)
        
        # Set as default if it's the first channel
        if not self.channels["default_channel"]:
            self.channels["default_channel"] = channel_name
        
        self.save_channels()
        print(f"Added channel: {channel_name}")
        return True
    
    def list_channels(self):
        """List all configured channels"""
        if not self.channels["channels"]:
            print("No channels configured")
            return []
        
        print("Configured channels:")
        for i, channel in enumerate(self.channels["channels"], 1):
            status = "✓ Authenticated" if channel.get("authenticated") else "✗ Not authenticated"
            default = " (Default)" if channel["name"] == self.channels.get("default_channel") else ""
            print(f"{i}. {channel['name']}{default} - {status}")
            if channel.get("description"):
                print(f"   Description: {channel['description']}")
            if channel.get("id"):
                print(f"   Channel ID: {channel['id']}")
        
        return self.channels["channels"]
    
    def select_channel(self, channel_name):
        """Select a channel for uploads"""
        for channel in self.channels["channels"]:
            if channel["name"] == channel_name:
                self.current_channel = channel
                print(f"Selected channel: {channel_name}")
                return True
        
        print(f"Channel '{channel_name}' not found")
        return False
    
    def get_channel_credential_file(self, channel_name):
        """Get credential file path for a specific channel"""
        for channel in self.channels["channels"]:
            if channel["name"] == channel_name:
                return channel["credential_file"]
        return None
    
    def get_upload_count_today(self):
        """Get number of uploads today"""
        today = str(date.today())
        
        if not os.path.exists(self.UPLOAD_LOG_FILE):
            return 0
            
        try:
            with open(self.UPLOAD_LOG_FILE, 'r') as f:
                log_data = json.load(f)
                return log_data.get(today, 0)
        except (json.JSONDecodeError, FileNotFoundError):
            return 0
    
    def update_upload_count(self):
        """Update upload count for today"""
        today = str(date.today())
        
        log_data = {}
        if os.path.exists(self.UPLOAD_LOG_FILE):
            try:
                with open(self.UPLOAD_LOG_FILE, 'r') as f:
                    log_data = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                log_data = {}
        
        log_data[today] = log_data.get(today, 0) + 1
        
        with open(self.UPLOAD_LOG_FILE, 'w') as f:
            json.dump(log_data, f, indent=2)
    
    def move_to_finished(self, video_path):
        """Move uploaded video to finished folder"""
        filename = os.path.basename(video_path)
        finished_path = os.path.join(self.FINISHED_FOLDER, filename)
        
        # If file already exists in finished folder, add timestamp
        if os.path.exists(finished_path):
            name, ext = os.path.splitext(filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{name}_{timestamp}{ext}"
            finished_path = os.path.join(self.FINISHED_FOLDER, filename)
        
        shutil.move(video_path, finished_path)
        return finished_path
        
    def get_youtube_service(self, channel_name=None):
        """
        Get authenticated YouTube API service for a specific brand channel.
        
        This is the core authentication method that handles:
        - Loading saved credentials for the specified channel
        - Refreshing expired tokens automatically
        - Starting new authentication flow if needed
        - Saving credentials for future use
        
        IMPORTANT: When the browser opens for authentication, you MUST select
        the correct brand channel, not your personal account.
        
        Args:
            channel_name (str, optional): Name of channel to authenticate for.
                                        Uses current_channel if not specified.
        
        Returns:
            googleapiclient.discovery.Resource: Authenticated YouTube API client
            None: If authentication fails
        """
        try:
            if not os.path.exists(self.CLIENT_SECRETS_FILE):
                print(f"Error: {self.CLIENT_SECRETS_FILE} not found!")
                print("Please download the client secrets file from Google Cloud Console")
                return None
            
            # Determine which channel to authenticate for
            if channel_name:
                target_channel = channel_name
            elif self.current_channel:
                target_channel = self.current_channel["name"]
            else:
                target_channel = self.channels.get("default_channel", "default")
            
            # Get credential file for this channel
            credential_file = self.get_channel_credential_file(target_channel)
            if not credential_file:
                credential_file = f"{self.CREDENTIALS_FOLDER}/youtube_token_{target_channel.replace(' ', '_')}.pickle"
            
            creds = None
            
            # Load existing credentials
            if os.path.exists(credential_file):
                with open(credential_file, 'rb') as token:
                    creds = pickle.load(token)
                    print(f"Loaded saved credentials for channel: {target_channel}")
            
            # If there are no (valid) credentials available, authenticate
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    try:
                        print(f"Refreshing expired credentials for {target_channel}...")
                        creds.refresh(Request())
                        print("Credentials refreshed successfully")
                    except Exception as e:
                        print(f"Failed to refresh credentials: {e}")
                        creds = None
                
                if not creds:
                    print(f"Starting authentication for channel: {target_channel}")
                    print("Please select the correct brand channel when prompted!")
                    
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.CLIENT_SECRETS_FILE, self.SCOPES)
                    creds = flow.run_local_server()
                
                # Save credentials for this specific channel
                with open(credential_file, 'wb') as token:
                    pickle.dump(creds, token)
                    print(f"Credentials saved for channel: {target_channel}")
                
                # Update channel authentication status
                self.update_channel_auth_status(target_channel, True)
            
            return build(self.API_SERVICE_NAME, self.API_VERSION, credentials=creds)
            
        except Exception as e:
            print(f"Error setting up YouTube service: {str(e)}")
            return None
    
    def update_channel_auth_status(self, channel_name, authenticated):
        """Update authentication status for a channel"""
        for channel in self.channels["channels"]:
            if channel["name"] == channel_name:
                channel["authenticated"] = authenticated
                self.save_channels()
                break

    def find_thumbnail(self, video_path):
        """Find thumbnail for video"""
        video_name = os.path.splitext(os.path.basename(video_path))[0]
        
        # Look for thumbnail with same name as video
        for ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
            thumbnail_path = os.path.join(self.THUMBNAILS_FOLDER, f"{video_name}{ext}")
            if os.path.exists(thumbnail_path):
                return thumbnail_path
        
        # Look for default thumbnail
        default_thumbnail = os.path.join(self.THUMBNAILS_FOLDER, f"default{ext}")
        if os.path.exists(default_thumbnail):
            return default_thumbnail
            
        return None
    
    def upload_thumbnail(self, youtube, video_id, thumbnail_path):
        """Upload thumbnail for video"""
        try:
            if not os.path.exists(thumbnail_path):
                return f"Thumbnail not found: {thumbnail_path}"
            
            # Validate thumbnail
            try:
                with Image.open(thumbnail_path) as img:
                    width, height = img.size
                    if width < 640 or height < 360:
                        return "Thumbnail must be at least 640x360 pixels"
                    if width > 1280 or height > 720:
                        return "Thumbnail must not exceed 1280x720 pixels"
                    
            except Exception as e:
                return f"Invalid thumbnail image: {str(e)}"
            
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(thumbnail_path)
            ).execute()
            
            return "Thumbnail uploaded successfully"
        except Exception as e:
            return f"Error uploading thumbnail: {str(e)}"
    
    def add_to_playlist(self, youtube, video_id, playlist_id):
        """Add video to playlist"""
        try:
            youtube.playlistItems().insert(
                part="snippet",
                body={
                    "snippet": {
                        "playlistId": playlist_id,
                        "resourceId": {
                            "kind": "youtube#video",
                            "videoId": video_id
                        }
                    }
                }
            ).execute()
            return "Added to playlist successfully"
        except Exception as e:
            return f"Error adding to playlist: {str(e)}"

    def upload_video(self, video_path, config=None):
        """
        Upload a single video to YouTube with full configuration support.
        
        This method handles the complete upload process:
        1. Authenticates with the selected channel
        2. Processes video metadata (title, description, tags)
        3. Uploads the video file
        4. Uploads thumbnail if available
        5. Adds video to playlist if specified
        6. Moves completed video to finished folder
        7. Updates daily upload counter
        
        Args:
            video_path (str): Full path to the video file to upload
            config (dict, optional): Override configuration for this specific video
                                    Merges with default_config if provided
        
        Returns:
            str: Success message with video ID and details, or error message
        """
        try:
            if not os.path.exists(video_path):
                raise FileNotFoundError(f"Video file not found: {video_path}")
                
            youtube = self.get_youtube_service()
            if not youtube:
                return "Failed to initialize YouTube service"
            
            # Merge with default config
            upload_config = self.default_config.copy()
            if config:
                upload_config.update(config)
            
            # Process title with filename placeholder
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            title = upload_config['title'].replace('{filename}', video_name)
            
            # Build video metadata
            snippet = {
                'title': title,
                'description': upload_config['description'],
                'tags': upload_config['tags'],
                'categoryId': upload_config['category_id'],
                'defaultLanguage': upload_config['language']
            }
            
            if upload_config['keywords']:
                snippet['keywords'] = upload_config['keywords']
            
            if upload_config['recording_date']:
                snippet['recordingDate'] = upload_config['recording_date']
            
            status = {
                'privacyStatus': upload_config['privacy_status'],
                'embeddable': upload_config['embeddable'],
                'license': upload_config['license'],
                'publicStatsViewable': upload_config['public_stats_viewable'],
                'madeForKids': upload_config['made_for_kids']
            }
            
            processing_details = {
                'processingProgress': {
                    'partsTotal': 1,
                    'partsProcessed': 0
                }
            }
            
            body = {
                'snippet': snippet,
                'status': status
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
            video_id = response['id']
            results = [f"Video uploaded successfully! Video ID: {video_id}"]
            
            # Upload thumbnail if specified or found
            thumbnail_path = upload_config.get('thumbnail') or self.find_thumbnail(video_path)
            if thumbnail_path:
                thumbnail_result = self.upload_thumbnail(youtube, video_id, thumbnail_path)
                results.append(f"Thumbnail: {thumbnail_result}")
            
            # Add to playlist if specified
            if upload_config.get('playlist_id'):
                playlist_result = self.add_to_playlist(youtube, video_id, upload_config['playlist_id'])
                results.append(f"Playlist: {playlist_result}")
            
            # Update upload count and move file to finished folder
            self.update_upload_count()
            finished_path = self.move_to_finished(video_path)
            results.append(f"File moved to: {finished_path}")
            
            return " | ".join(results)
        except Exception as e:
            return f"Error uploading video: {str(e)}"

    def upload_videos_from_folder(self):
        """Upload videos from upload folder (max 10 per day)"""
        results = []
        
        # Check today's upload count
        uploads_today = self.get_upload_count_today()
        remaining_uploads = self.MAX_UPLOADS_PER_DAY - uploads_today
        
        if remaining_uploads <= 0:
            return [f"Daily upload limit reached ({self.MAX_UPLOADS_PER_DAY} uploads). Try again tomorrow."]
        
        print(f"Uploads today: {uploads_today}/{self.MAX_UPLOADS_PER_DAY}")
        print(f"Remaining uploads: {remaining_uploads}")
        
        # Look for video files in upload folder
        video_files = [f for f in os.listdir(self.UPLOAD_FOLDER) 
                      if f.lower().endswith(('.mp4', '.mov', '.avi', '.mkv'))]
        
        if not video_files:
            return ["No videos found in upload folder."]
        
        # Limit to remaining uploads for today
        videos_to_upload = video_files[:remaining_uploads]
        
        for video_file in videos_to_upload:
            video_path = os.path.join(self.UPLOAD_FOLDER, video_file)
            
            # Load video-specific config if it exists
            config_file = os.path.join(self.UPLOAD_FOLDER, f"{os.path.splitext(video_file)[0]}_config.json")
            video_config = {}
            
            if os.path.exists(config_file):
                try:
                    with open(config_file, 'r') as f:
                        video_config = json.load(f)
                except (json.JSONDecodeError, FileNotFoundError):
                    pass
            else:
                # Generate smart defaults for countdown timer videos
                name_without_ext = os.path.splitext(video_file)[0]
                
                if 'countdown' in name_without_ext.lower() and 'timer' in name_without_ext.lower():
                    # Try to extract duration from filename
                    parts = name_without_ext.split('_')
                    duration = None
                    for part in parts:
                        if part.endswith('s') and part[:-1].isdigit():
                            duration = part[:-1]
                            break
                    
                    if duration:
                        video_config = {
                            "title": f"{duration} Second Countdown Timer",
                            "description": f"""Professional countdown timer video - {duration} seconds
Perfect for presentations, workouts, cooking, or any timing needs.

🔔 Like and Subscribe for more timer videos!

#countdown #timer #{duration}seconds""",
                            "tags": ["countdown", "timer", f"{duration}seconds", "productivity"],
                            "category_id": "26",  # Howto & Style
                            "privacy_status": "public"
                        }
            
            result = self.upload_video(video_path, video_config)
            
            results.append(f"{video_file}: {result}")
            print(f"Processed {video_file}: {result}")
            
            # Stop if we've hit our daily limit
            if len(results) >= remaining_uploads:
                break
        
        return results

    def create_example_configs(self):
        """Create example configuration files"""
        # Example video-specific config
        example_video_config = {
            "title": "My Amazing Video Title",
            "description": """This is a detailed description of my video.

🎥 Check out more videos on my channel!
🔔 Don't forget to like and subscribe!

Follow me on social media:
- Instagram: @myhandle
- Twitter: @myhandle

#video #content #amazing""",
            "tags": ["video", "content", "tutorial", "amazing"],
            "keywords": "video, tutorial, how to, amazing",
            "privacy_status": "public",
            "category_id": "22",  # People & Blogs
            "language": "en",
            "license": "youtube",
            "playlist_id": "PLexampleplaylistid123456",
            "thumbnail": "thumbnails/my_video_thumbnail.jpg",
            "embeddable": True,
            "public_stats_viewable": True,
            "made_for_kids": False
        }
        
        # Save example config
        example_path = os.path.join(self.UPLOAD_FOLDER, "example_video_config.json")
        with open(example_path, 'w') as f:
            json.dump(example_video_config, f, indent=2)
        
        # Create example default config with all options documented
        full_config_example = {
            "title": "{filename}",  # Use {filename} to auto-generate from video name
            "description": """Video uploaded automatically

🔔 Like and Subscribe for more content!

Visit our website: https://example.com
Follow us on social media!

#video #content #automated""",
            "tags": ["video", "content", "automated"],
            "keywords": "video, content, automated upload",  # Comma-separated keywords
            "privacy_status": "private",  # private, public, unlisted, privatescheduled
            "category_id": "22",  # See YouTube categories: 22=People & Blogs, 26=Howto & Style, etc.
            "language": "en",  # ISO language code
            "license": "youtube",  # youtube or creativeCommon
            "playlist_id": None,  # Set to playlist ID to auto-add videos
            "thumbnail": None,  # Path to thumbnail or None for auto-search
            "recording_date": None,  # ISO format: 2023-12-25T00:00:00Z
            "embeddable": True,  # Allow embedding on other sites
            "public_stats_viewable": True,  # Show view counts
            "made_for_kids": False,  # COPPA compliance
            "auto_levels": True,  # Auto enhance video
            "stabilize": False  # Video stabilization
        }
        
        config_example_path = "upload_config_example.json"
        with open(config_example_path, 'w') as f:
            json.dump(full_config_example, f, indent=2)
        
        print(f"Example configurations created:")
        print(f"- Video-specific config: {example_path}")
        print(f"- Default config example: {config_example_path}")
        print(f"- Active default config: {self.CONFIG_FILE}")
        
        return [example_path, config_example_path]

def main_menu(uploader):
    """
    Display and handle the main interactive menu.
    
    This is the user interface that provides access to all uploader functions:
    - Channel management (add, list, select, authenticate)
    - Upload operations (upload videos, check quotas)
    - Configuration (create examples, view folders)
    
    Args:
        uploader (YouTubeUploader): The main uploader instance
    """
    while True:
        print("\n" + "=" * 50)
        print("YOUTUBE MULTI-CHANNEL UPLOADER")
        print("=" * 50)
        
        print("\n📺 CHANNEL MANAGEMENT:")
        print("1. List channels")
        print("2. Add new channel")
        print("3. Select channel for upload")
        print("4. Authenticate channel")
        
        print("\n📤 UPLOAD OPERATIONS:")
        print("5. Upload videos from folder")
        print("6. Show upload quota")
        
        print("\n⚙️ CONFIGURATION:")
        print("7. Create example configs")
        print("8. Show folders")
        
        print("\n0. Exit")
        
        choice = input("\nEnter your choice (0-8): ").strip()
        
        if choice == "0":
            break
        elif choice == "1":
            uploader.list_channels()
        elif choice == "2":
            add_new_channel(uploader)
        elif choice == "3":
            select_channel_for_upload(uploader)
        elif choice == "4":
            authenticate_channel(uploader)
        elif choice == "5":
            upload_videos(uploader)
        elif choice == "6":
            show_upload_quota(uploader)
        elif choice == "7":
            uploader.create_example_configs()
        elif choice == "8":
            show_folders(uploader)
        else:
            print("Invalid choice. Please try again.")

def add_new_channel(uploader):
    """Add a new channel"""
    print("\n📺 ADD NEW CHANNEL")
    print("-" * 20)
    
    name = input("Enter channel name: ").strip()
    if not name:
        print("Channel name cannot be empty")
        return
    
    channel_id = input("Enter channel ID (optional): ").strip() or None
    description = input("Enter description (optional): ").strip() or ""
    
    if uploader.add_channel(name, channel_id, description):
        print(f"✓ Channel '{name}' added successfully!")
        print("Don't forget to authenticate this channel before uploading.")

def select_channel_for_upload(uploader):
    """Select a channel for uploads"""
    channels = uploader.list_channels()
    if not channels:
        print("No channels configured. Add a channel first.")
        return
    
    try:
        choice = input("\nEnter channel number to select: ").strip()
        channel_num = int(choice) - 1
        
        if 0 <= channel_num < len(channels):
            channel_name = channels[channel_num]["name"]
            if uploader.select_channel(channel_name):
                print(f"✓ Selected: {channel_name}")
            else:
                print("Failed to select channel")
        else:
            print("Invalid channel number")
    except ValueError:
        print("Please enter a valid number")

def authenticate_channel(uploader):
    """
    Guide user through authenticating a specific brand channel.
    
    This function:
    1. Shows list of configured channels
    2. Prompts user to select which channel to authenticate
    3. Provides clear instructions for the authentication process
    4. Emphasizes the importance of selecting the correct brand channel
    5. Tests the authentication by making an API call
    
    CRITICAL: Users must select the correct brand channel during OAuth flow,
    not their personal Google account.
    
    Args:
        uploader (YouTubeUploader): The main uploader instance
    """
    channels = uploader.list_channels()
    if not channels:
        print("No channels configured. Add a channel first.")
        return
    
    try:
        choice = input("\nEnter channel number to authenticate: ").strip()
        channel_num = int(choice) - 1
        
        if 0 <= channel_num < len(channels):
            channel_name = channels[channel_num]["name"]
            print(f"\n🔐 Authenticating channel: {channel_name}")
            print("A browser window will open. Please:")
            print("1. Sign in to your Google account")
            print("2. SELECT THE CORRECT BRAND CHANNEL when prompted")
            print("3. Grant permissions")
            
            input("Press Enter when ready to authenticate...")
            
            # Test authentication by getting YouTube service
            youtube = uploader.get_youtube_service(channel_name)
            if youtube:
                print(f"✓ Authentication successful for: {channel_name}")
            else:
                print(f"✗ Authentication failed for: {channel_name}")
        else:
            print("Invalid channel number")
    except ValueError:
        print("Please enter a valid number")

def upload_videos(uploader):
    """Upload videos with current channel selection"""
    if not uploader.current_channel:
        print("No channel selected. Please select a channel first.")
        return
    
    print(f"\n📤 Uploading videos to: {uploader.current_channel['name']}")
    results = uploader.upload_videos_from_folder()
    
    print("\n=== Upload Summary ===")
    for result in results:
        print(result)

def show_upload_quota(uploader):
    """Show current upload quota"""
    uploads_today = uploader.get_upload_count_today()
    remaining = uploader.MAX_UPLOADS_PER_DAY - uploads_today
    print(f"\n📊 Daily Quota: {uploads_today}/{uploader.MAX_UPLOADS_PER_DAY} (remaining: {remaining})")

def show_folders(uploader):
    """Show folder structure"""
    print(f"\n📁 Folder Structure:")
    print(f"- Upload folder: {uploader.UPLOAD_FOLDER}")
    print(f"- Finished folder: {uploader.FINISHED_FOLDER}")
    print(f"- Thumbnails folder: {uploader.THUMBNAILS_FOLDER}")
    print(f"- Credentials folder: {uploader.CREDENTIALS_FOLDER}")

if __name__ == "__main__":
    try:
        import sys
        uploader = YouTubeUploader()
        
        # Check command line arguments
        if len(sys.argv) > 1:
            if sys.argv[1] == '--create-examples':
                uploader.create_example_configs()
                sys.exit(0)
            elif sys.argv[1] == '--help':
                print("YouTube Multi-Channel Uploader")
                print("Usage:")
                print("  python youtubeupload.py                 - Run interactive menu")
                print("  python youtubeupload.py --create-examples - Create example configs")
                print("  python youtubeupload.py --help          - Show this help")
                sys.exit(0)
        
        # Run interactive menu
        main_menu(uploader)
            
    except KeyboardInterrupt:
        print("\n\nExiting...")
    except Exception as e:
        print(f"An error occurred: {str(e)}")