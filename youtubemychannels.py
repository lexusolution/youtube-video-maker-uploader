from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import json
import os
import pickle
from datetime import datetime
y
class YouTubeChannelsAPI:
    def __init__(self):
        self.SCOPES = [
            'https://www.googleapis.com/auth/youtube.readonly',
            'https://www.googleapis.com/auth/youtube'
        ]
        self.API_SERVICE_NAME = 'youtube'
        self.API_VERSION = 'v3'
        self.CLIENT_SECRETS_FILE = 'client_secrets.json'
        self.TOKEN_FILE = 'youtube_channels_token.pickle'
        
    def get_youtube_service(self):
        """Get authenticated YouTube service with credential caching"""
        try:
            creds = None
            
            # Load existing credentials from token file
            if os.path.exists(self.TOKEN_FILE):
                with open(self.TOKEN_FILE, 'rb') as token:
                    creds = pickle.load(token)
                    print("Loaded saved credentials")
            
            # If there are no (valid) credentials available, let the user log in
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    try:
                        print("Refreshing expired credentials...")
                        creds.refresh(Request())
                        print("Credentials refreshed successfully")
                    except Exception as e:
                        print(f"Failed to refresh credentials: {e}")
                        creds = None
                
                if not creds:
                    if not os.path.exists(self.CLIENT_SECRETS_FILE):
                        print(f"Error: {self.CLIENT_SECRETS_FILE} not found!")
                        print("Please download the client secrets file from Google Cloud Console")
                        return None
                    
                    print("Starting new authentication flow...")
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.CLIENT_SECRETS_FILE, self.SCOPES)
                    creds = flow.run_local_server()
                
                # Save the credentials for the next run
                with open(self.TOKEN_FILE, 'wb') as token:
                    pickle.dump(creds, token)
                    print(f"Credentials saved to {self.TOKEN_FILE}")
            
            return build(self.API_SERVICE_NAME, self.API_VERSION, credentials=creds)
            
        except Exception as e:
            print(f"Error setting up YouTube service: {str(e)}")
            return None

    def clear_stored_credentials(self):
        """Clear stored credentials to force re-authentication"""
        if os.path.exists(self.TOKEN_FILE):
            os.remove(self.TOKEN_FILE)
            print(f"Removed stored credentials: {self.TOKEN_FILE}")
            print("Next run will require fresh authentication")
        else:
            print("No stored credentials found")

    def get_my_channels(self):
        """Get all channels owned and managed by the authenticated user"""
        try:
            youtube = self.get_youtube_service()
            if not youtube:
                return None
            
            channels = []
            channel_ids_found = set()
            
            print("Fetching owned channels...")
            # Get channels owned by the authenticated user with pagination
            next_page_token = None
            owned_channels_count = 0
            
            while True:
                owned_request = youtube.channels().list(
                    part='snippet,statistics,contentDetails,status,brandingSettings',
                    mine=True,
                    maxResults=50,
                    pageToken=next_page_token
                )
                
                owned_response = owned_request.execute()
                owned_items = owned_response.get('items', [])
                owned_channels_count += len(owned_items)
                
                # Process owned channels
                for item in owned_items:
                    channel = self._extract_channel_info(item, 'owned')
                    channels.append(channel)
                    channel_ids_found.add(item['id'])
                
                next_page_token = owned_response.get('nextPageToken')
                if not next_page_token:
                    break
            
            print(f"Found {owned_channels_count} owned channel(s)")
            
            # Try to get managed channels (channels you have access to but don't own)
            print("Fetching managed channels...")
            try:
                # Get all subscriptions to find potential managed channels
                subscriptions_request = youtube.subscriptions().list(
                    part='snippet',
                    mine=True,
                    maxResults=50
                )
                
                subs_response = subscriptions_request.execute()
                managed_channel_ids = []
                
                # Extract channel IDs from subscriptions (this is a workaround)
                for sub in subs_response.get('items', []):
                    channel_id = sub['snippet']['resourceId']['channelId']
                    if channel_id not in channel_ids_found:
                        managed_channel_ids.append(channel_id)
                
                print(f"Checking {len(managed_channel_ids)} potential managed channels...")
                
                # Try to get details for each potential managed channel
                for channel_id in managed_channel_ids[:10]:  # Limit to avoid quota issues
                    try:
                        managed_request = youtube.channels().list(
                            part='snippet,statistics,contentDetails,status,brandingSettings',
                            id=channel_id
                        )
                        
                        managed_response = managed_request.execute()
                        
                        for item in managed_response.get('items', []):
                            # Check if we can actually manage this channel by trying to access its details
                            if item['id'] not in channel_ids_found:
                                channel = self._extract_channel_info(item, 'managed')
                                channels.append(channel)
                                channel_ids_found.add(item['id'])
                    except:
                        # Skip channels we can't access
                        pass
                        
            except Exception as e:
                print(f"Note: Could not fetch managed channels: {e}")
            
            # Also try forUsername parameter for legacy channels
            print("Checking for legacy channel access...")
            try:
                # This is less common but worth trying
                legacy_request = youtube.channels().list(
                    part='snippet,statistics,contentDetails,status,brandingSettings',
                    managedByMe=True,
                    maxResults=50
                )
                
                legacy_response = legacy_request.execute()
                
                for item in legacy_response.get('items', []):
                    if item['id'] not in channel_ids_found:
                        channel = self._extract_channel_info(item, 'legacy_managed')
                        channels.append(channel)
                        channel_ids_found.add(item['id'])
                        
                print(f"Found {len(legacy_response.get('items', []))} legacy managed channel(s)")
                        
            except Exception as e:
                print(f"Note: Legacy managed channel check failed: {e}")
            
            print(f"Total channels found: {len(channels)}")
            return channels
            
        except Exception as e:
            print(f"Error fetching channels: {str(e)}")
            return None

    def _extract_channel_info(self, item, channel_type='owned'):
        """Extract channel information from API response"""
        snippet = item.get('snippet', {})
        statistics = item.get('statistics', {})
        status = item.get('status', {})
        branding = item.get('brandingSettings', {})
        content_details = item.get('contentDetails', {})
        
        channel = {
            'channel_id': item['id'],
            'title': snippet.get('title', 'Unknown'),
            'description': snippet.get('description', ''),
            'custom_url': snippet.get('customUrl', ''),
            'published_at': snippet.get('publishedAt', ''),
            'default_language': snippet.get('defaultLanguage', ''),
            'country': snippet.get('country', ''),
            'thumbnails': snippet.get('thumbnails', {}),
            'view_count': statistics.get('viewCount', '0'),
            'subscriber_count': statistics.get('subscriberCount', '0'),
            'video_count': statistics.get('videoCount', '0'),
            'privacy_status': status.get('privacyStatus', ''),
            'is_linked': status.get('isLinked', False),
            'uploads_playlist_id': content_details.get('relatedPlaylists', {}).get('uploads', ''),
            'channel_keywords': branding.get('channel', {}).get('keywords', ''),
            'channel_trailer_video_id': branding.get('channel', {}).get('unsubscribedTrailer', ''),
            'channel_url': f"https://www.youtube.com/channel/{item['id']}",
            'access_type': channel_type  # owned, managed, or legacy_managed
        }
        
        # Add custom URL if available
        if snippet.get('customUrl'):
            channel['custom_channel_url'] = f"https://www.youtube.com/{snippet['customUrl']}"
        
        return channel

    def get_channel_playlists(self, channel_id):
        """Get all playlists for a specific channel"""
        try:
            youtube = self.get_youtube_service()
            if not youtube:
                return None
            
            playlists = []
            next_page_token = None
            
            while True:
                request = youtube.playlists().list(
                    part='snippet,status,contentDetails',
                    channelId=channel_id,
                    maxResults=50,
                    pageToken=next_page_token
                )
                
                response = request.execute()
                
                for item in response['items']:
                    playlist = {
                        'playlist_id': item['id'],
                        'title': item['snippet']['title'],
                        'description': item['snippet'].get('description', ''),
                        'published_at': item['snippet']['publishedAt'],
                        'privacy_status': item['status']['privacyStatus'],
                        'item_count': item['contentDetails']['itemCount'],
                        'playlist_url': f"https://www.youtube.com/playlist?list={item['id']}"
                    }
                    playlists.append(playlist)
                
                next_page_token = response.get('nextPageToken')
                if not next_page_token:
                    break
            
            return playlists
            
        except Exception as e:
            print(f"Error fetching playlists for channel {channel_id}: {str(e)}")
            return []

    def get_all_my_data(self):
        """Get comprehensive data about all my channels"""
        try:
            channels = self.get_my_channels()
            if not channels:
                return None
            
            print(f"Found {len(channels)} channel(s)")
            
            # Get playlists for each channel
            for channel in channels:
                channel_id = channel['channel_id']
                print(f"Fetching playlists for: {channel['title']}")
                
                playlists = self.get_channel_playlists(channel_id)
                channel['playlists'] = playlists
                print(f"  Found {len(playlists)} playlist(s)")
            
            return {
                'channels': channels,
                'total_channels': len(channels),
                'timestamp': datetime.now().isoformat(),
                'summary': {
                    'total_subscribers': sum(int(ch.get('subscriber_count', '0')) for ch in channels),
                    'total_views': sum(int(ch.get('view_count', '0')) for ch in channels),
                    'total_videos': sum(int(ch.get('video_count', '0')) for ch in channels),
                    'total_playlists': sum(len(ch.get('playlists', [])) for ch in channels)
                }
            }
            
        except Exception as e:
            print(f"Error fetching all channel data: {str(e)}")
            return None

    def save_channels_to_file(self, channels_data, filename='my_youtube_channels.json'):
        """Save channels data to JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(channels_data, f, indent=2, ensure_ascii=False)
            
            print(f"Channel data saved to: {filename}")
            return filename
            
        except Exception as e:
            print(f"Error saving channels to file: {str(e)}")
            return None

    def create_channels_summary(self, channels_data, filename='my_youtube_channels_summary.txt'):
        """Create a human-readable summary of channels"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("MY YOUTUBE CHANNELS SUMMARY\n")
                f.write("=" * 50 + "\n\n")
                
                if not channels_data or 'channels' not in channels_data:
                    f.write("No channel data available\n")
                    return filename
                
                channels = channels_data['channels']
                summary = channels_data.get('summary', {})
                
                # Overall summary
                f.write("OVERVIEW\n")
                f.write("-" * 20 + "\n")
                f.write(f"Total Channels: {channels_data.get('total_channels', 0)}\n")
                f.write(f"Total Subscribers: {summary.get('total_subscribers', 0):,}\n")
                f.write(f"Total Views: {summary.get('total_views', 0):,}\n")
                f.write(f"Total Videos: {summary.get('total_videos', 0):,}\n")
                f.write(f"Total Playlists: {summary.get('total_playlists', 0):,}\n")
                f.write(f"Generated: {channels_data.get('timestamp', 'Unknown')}\n\n")
                
                # Detailed channel information
                for i, channel in enumerate(channels, 1):
                    access_type = channel.get('access_type', 'owned').upper()
                    f.write(f"CHANNEL {i}: {channel['title']} [{access_type}]\n")
                    f.write("-" * 50 + "\n")
                    f.write(f"Channel ID: {channel['channel_id']}\n")
                    f.write(f"Channel URL: {channel['channel_url']}\n")
                    f.write(f"Access Type: {access_type}\n")
                    
                    if channel.get('custom_channel_url'):
                        f.write(f"Custom URL: {channel['custom_channel_url']}\n")
                    
                    f.write(f"Subscribers: {int(channel.get('subscriber_count', 0)):,}\n")
                    f.write(f"Total Views: {int(channel.get('view_count', 0)):,}\n")
                    f.write(f"Videos: {int(channel.get('video_count', 0)):,}\n")
                    f.write(f"Published: {channel.get('published_at', 'Unknown')}\n")
                    f.write(f"Country: {channel.get('country', 'Not specified')}\n")
                    f.write(f"Language: {channel.get('default_language', 'Not specified')}\n")
                    
                    if channel.get('uploads_playlist_id'):
                        f.write(f"Uploads Playlist: {channel['uploads_playlist_id']}\n")
                    
                    # Description (truncated)
                    description = channel.get('description', '')
                    if description:
                        truncated_desc = description[:200] + "..." if len(description) > 200 else description
                        f.write(f"Description: {truncated_desc}\n")
                    
                    # Playlists
                    playlists = channel.get('playlists', [])
                    f.write(f"\nPlaylists ({len(playlists)}):\n")
                    
                    if playlists:
                        for playlist in playlists[:10]:  # Show first 10 playlists
                            f.write(f"  - {playlist['title']} (ID: {playlist['playlist_id']}, {playlist['item_count']} items)\n")
                        
                        if len(playlists) > 10:
                            f.write(f"  ... and {len(playlists) - 10} more playlists\n")
                    else:
                        f.write("  No playlists found\n")
                    
                    f.write("\n" + "=" * 50 + "\n\n")
            
            print(f"Channel summary saved to: {filename}")
            return filename
            
        except Exception as e:
            print(f"Error creating summary file: {str(e)}")
            return None

if __name__ == "__main__":
    try:
        api = YouTubeChannelsAPI()
        
        print("YouTube Channels Manager")
        print("=" * 30)
        
        # Ask user for options
        print("\nOptions:")
        print("1. Get my channels data (y)")
        print("2. Clear stored credentials and re-authenticate (clear)")
        print("3. Exit (n)")
        
        user_input = input("Enter choice (y/clear/n): ").lower().strip()
        
        if user_input == 'clear':
            api.clear_stored_credentials()
            user_input = input("Now fetch channel data? (y/n): ").lower().strip()
        
        if user_input == 'y' or user_input == 'yes':
            print("\nFetching your YouTube channels data...")
            print("This requires authentication and may take a moment...")
            
            # Get all channel data
            channels_data = api.get_all_my_data()
            
            if channels_data:
                # Save to JSON file
                json_file = api.save_channels_to_file(channels_data)
                
                # Create readable summary
                summary_file = api.create_channels_summary(channels_data)
                
                print(f"\n=== CHANNELS SUMMARY ===")
                print(f"Total Channels: {channels_data.get('total_channels', 0)}")
                
                for channel in channels_data.get('channels', []):
                    access_type = channel.get('access_type', 'owned').upper()
                    print(f"\nChannel: {channel['title']} [{access_type}]")
                    print(f"  ID: {channel['channel_id']}")
                    print(f"  URL: {channel['channel_url']}")
                    print(f"  Access: {access_type}")
                    print(f"  Subscribers: {int(channel.get('subscriber_count', 0)):,}")
                    print(f"  Videos: {int(channel.get('video_count', 0)):,}")
                    print(f"  Playlists: {len(channel.get('playlists', []))}")
                
                print(f"\nFiles created:")
                if json_file:
                    print(f"- Raw data: {json_file}")
                if summary_file:
                    print(f"- Summary: {summary_file}")
                    
            else:
                print("Failed to fetch channel data from API")
                
        else:
            print("Exited without fetching data")
            
    except Exception as e:
        print(f"An error occurred: {str(e)}")