from datetime import UTC, datetime
from time import time

from wheezy.core.datetime import format_http_datetime


class HTTPCookie:
    """HTTP Cookie
    http://www.ietf.org/rfc/rfc2109.txt

    ``domain``, ``secure`` and ``httponly`` are
    taken from ``config`` if not set.
    """

    __slots__ = (
        "domain",
        "expires",
        "httponly",
        "name",
        "path",
        "samesite",
        "secure",
        "value",
    )

    def __init__(
        self,
        name,
        value=None,
        path="/",
        expires=None,
        max_age=None,
        domain=None,
        secure=None,
        httponly=None,
        samesite=None,
        options=None,
    ):
        self.name = name
        self.value = value
        self.path = path
        if max_age is None:
            self.expires = expires
        else:
            self.expires = datetime.fromtimestamp(time() + max_age, UTC)
        if domain is None:
            self.domain = options["HTTP_COOKIE_DOMAIN"]
        else:
            self.domain = domain
        if samesite is None:
            self.samesite = options["HTTP_COOKIE_SAMESITE"]
        else:
            self.samesite = samesite
        if secure is None:
            self.secure = options["HTTP_COOKIE_SECURE"]
        else:
            self.secure = secure
        if httponly is None:
            self.httponly = options["HTTP_COOKIE_HTTPONLY"]
        else:
            self.httponly = httponly

    @classmethod
    def delete(cls, name, path="/", domain=None, options=None):
        """Returns a cookie to be deleted by browser."""
        return cls(
            name,
            expires="Sat, 01 Jan 2000 00:00:01 GMT",
            path=path,
            domain=domain,
            options=options,
        )

    def http_set_cookie(self, encoding):
        """Returns Set-Cookie response header."""
        directives = []
        append = directives.append
        append(self.name + "=")
        value = self.value
        if value:
            if "\r" in value or "\n" in value or ";" in value:
                raise ValueError("invalid character in cookie")
            append(value)
        if self.domain:
            append("; domain=" + self.domain)
        if self.expires:
            append("; expires=" + format_http_datetime(self.expires))
        if self.path:
            append("; path=" + self.path)
        if self.samesite:
            append("; samesite=" + self.samesite)
        if self.secure:
            append("; secure")
        if self.httponly:
            append("; httponly")
        return ("Set-Cookie", "".join(directives))
