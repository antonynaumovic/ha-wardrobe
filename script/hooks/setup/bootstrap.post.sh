# shellcheck shell=bash
# Install the sidebar panel's build tools, which script/lint uses to rebuild the bundle.
if command -v npm >/dev/null 2>&1; then
    log_header "Installing the Wardrobe panel's build tools"
    npm --prefix frontend ci --no-audit --no-fund --silent
    log_success "Panel build tools installed"
else
    log_warning "npm not found: the Wardrobe panel cannot be rebuilt until Node.js is installed"
fi
