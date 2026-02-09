# Configuration for file upload system

# Z Drive path for uploaded output files
Z_DRIVE_PATH = "Z:\\"

# Supported file extensions by round type
ROUND_FILE_EXTENSIONS = {
    'image': ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'],
    'web_design': ['.html', '.htm', '.xhtml'],
    'video': ['.mp4', '.mkv', '.avi', '.mov', '.webm', '.flv']
}

# Get file extension priority (first match wins)
def get_extension_priority(round_type):
    """Returns extensions in priority order for a given round type"""
    return ROUND_FILE_EXTENSIONS.get(round_type, [])
