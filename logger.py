"""
Logging setup for Air Quality Project
"""

import logging
import logging.handlers
from config import LOG_DIR, LOG_LEVEL

def setup_logger(name):
    """Setup logger with file and console handlers"""
    
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL))
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, LOG_LEVEL))
    
    # File handler (rotating) - force UTF-8
    file_handler = logging.handlers.RotatingFileHandler(
        f"{LOG_DIR}{name}.log",
        maxBytes=5*1024*1024,  # 5MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(getattr(logging, LOG_LEVEL))
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Safe console handler for Windows
    import sys
    
    class SafeStreamHandler(logging.StreamHandler):
        def emit(self, record):
            try:
                msg = self.format(record)
                stream = self.stream
                # Try to write with replacement for unencodable characters
                stream.write(msg + self.terminator)
                self.flush()
            except (UnicodeError, UnicodeEncodeError):
                # Fallback: encode manually and replace errors, then write
                try:
                    stream = self.stream
                    if hasattr(stream, 'buffer'):
                        # Write bytes directly if possible (utf-8)
                        msg_bytes = (msg + self.terminator).encode('utf-8')
                        stream.buffer.write(msg_bytes)
                        self.flush()
                    else:
                        # Last resort: strip non-ascii or replace
                        msg_safe = msg.encode('ascii', 'replace').decode('ascii')
                        stream.write(msg_safe + self.terminator)
                        self.flush()
                except Exception:
                    self.handleError(record)

    # Use safe handler for console
    if sys.platform == 'win32':
        console_handler = SafeStreamHandler(sys.stdout)
    else:
        console_handler = logging.StreamHandler(sys.stdout)
        
    console_handler.setLevel(getattr(logging, LOG_LEVEL))
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    # Add handlers
    if not logger.handlers:
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
    
    return logger
