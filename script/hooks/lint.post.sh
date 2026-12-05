# shellcheck shell=bash
# Rebuild the sidebar panel from frontend/, so the committed bundle always matches its source.
if ! command -v npm >/dev/null 2>&1; then
    log_warning "npm not found: the panel bundle in custom_components/wardrobe/frontend/ was not rebuilt"
    return 0
fi
log_header "Building the Wardrobe panel"
[[ -d frontend/node_modules ]] || npm --prefix frontend ci --no-audit --no-fund --silent
npm --prefix frontend run --silent build
log_success "Panel built"
