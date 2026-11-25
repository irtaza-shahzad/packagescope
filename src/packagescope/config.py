"""Constants (image, network, timeouts) and repository-root discovery."""

SANDBOX_IMAGE = "packagescope-sandbox:latest"
SANDBOX_NETWORK = "packagescope-net"
CONTAINER_PREFIX = "packagescope-"

DEFAULT_INSTALL_TIMEOUT_S = 90
DEFAULT_USE_TIMEOUT_S = 30
WATCHDOG_MARGIN_S = 60

DEFAULT_RUNS_DIR = "runs"
DEFAULT_FORMATS = "json,md,html"
DEFAULT_PHASES = "install,use"
