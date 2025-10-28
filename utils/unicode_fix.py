import sys
import os

def configure_unicode_support():
    """Configure system for Unicode support on Windows"""
    if os.name == 'nt':  # Windows
        try:
            # Set UTF-8 encoding for stdout
            sys.stdout.reconfigure(encoding='utf-8')
        except:
            pass
        
        try:
            # Set console code page to UTF-8
            os.system('chcp 65001 > nul')
        except:
            pass

def safe_print(text):
    """Safely print text by encoding it properly"""
    if isinstance(text, str):
        try:
            # Try to print with UTF-8
            print(text.encode('utf-8', errors='replace').decode('utf-8'))
        except:
            # Fallback: remove non-ASCII characters
            safe_text = text.encode('ascii', errors='ignore').decode('ascii')
            print(safe_text)
    else:
        print(text)

def remove_unicode(text):
    """Remove all Unicode characters from text"""
    if isinstance(text, str):
        return text.encode('ascii', errors='ignore').decode('ascii')
    return text

def clean_data_for_display(data):
    """Clean data for display by removing Unicode characters"""
    if isinstance(data, dict):
        return {k: clean_data_for_display(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [clean_data_for_display(item) for item in data]
    elif isinstance(data, str):
        return remove_unicode(data)
    else:
        return data