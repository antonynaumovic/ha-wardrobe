# shellcheck shell=bash
# Rebuild the sidebar panel from frontend/, so the committed bundle always matches its source.
if ! command -v npm >/dev/null 2>&1; then
    log_warning "npm not found: the panel bundle in custom_components/wardrobe/frontend/ was not rebuilt"
    return 0
fi
log_header "Building the Wardrobe panel"
# npm writes the inner lock file on install, so an older one means the dependencies changed since.
[[ frontend/node_modules/.package-lock.json -nt frontend/package-lock.json ]] ||
    npm --prefix frontend ci --no-audit --no-fund --silent
npm --prefix frontend run --silent build
log_success "Panel built"
