serve:
	@python nginx-serve.py --dir "$(if $(DIR),$(DIR),.)"

serve-local:
	@python nginx-serve.py --dir "$(if $(DIR),$(DIR),.)" --local-only

stop:
	@echo  Stopping services...
	@docker stop cloudflare-tunnel 2>nul || echo.
	@docker stop nginx-file-server 2>nul || echo.
	@echo ✓ Services stopped.

clean:
	@echo  Cleaning up containers...
	@docker rm cloudflare-tunnel 2>nul || echo.
	@docker rm nginx-file-server 2>nul || echo.
	@if exist nginx.conf del nginx.conf
	@echo ✓ Cleanup complete.

status:
	@echo  Container status:
	@docker ps --filter name=nginx-file-server --filter name=cloudflare-tunnel

.PHONY: serve serve-local stop clean status

.PHONY: serve serve-local stop clean status