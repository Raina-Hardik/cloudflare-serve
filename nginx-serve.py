#!/usr/bin/env python3
import sys
import os
import subprocess
import time
import argparse
from pathlib import Path
import logging
from dotenv import load_dotenv # type: ignore

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def check_docker() -> None:
    """Check if Docker is installed and running.
    
    Raises:
        SystemExit: If Docker is not available
    """
    try:
        result = subprocess.run(['docker', '--version'], capture_output=True, text=True, check=True)
        logger.debug(f"Docker version: {result.stdout.strip()}")
    except (subprocess.CalledProcessError, FileNotFoundError):
        logger.error("Docker is not installed or not available")
        sys.exit(1)
    
    try:
        result = subprocess.run(['docker', 'info'], capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError:
        logger.error("Docker daemon is not running")
        sys.exit(1)

def create_nginx_config() -> None:
    """Create nginx configuration file with directory listing enabled."""
    nginx_conf = """server {
    listen 80;
    server_name localhost;
    
    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    location / {
        root /usr/share/nginx/html;
        autoindex on;
        autoindex_exact_size off;
        autoindex_localtime on;
        charset utf-8;
        
        # Cache control for directory listings
        add_header Cache-Control "no-cache, no-store, must-revalidate";
        add_header Pragma "no-cache";
        add_header Expires "0";
        
        # Hide nginx version
        server_tokens off;
    }
}"""
    
    Path('nginx.conf').write_text(nginx_conf)
    logger.info("Created nginx configuration with directory listing enabled")

def start_nginx(dir_path: str) -> subprocess.Popen[bytes]:
    """Start nginx container with the specified directory.
    
    Args:
        dir_path: Path to the directory to serve
        
    Returns:
        The subprocess.Popen object for the nginx process
        
    Raises:
        SystemExit: If the directory does not exist
    """
    abs_path = Path(dir_path).resolve()
    
    if not abs_path.exists():
        logger.error(f"Directory {abs_path} does not exist")
        sys.exit(1)
    
    if not abs_path.is_dir():
        logger.error(f"{abs_path} is not a directory")
        sys.exit(1)
    
    logger.info(f"Starting nginx server for directory: {abs_path}")
    
    nginx_conf_path = Path('nginx.conf')
    if not nginx_conf_path.exists():
        create_nginx_config()
    
    # Start nginx container
    cmd = [
        'docker', 'run', '--rm', '-p', '8080:80',
        '-v', f'{abs_path}:/usr/share/nginx/html:ro',
        '-v', f'{Path.cwd()}/nginx.conf:/etc/nginx/conf.d/default.conf:ro',
        '--name', 'nginx-file-server',
        'nginx:alpine'
    ]
    
    try:
        return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except FileNotFoundError:
        logger.error("Docker is not installed or not in PATH")
        sys.exit(1)

def start_cloudflare_tunnel(authtoken: str = '') -> None:
    """Start Cloudflare tunnel.
    
    This will create a public URL accessible from anywhere on the internet.
    
    Args:
        authtoken: Cloudflare tunnel authtoken (optional)
    """
    logger.info("Starting Cloudflare tunnel...")
    logger.info("This will create a public URL accessible from anywhere on the internet.")
    
    cmd = [
        'docker', 'run', '--rm', '--network', 'host',
        '--name', 'cloudflare-tunnel',
        'cloudflare/cloudflared:latest',
        'tunnel', '--url', 'http://localhost:8080'
    ]
    
    if authtoken:
        cmd.extend(['--authtoken', authtoken])
    
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to start Cloudflare tunnel: {e}")
        sys.exit(1)
    except FileNotFoundError:
        logger.error("Docker is not installed or not in PATH")
        sys.exit(1)

def main() -> None:
    """Main entry point for the nginx file server."""
    parser = argparse.ArgumentParser(description='Serve directory with nginx and optional Cloudflare tunnel')
    parser.add_argument('--dir', default='.', help='Directory to serve (default: current directory)')
    parser.add_argument('--local-only', action='store_true', help='Serve locally only (no Cloudflare tunnel)')
    
    args = parser.parse_args()
    
    # Load environment variables from .env file
    load_dotenv()
    authtoken = os.getenv('AUTHTOKEN', '')
    
    # Check Docker availability
    check_docker()
    
    try:
        # Start nginx
        nginx_proc = start_nginx(args.dir)
        
        if args.local_only:
            logger.info(f"Serving {Path(args.dir).resolve()} on http://localhost:8080 (local only)")
            logger.info("Directory listing is enabled - you can browse files and folders")
            logger.info("Press Ctrl+C to stop the server")
            try:
                nginx_proc.wait()
            except KeyboardInterrupt:
                logger.info("Stopping server...")
                nginx_proc.terminate()
                nginx_proc.wait()
        else:
            # Wait a moment for nginx to start
            time.sleep(3)
            
            # Start Cloudflare tunnel (this will block)
            start_cloudflare_tunnel(authtoken)
    except Exception as e:
        logger.error(f"An error occurred: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
