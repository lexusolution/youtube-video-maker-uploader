from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import json
import os
import pickle

class YouTubeCategoriesAPI:
    def __init__(self):
        self.SCOPES = ['https://www.googleapis.com/auth/youtube.readonly']
        self.API_SERVICE_NAME = 'youtube'
        self.API_VERSION = 'v3'
        self.CLIENT_SECRETS_FILE = 'client_secrets.json'
        self.TOKEN_FILE = 'youtube_categories_token.pickle'
        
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

    def get_video_categories(self, region_code='US'):
        """Get all video categories for a specific region"""
        try:
            youtube = self.get_youtube_service()
            if not youtube:
                return None
            
            # Get video categories
            request = youtube.videoCategories().list(
                part='snippet',
                regionCode=region_code
            )
            
            response = request.execute()
            
            categories = []
            for item in response['items']:
                category = {
                    'id': item['id'],
                    'title': item['snippet']['title'],
                    'channel_id': item['snippet']['channelId'],
                    'assignable': item['snippet'].get('assignable', True)
                }
                categories.append(category)
            
            return categories
            
        except Exception as e:
            print(f"Error fetching video categories: {str(e)}")
            return None

    def get_guide_categories(self, region_code='US'):
        """Get all guide categories (channel categories) for a specific region"""
        try:
            youtube = self.get_youtube_service()
            if not youtube:
                return None
            
            # Check if guideCategories resource exists
            if not hasattr(youtube, 'guideCategories'):
                print(f"Guide categories not available in current API version")
                return []
            
            # Get guide categories (channel categories)
            request = youtube.guideCategories().list(
                part='snippet',
                regionCode=region_code
            )
            
            response = request.execute()
            
            categories = []
            for item in response['items']:
                category = {
                    'id': item['id'],
                    'title': item['snippet']['title'],
                    'channel_id': item['snippet']['channelId']
                }
                categories.append(category)
            
            return categories
            
        except AttributeError as e:
            print(f"Guide categories API not available: {str(e)}")
            return []
        except Exception as e:
            print(f"Error fetching guide categories: {str(e)}")
            return []

    def get_all_categories(self, region_codes=None):
        """Get all categories for multiple regions"""
        if region_codes is None:
            region_codes = ['US', 'GB', 'CA', 'AU', 'DE', 'FR', 'JP', 'IN', 'BR']
        
        all_data = {
            'video_categories': {},
            'guide_categories': {},
            'regions_processed': [],
            'timestamp': str(datetime.now())
        }
        
        for region in region_codes:
            print(f"Fetching categories for region: {region}")
            
            # Get video categories
            video_categories = self.get_video_categories(region)
            if video_categories:
                all_data['video_categories'][region] = video_categories
                print(f"  Found {len(video_categories)} video categories")
            
            # Get guide categories (channel categories)
            guide_categories = self.get_guide_categories(region)
            if guide_categories:
                all_data['guide_categories'][region] = guide_categories
                print(f"  Found {len(guide_categories)} guide categories")
            
            all_data['regions_processed'].append(region)
        
        return all_data

    def save_categories_to_file(self, categories_data, filename='youtube_categories.json'):
        """Save categories data to JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(categories_data, f, indent=2, ensure_ascii=False)
            
            print(f"Categories saved to: {filename}")
            return filename
            
        except Exception as e:
            print(f"Error saving categories to file: {str(e)}")
            return None

    def create_readable_summary(self, categories_data, filename='youtube_categories_summary.txt'):
        """Create a human-readable summary of categories"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("YOUTUBE CATEGORIES REFERENCE\n")
                f.write("=" * 50 + "\n\n")
                
                # Video Categories Section
                f.write("VIDEO CATEGORIES (for uploads)\n")
                f.write("-" * 30 + "\n\n")
                
                if 'video_categories' in categories_data:
                    # Use US categories as primary reference
                    us_categories = categories_data['video_categories'].get('US', [])
                    
                    for category in sorted(us_categories, key=lambda x: int(x['id'])):
                        assignable = "✓" if category.get('assignable', True) else "✗"
                        f.write(f"ID: {category['id']:2} | {assignable} | {category['title']}\n")
                
                f.write("\n\n")
                
                # Guide Categories Section
                f.write("GUIDE CATEGORIES (channel categories)\n")
                f.write("-" * 35 + "\n\n")
                
                if 'guide_categories' in categories_data:
                    # Use US categories as primary reference
                    us_guide_categories = categories_data['guide_categories'].get('US', [])
                    
                    if us_guide_categories:
                        for category in sorted(us_guide_categories, key=lambda x: x['title']):
                            f.write(f"ID: {category['id']} | {category['title']}\n")
                    else:
                        f.write("Guide categories not available in current YouTube API version\n")
                        f.write("(This feature has been deprecated by YouTube)\n")
                else:
                    f.write("No guide categories data available\n")
                
                f.write("\n\n")
                
                # Regional Summary
                f.write("REGIONAL COVERAGE\n")
                f.write("-" * 17 + "\n\n")
                
                if 'regions_processed' in categories_data:
                    f.write(f"Regions processed: {', '.join(categories_data['regions_processed'])}\n")
                
                f.write(f"\nGenerated: {categories_data.get('timestamp', 'Unknown')}\n")
                
                # Legend
                f.write("\n\nLEGEND\n")
                f.write("-" * 6 + "\n")
                f.write("✓ = Assignable (can be used for uploads)\n")
                f.write("✗ = Not assignable (display only)\n")
            
            print(f"Readable summary saved to: {filename}")
            return filename
            
        except Exception as e:
            print(f"Error creating summary file: {str(e)}")
            return None

    def get_most_common_categories(self):
        """Get the most commonly used video category IDs"""
        common_categories = {
            "1": "Film & Animation",
            "2": "Autos & Vehicles", 
            "10": "Music",
            "15": "Pets & Animals",
            "17": "Sports",
            "19": "Travel & Events",
            "20": "Gaming",
            "22": "People & Blogs",
            "23": "Comedy",
            "24": "Entertainment",
            "25": "News & Politics",
            "26": "Howto & Style",
            "27": "Education",
            "28": "Science & Technology"
        }
        
        return common_categories

if __name__ == "__main__":
    from datetime import datetime
    
    try:
        api = YouTubeCategoriesAPI()
        
        # Show common categories without API call
        print("Most Common YouTube Video Categories:")
        print("=" * 40)
        common_cats = api.get_most_common_categories()
        for cat_id, title in common_cats.items():
            print(f"ID: {cat_id:2} | {title}")
        
        print("\n" + "=" * 40)
        
        # Ask user if they want to fetch full data via API
        print("\nOptions:")
        print("1. Fetch complete category data from YouTube API (y)")
        print("2. Clear stored credentials and re-authenticate (clear)")
        print("3. Skip API fetch (n)")
        
        user_input = input("Enter choice (y/clear/n): ").lower().strip()
        
        if user_input == 'clear':
            api.clear_stored_credentials()
            user_input = input("Now fetch category data? (y/n): ").lower().strip()
        
        if user_input == 'y' or user_input == 'yes':
            print("\nFetching complete category data from YouTube API...")
            print("This requires authentication and may take a moment...")
            
            # Get all categories
            categories_data = api.get_all_categories()
            
            if categories_data:
                # Save to JSON file
                json_file = api.save_categories_to_file(categories_data)
                
                # Create readable summary
                summary_file = api.create_readable_summary(categories_data)
                
                print(f"\nFiles created:")
                if json_file:
                    print(f"- Raw data: {json_file}")
                if summary_file:
                    print(f"- Summary: {summary_file}")
            else:
                print("Failed to fetch category data from API")
        else:
            print("Skipped API fetch. Using common categories only.")
            
    except Exception as e:
        print(f"An error occurred: {str(e)}")