import logging
from django.http import HttpResponseBadRequest
# utils_security lives in the 'conteneurs' app
from conteneurs.utils_security import contains_sqli, sanitize_str
from .security_context import set_suspicious, set_request_info

logger = logging.getLogger(__name__)


class SQLInjectionProtectMiddleware:
    """Heuristic middleware to reject suspicious inputs and log them.

    This is defence-in-depth; keep using ORM and serializers. Middleware helps
    catch noisy automated attacks early.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def _check_dict(self, d, source=""):
        for k, v in d.items():
            try:
                if isinstance(v, (list, tuple)):
                    vals = v
                else:
                    vals = [v]
                for item in vals:
                    s = str(item)
                    s = sanitize_str(s)
                    if contains_sqli(s):
                        logger.warning("Suspicious input detected in %s: %s=%s", source, k, s)
                        return True
            except Exception:
                continue
        return False

    def __call__(self, request):
        ip = request.META.get('REMOTE_ADDR')
        set_request_info(ip=ip, path=request.path)

        if self._check_dict(request.GET, 'GET'):
            set_suspicious(True, 'sqli_in_get')
            return HttpResponseBadRequest("Input rejected: suspicious content")
        if self._check_dict(request.POST, 'POST'):
            set_suspicious(True, 'sqli_in_post')
            return HttpResponseBadRequest("Input rejected: suspicious content")
        if contains_sqli(sanitize_str(request.path)):
            logger.warning("Suspicious path: %s", request.path)
            set_suspicious(True, 'sqli_in_path')
            return HttpResponseBadRequest("Bad request path")
        return self.get_response(request)
