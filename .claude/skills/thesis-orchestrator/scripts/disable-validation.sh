#!/bin/bash
# Disable Validation - Quick Helper Script
#
# This script disables validation and reverts to standard workflow.

set -e

# Colors
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo ""
echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}  Disable Validation${NC}"
echo -e "${BLUE}================================${NC}"
echo ""

# Persist to config file using Python helper.
# NOTE: exporting USE_VALIDATION here would only affect this subshell and
# would be lost when the script exits - the persisted JSON config below is
# the real mechanism (read by validated_executor.should_use_validation()).
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_BIN="$(command -v python3 || command -v python)"
"$PYTHON_BIN" "$SCRIPT_DIR/validation_config.py" --disable > /dev/null

echo -e "${YELLOW}⏭️  Validation DISABLED (persisted)${NC}"
echo ""
echo "Settings (persisted):"
echo "  USE_VALIDATION=false"
echo ""
echo "Configuration saved to:"
echo "  ~/.thesis-orchestrator/validation.json"
echo ""
echo "If USE_VALIDATION is exported in your current shell, also run:"
echo "  unset USE_VALIDATION"
echo ""

echo -e "${BLUE}================================${NC}"
echo "Next Steps:"
echo -e "${BLUE}================================${NC}"
echo ""
echo "Using standard workflow (no validation)"
echo ""
echo "1. Run standard writing:"
echo "   /thesis:run-writing"
echo ""
echo "2. Check status:"
echo "   /thesis:status"
echo ""
echo "3. Re-enable validation:"
echo "   bash $SCRIPT_DIR/enable-validation.sh"
echo ""
echo "Note: You can still manually validate anytime:"
echo "  /thesis:validate-all"
echo "  /thesis:validate-phase 3"
echo ""
