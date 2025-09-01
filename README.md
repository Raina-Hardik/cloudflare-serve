# Cloudflare Serve

A simple tool to serve a directory using nginx in a Docker container, with optional Cloudflare tunnel for public access.

## Features

- Serve any directory with nginx
- Directory listing enabled
- Optional public access via Cloudflare tunnel
- Docker-based, no installation required
- Cross-platform support

## Prerequisites

- Docker installed and running
- Python 3.6+

## Installation

Clone this repository:

```bash
git clone <repository-url>
cd cloudflare-serve
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Serve locally only

```bash
python nginx-serve.py --dir /path/to/directory --local-only
```

Or using Makefile:

```bash
make serve-local DIR=/path/to/directory
```

### Serve with public access

```bash
python nginx-serve.py --dir /path/to/directory
```

Or using Makefile:

```bash
make serve DIR=/path/to/directory
```

The server will be available at `http://localhost:8080` locally, and a public URL will be provided via Cloudflare tunnel.

## Makefile Commands

- `make serve DIR=/path/to/dir` - Serve directory with public access
- `make serve-local DIR=/path/to/dir` - Serve directory locally only
- `make stop` - Stop running containers
- `make clean` - Stop and remove containers, clean up config files
- `make status` - Show status of running containers

## Stopping the Server

Press `Ctrl+C` in the terminal, or use:

```bash
make stop
```

## Configuration

The nginx configuration is automatically generated. You can modify `nginx.conf` after generation if needed.

### Cloudflare Tunnel Auth Token

For easier authentication with Cloudflare tunnel, you can set an auth token:

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Get your Cloudflare tunnel token from [Cloudflare Dashboard](https://dash.cloudflare.com/profile/api-tokens)

3. Add the token to `.env`:
   ```
   AUTHTOKEN=your_token_here
   ```

If no token is provided, the tunnel will still work but may require manual authentication.

## Security Note

When using the Cloudflare tunnel, the directory will be publicly accessible. Ensure you only serve directories that are safe to share publicly.
