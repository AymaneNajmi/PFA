import threading

_local = threading.local()


def set_suspicious(flag: bool, reason: str = None):
    _local.suspicious = flag
    _local.suspicious_reason = reason


def is_suspicious():
    return getattr(_local, 'suspicious', False)


def get_reason():
    return getattr(_local, 'suspicious_reason', None)


def set_request_info(ip=None, path=None):
    _local.ip = ip
    _local.path = path


def get_request_info():
    return {
        'ip': getattr(_local, 'ip', None),
        'path': getattr(_local, 'path', None),
        'suspicious': getattr(_local, 'suspicious', False),
        'reason': getattr(_local, 'suspicious_reason', None),
    }
