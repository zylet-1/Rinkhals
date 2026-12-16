. /useremain/rinkhals/.current/tools.sh

# Rinkhals Custom has no daemon: it only carries the settings shown in
# Manage apps (screen background). The LVGL UI reads
# 66-rinkhals-custom.config at startup, and the unlocked G-code commands
# live in printer.rinkhals.cfg.

status() {
    report_status $APP_STATUS_STARTED
}

start() {
    BACKGROUND=$(get_app_property 66-rinkhals-custom background)
    log "Rinkhals Custom background: ${BACKGROUND:-custom-navy}"
}

stop() {
    :
}

version() {
    echo "1.0"
}

case "$1" in
    status)
        status
        ;;
    start)
        start
        ;;
    stop)
        stop
        ;;
    version)
        version
        ;;
    *)
        echo "Usage: $0 {status|start|stop|version}" >&2
        exit 1
        ;;
esac
