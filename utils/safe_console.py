import sys
from rich.console import Console

class SafeConsole:
    def __init__(self):
        self.console = Console()
    
    def print(self, message):
        """Print message with Unicode characters removed"""
        safe_message = self._remove_unicode(message)
        self.console.print(safe_message)
    
    def _remove_unicode(self, text):
        """Remove or replace Unicode characters"""
        if isinstance(text, str):
            # Replace common Unicode characters with ASCII equivalents
            replacements = {
                '🚀': '[INIT]',
                '✅': '[OK]',
                '❌': '[ERROR]',
                '📄': '[PDF]',
                '📊': '[DATA]',
                '🤖': '[AI]',
                '🔗': '[CHAIN]',
                '📚': '[INDEX]',
                '💾': '[SAVE]',
                '🎯': '[READY]',
                '🎉': '[SUCCESS]',
                '⚠️': '[WARNING]',
                '💥': '[FATAL]',
                '📁': '[FOLDER]',
                '📝': '[EXTRACT]',
                '🔄': '[CONVERT]',
                '🔍': '[SEARCH]',
                '📋': '[SUMMARY]',
                '💰': '[RESULTS]',
                '📈': '[BALANCE]',
                '📉': '[LIABILITIES]',
                '🗄️': '[DATABASE]',
                '📅': '[DATE]',
                '🏦': '[BANK]',
                '📂': '[FILES]',
                '❓': '[QUESTION]',
                '💡': '[ANSWER]',
            }
            
            for unicode_char, ascii_replacement in replacements.items():
                text = text.replace(unicode_char, ascii_replacement)
            
            # Remove any remaining Unicode characters
            text = text.encode('ascii', errors='ignore').decode('ascii')
        
        return text

# Create global instance
safe_console = SafeConsole()