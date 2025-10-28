import sys
import os

def fix_unicode_encoding():
    """Corrige les problèmes d'encodage Unicode sur Windows"""
    if sys.platform == "win32":
        # Forcer l'encodage UTF-8 sur Windows
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
        if hasattr(sys.stderr, 'reconfigure'):
            sys.stderr.reconfigure(encoding='utf-8')
        
        # Définir les variables d'environnement
        os.environ["PYTHONIOENCODING"] = "utf-8"

# Appeler au démarrage
fix_unicode_encoding()
