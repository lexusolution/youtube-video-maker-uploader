# YouTube Video Maker & Multi-Channel Uploader

A comprehensive Python toolkit for creating countdown timer videos and uploading to multiple YouTube brand channels automatically.

## 📂 Project Structure

```
videomaker/
├── README.md                           # This file
├── client_secrets.json                 # Google API credentials (you provide)
├── 
├── 🎬 VIDEO CREATION
│   ├── MakeTimerVideos.py              # Creates countdown timer videos
│   └── testvideo.py                    # Original test/example video creator
├── 
├── 📤 UPLOAD SYSTEM
│   ├── youtubeupload.py                # Multi-channel uploader (MAIN)
│   ├── upload/                         # Videos to upload (auto-created)
│   ├── finished/                       # Successfully uploaded videos
│   ├── thumbnails/                     # Thumbnail images for videos
│   ├── credentials/                    # Channel authentication files
│   ├── channels.json                   # Channel configuration
│   └── upload_config.json              # Default upload settings
├── 
├── 🔍 YOUTUBE API TOOLS
│   ├── youtubecategories.py            # Fetches YouTube categories
│   ├── youtubemychannels.py            # Discovers your channels
│   ├── youtube_categories.json         # Category data (auto-generated)
│   └── my_youtube_channels.json        # Your channels data
└── 
└── 📁 WORKING FILES
    ├── upload_log.json                 # Daily upload tracking
    ├── *_config.json                   # Per-video configurations
    └── *.mp4                          # Video files
```

## 🚀 Quick Start Guide

### 1. Install Dependencies
```bash
pip install moviepy google-auth google-auth-oauthlib google-api-python-client pillow
```

### 2. Set Up Google API Credentials
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable YouTube Data API v3
4. Create OAuth 2.0 credentials
5. Download and save as `client_secrets.json`

### 3. Create Countdown Videos
```bash
python MakeTimerVideos.py
```
Creates: `countdown_timer_60s.mp4`, `countdown_timer_90s.mp4`, etc.

### 4. Upload to Multiple Channels
```bash
python youtubeupload.py
```
Interactive menu for managing brand channels and uploads.

## 📋 Detailed File Descriptions

### 🎬 Video Creation Files

#### `MakeTimerVideos.py`
**Purpose**: Creates professional countdown timer videos
**What it does**:
- Creates black background with white countdown numbers
- Adds "LIKE SUBSCRIBE SHARE" message
- Bell icon notification
- Exports as MP4 files

**Usage**: 
```bash
python MakeTimerVideos.py
```

**Output**: `countdown_timer_[duration]s.mp4`

#### `testvideo.py`
**Purpose**: Original video creation and upload test
**What it does**:
- Basic video creation with text clips
- Simple YouTube upload functionality
- Includes authentication setup

---

### 📤 Upload System Files

#### `youtubeupload.py` ⭐ **MAIN FILE**
**Purpose**: Multi-brand-channel YouTube uploader
**Key Features**:
- **Multi-Channel Support**: Upload to different brand channels
- **Separate Authentication**: Each channel has own credentials
- **Daily Limits**: 10 videos per day tracking
- **Thumbnail Support**: Auto-detects and uploads thumbnails
- **Playlist Management**: Auto-add to playlists
- **Configuration System**: Per-video and global settings

**Interactive Menu**:
1. **Channel Management**: Add, list, select, authenticate channels
2. **Upload Operations**: Upload videos, check quota
3. **Configuration**: Create configs, view folders

**File Organization**:
- `upload/` - Place videos here for uploading
- `finished/` - Successfully uploaded videos moved here
- `thumbnails/` - Thumbnail images (auto-matched by filename)
- `credentials/` - Separate auth files per channel

---

### 🔍 YouTube API Tools

#### `youtubecategories.py`
**Purpose**: Fetches all YouTube video categories
**What it does**:
- Gets complete list of YouTube categories with IDs
- Multi-region support (US, GB, CA, etc.)
- Creates reference files for category selection

**Usage**:
```bash
python youtubecategories.py
```

**Output**: `youtube_categories.json`, `youtube_categories_summary.txt`

#### `youtubemychannels.py`
**Purpose**: Discovers all your YouTube channels
**What it does**:
- Finds personal and brand channels
- Multiple discovery methods (uploads, playlists, activities)
- Exports channel IDs and statistics

**Usage**:
```bash
python youtubemychannels.py
```

**Output**: `my_youtube_channels.json`, `my_youtube_channels_summary.txt`

---

## 🔧 Configuration System

### Global Configuration (`upload_config.json`)
Default settings for all uploads:
```json
{
  "title": "{filename}",
  "description": "Video uploaded automatically\\n\\n🔔 Like and Subscribe!",
  "tags": ["video", "content"],
  "privacy_status": "private",
  "category_id": "22"
}
```

### Per-Video Configuration (`videoname_config.json`)
Override settings for specific videos:
```json
{
  "title": "My Custom Title",
  "description": "Custom description for this video",
  "tags": ["custom", "tags"],
  "privacy_status": "public",
  "playlist_id": "PLyourplaylistid"
}
```

### Channel Configuration (`channels.json`)
Manages your brand channels:
```json
{
  "channels": [
    {
      "name": "MyTimesAndSounds",
      "id": "UCchannelid123",
      "description": "Music and sounds channel",
      "authenticated": true
    }
  ],
  "default_channel": "MyTimesAndSounds"
}
```

## 🎯 Common Use Cases

### Scenario 1: Upload Same Video to Multiple Channels
1. Place video in `upload/` folder
2. Run `python youtubeupload.py`
3. Select first channel → Upload
4. Select second channel → Upload
5. Repeat for all channels

### Scenario 2: Different Content Per Channel
1. Create channel-specific configs:
   - `health_video_config.json` (for Health Motivation channel)
   - `tech_video_config.json` (for Learning Technology channel)
2. Select appropriate channel
3. Upload with automatic config matching

### Scenario 3: Batch Upload with Thumbnails
1. Place videos in `upload/`: `video1.mp4`, `video2.mp4`
2. Place thumbnails in `thumbnails/`: `video1.jpg`, `video2.jpg`
3. Select channel and upload - thumbnails auto-matched

## ⚡ Advanced Features

### Daily Upload Limits
- Automatically tracks 10 videos per day limit
- Prevents API quota exceeded errors
- Shows remaining uploads

### Thumbnail Management
- **Auto-Detection**: Matches `video.mp4` with `video.jpg`
- **Validation**: Checks size requirements (640x360 to 1280x720)
- **Fallback**: Uses `default.jpg` if specific thumbnail missing

### Playlist Integration
- Auto-adds videos to specified playlists
- Per-channel playlist configuration
- Bulk playlist management

### Error Handling
- **Authentication Failures**: Clear instructions for re-auth
- **Upload Failures**: Detailed error messages
- **File Issues**: Missing files, invalid formats handled

## 🔐 Authentication System

### How It Works
1. **First Time**: Browser opens for Google OAuth
2. **Channel Selection**: Choose correct brand channel
3. **Credential Storage**: Saves to `credentials/youtube_token_ChannelName.pickle`
4. **Future Uploads**: Uses saved credentials automatically

### Brand Channel Authentication
**IMPORTANT**: When authenticating, YouTube will show channel selector:
- ✅ **Correct**: Select your brand channel (e.g., "Health Motivation")
- ❌ **Wrong**: Don't select your personal account

### Troubleshooting Authentication
- **Repeated Login Prompts**: Delete credential file and re-authenticate
- **Wrong Channel Selected**: Use menu option 4 to re-authenticate
- **Expired Credentials**: Script auto-refreshes when possible

## 📊 Upload Workflow

```
1. Video Creation
   MakeTimerVideos.py → Creates videos

2. File Placement
   Videos → upload/ folder
   Thumbnails → thumbnails/ folder (optional)
   Configs → per-video configs (optional)

3. Channel Setup
   youtubeupload.py → Add & authenticate channels

4. Upload Process
   Select channel → Upload videos → Move to finished/

5. Tracking
   upload_log.json tracks daily quotas
   Upload history maintained
```

## 🛠️ Maintenance

### Daily Operations
- Check `upload/` folder for new videos
- Monitor daily upload quotas
- Verify successful uploads in `finished/` folder

### Periodic Tasks
- **Monthly**: Review and update channel descriptions
- **Quarterly**: Check and refresh authentication credentials
- **As Needed**: Update category IDs and playlist IDs

### File Cleanup
- `finished/` folder: Archive old videos periodically
- `credentials/` folder: Keep secure, backup regularly
- Log files: Clear old entries to prevent file size growth

## 🚨 Important Notes

### Security
- **Never share `client_secrets.json`** - Contains your API keys
- **Backup `credentials/` folder** - Contains authentication data
- **Keep `channels.json` secure** - Contains channel configuration

### Limitations
- **10 videos per day** per Google account (not per channel)
- **File size limits**: YouTube's standard limits apply
- **API quotas**: YouTube Data API daily limits

### Best Practices
- **Test uploads** with private videos first
- **Use descriptive filenames** for better organization
- **Regular backups** of configuration files
- **Monitor upload success** through YouTube Studio

---

## 📞 Support

### Common Issues
1. **"Authentication required"** → Run authentication for specific channel
2. **"Channel not found"** → Add channel to configuration first
3. **"Daily quota exceeded"** → Wait until next day or use different account

### File Issues
1. **"Video file not found"** → Check file is in `upload/` folder
2. **"Invalid thumbnail"** → Ensure thumbnail meets size requirements
3. **"Permission denied"** → Check file permissions and folder access

---

*This toolkit provides everything needed for professional YouTube video creation and multi-channel management. Each file serves a specific purpose in the automated video production and upload pipeline.*