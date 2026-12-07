# shellcheck shell=bash
# Fail when the committed panel bundle is not what frontend/ builds to: someone changed the source and did not rebuild.
log_header "Checking the Wardrobe panel bundle"
if ! command -v npm >/dev/null 2>&1; then
    log_error "npm not found: cannot check the panel bundle"
    return 1
fi
# npm writes the inner lock file on install, so an older one means the dependencies changed since.
[[ frontend/node_modules/.package-lock.json -nt frontend/package-lock.json ]] ||
    npm --prefix frontend ci --no-audit --no-fund --silent
npm --prefix frontend run --silent check
panel_check_dir="$(mktemp -d)"
node frontend/build.mjs --outfile "$panel_check_dir/wardrobe-panel.js"
if ! cmp -s "$panel_check_dir/wardrobe-panel.js" custom_components/wardrobe/frontend/wardrobe-panel.js; then
    rm -rf "$panel_check_dir"
    log_error "custom_components/wardrobe/frontend/wardrobe-panel.js is out of date: run script/lint and commit the result"
    return 1
fi
rm -rf "$panel_check_dir"
log_success "Panel bundle matches its source"
