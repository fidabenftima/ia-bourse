import logging
from rich.logging import RichHandler
from pathlib import Path

def get_logger(name: str) -> logging.Logger:
    """Configure et retourne un logger"""
    
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        
        # Handler console avec Rich
        console_handler = RichHandler(
            rich_tracebacks=True,
            markup=True
        )
        console_handler.setLevel(logging.INFO)
        
        # Handler fichier
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        file_handler = logging.FileHandler(
            log_dir / "agent.log",
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        
        # Format
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
    
    return logger