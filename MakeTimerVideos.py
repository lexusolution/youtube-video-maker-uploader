from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip, ColorClip, ImageClip
from moviepy.config import change_settings
import os

# ImageMagick configuration
IMAGEMAGICK_BINARY = r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"
change_settings({"IMAGEMAGICK_BINARY": IMAGEMAGICK_BINARY})

def format_time(seconds):
    """Convert seconds to MM:SS format"""
    minutes = seconds // 60
    remaining_seconds = seconds % 60
    return f"{minutes:02d}:{remaining_seconds:02d}"

def create_countdown_video(duration=30, size=(1920, 1080)):
    """Create a digital style countdown video"""
    
    # Create black background
    background = ColorClip(size, color=(0, 0, 0), duration=duration)
    
    # Create labels for Minutes and Seconds
    # minutes_label = TextClip("Minutes", fontsize=75, color='white', font='Arial-Bold')
    # minutes_label = minutes_label.set_position((size[0]//2 - 350, 150))
    # minutes_label = minutes_label.set_duration(duration)
    
    # seconds_label = TextClip("Seconds", fontsize=75, color='white', font='Arial-Bold')
    # seconds_label = seconds_label.set_position((size[0]//2 + 200, 150))
    # seconds_label = seconds_label.set_duration(duration)
    
    # Create notification bell icon
    bell = TextClip("🔔", fontsize=60, color='yellow', font='Arial')
    bell = bell.set_position((size[0] - 100, 40))
    bell = bell.set_duration(duration)
    
    # Create social message with higher position
    social_msg = TextClip("LIKE     SUBSCRIBE     SHARE", 
                         fontsize=100, 
                         color='white',
                         font='Arial-Bold',
                         kerning=4)
    # Move message higher up, about 200px from bottom
    social_msg = social_msg.set_position(('center', size[1] - 300))
    social_msg = social_msg.set_duration(duration)
    
    clips = [background, bell, social_msg]
    
    # Create countdown clips with adjusted size
    for i in range(duration, -1, -1):
        time_str = format_time(i)
        timer = TextClip(time_str, 
                        fontsize=500,  # Reduced font size
                        color='white',
                        font='Arial-Bold',
                        kerning=15)  # Adjusted spacing
        
        # Calculate size and position to center
        timer_w, timer_h = timer.size
        x_pos = (size[0] - timer_w) // 2
        y_pos = (size[1] - timer_h) // 2
        
        timer = timer.set_position((x_pos, y_pos))
        timer = timer.set_start(duration - i)
        timer = timer.set_duration(1)
        clips.append(timer)
    
    final_video = CompositeVideoClip(clips)
    output_path = f"countdown_timer_{duration}s.mp4"
    final_video.write_videofile(output_path, 
                              fps=30,
                              codec='libx264',
                              audio=False)
    
    return output_path

if __name__ == "__main__":
    try:
        print("Creating countdown video...")
        video_path = create_countdown_video(duration=60)  # 1 seconds for testing
        video_path = create_countdown_video(duration=90)  # 1 seconds for testing
        video_path = create_countdown_video(duration=120)  # 1 seconds for testing        
        video_path = create_countdown_video(duration=180)  # 1 seconds for testing
        print(f"Video created successfully at: {video_path}")
    except Exception as e:
        print(f"An error occurred: {str(e)}")