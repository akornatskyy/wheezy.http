import re
import unittest
from datetime import UTC, datetime, timedelta

from wheezy.core.datetime import parse_http_datetime

from wheezy.http.config import bootstrap_http_defaults
from wheezy.http.cookie import HTTPCookie

UTC = UTC


class HTTPCookieTestCase(unittest.TestCase):
    """Test the ``HTTPCookie``."""

    def setUp(self):
        self.options = options = {}
        bootstrap_http_defaults(options)

    def test_header_name(self):
        cookie = HTTPCookie("x", options=self.options)
        assert "Set-Cookie" == cookie.http_set_cookie("UTF-8")[0]

    def test_default_init(self):
        """Check Set-Cookie HTTP header with defaults."""
        cookie = HTTPCookie("x", options=self.options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; path=/" == header

    def test_value(self):
        """Check value option."""
        cookie = HTTPCookie("x", value="1", options=self.options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=1; path=/" == header

    def test_rejects_injection(self):
        for bad in ("a\r\nb", "a\rb", "a\nb", "a;b", "\n", ";", "a; domain=x"):
            with self.subTest(value=bad):
                cookie = HTTPCookie("x", value=bad, options=self.options)
                with self.assertRaises(ValueError):
                    cookie.http_set_cookie("UTF-8")

    def test_accepts_safe_value(self):
        """Characters other than CR, LF and ; are passed through."""
        for ok in ("a b", "a=b", "a,b", "a%0D%0Ab", "é", "0"):
            with self.subTest(value=ok):
                cookie = HTTPCookie("x", value=ok, options=self.options)
                header = cookie.http_set_cookie("UTF-8")[1]
                assert f"x={ok}; path=/" == header

    def test_empty_value(self):
        cookie = HTTPCookie("x", value="", options=self.options)
        assert "x=; path=/" == cookie.http_set_cookie("UTF-8")[1]

    def test_path(self):
        """Check path option."""
        cookie = HTTPCookie("x", path="/welcome", options=self.options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; path=/welcome" == header

    def test_empty_path(self):
        cookie = HTTPCookie("x", path=None, options=self.options)
        assert "x=" == cookie.http_set_cookie("UTF-8")[1]

    def test_expires(self):
        cookie = HTTPCookie(
            "x",
            expires=datetime(2030, 1, 2, 3, 4, 5, tzinfo=UTC),
            options=self.options,
        )
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; expires=Wed, 02 Jan 2030 03:04:05 GMT; path=/" == header

    def test_max_age(self):
        """Check max_age option."""
        cookie = HTTPCookie("x", max_age=100, options=self.options)
        header = cookie.http_set_cookie("UTF-8")[1]
        http_expires = re.match(r"x=; expires=(.*); path=/", header).group(1)
        expires = parse_http_datetime(http_expires).replace(tzinfo=UTC)
        assert expires > datetime.now(UTC) - timedelta(seconds=1)
        assert expires < datetime.now(UTC) + timedelta(seconds=100)

    def test_max_age_overrides_expires(self):
        cookie = HTTPCookie(
            "x",
            expires=datetime(2030, 1, 2, 3, 4, 5, tzinfo=UTC),
            max_age=100,
            options=self.options,
        )
        assert datetime(2030, 1, 1, tzinfo=UTC) > cookie.expires

    def test_domain_from_options(self):
        """Check domain from options."""
        options = self.options
        options["HTTP_COOKIE_DOMAIN"] = ".python.org"
        cookie = HTTPCookie("x", options=options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; domain=.python.org; path=/" == header

    def test_domain(self):
        """Check domain option."""
        cookie = HTTPCookie("x", domain=".python.org", options=self.options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; domain=.python.org; path=/" == header

    def test_samesite_from_options(self):
        """Check samesite from options."""
        options = self.options
        options["HTTP_COOKIE_SAMESITE"] = "strict"
        cookie = HTTPCookie("x", options=options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; path=/; samesite=strict" == header

    def test_samesite(self):
        """Check samesite option."""
        cookie = HTTPCookie("x", samesite="lax", options=self.options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; path=/; samesite=lax" == header

    def test_secure_from_options(self):
        """Check secure from options."""
        options = self.options
        options["HTTP_COOKIE_SECURE"] = True
        cookie = HTTPCookie("x", options=options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; path=/; secure" == header

    def test_secure(self):
        """Check secure option."""
        cookie = HTTPCookie("x", secure=True, options=self.options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; path=/; secure" == header

    def test_httponly_from_options(self):
        """Check httponly from options."""
        options = self.options
        options["HTTP_COOKIE_HTTPONLY"] = True
        cookie = HTTPCookie("x", options=options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; path=/; httponly" == header

    def test_httponly(self):
        """Check httponly option."""
        cookie = HTTPCookie("x", httponly=True, options=self.options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; path=/; httponly" == header

    def test_explicit_overrides_options(self):
        options = self.options
        options["HTTP_COOKIE_DOMAIN"] = ".a.org"
        options["HTTP_COOKIE_SAMESITE"] = "strict"
        options["HTTP_COOKIE_SECURE"] = True
        options["HTTP_COOKIE_HTTPONLY"] = True
        cookie = HTTPCookie(
            "x",
            domain=".b.org",
            samesite="lax",
            secure=False,
            httponly=False,
            options=options,
        )
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; domain=.b.org; path=/; samesite=lax" == header

    def test_all_directives(self):
        cookie = HTTPCookie(
            "x",
            value="1",
            path="/p",
            expires=datetime(2030, 1, 2, 3, 4, 5, tzinfo=UTC),
            domain=".a.org",
            secure=True,
            httponly=True,
            samesite="none",
            options=self.options,
        )
        header = cookie.http_set_cookie("UTF-8")[1]
        assert (
            "x=1; domain=.a.org; expires=Wed, 02 Jan 2030 03:04:05 GMT; "
            "path=/p; samesite=none; secure; httponly" == header
        )

    def test_delete(self):
        """Check delete method."""
        cookie = HTTPCookie.delete("x", options=self.options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; expires=Sat, 01 Jan 2000 00:00:01 GMT; path=/" == header

    def test_delete_by_path(self):
        """Check delete method by passing path."""
        cookie = HTTPCookie.delete("x", path="/a", options=self.options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert "x=; expires=Sat, 01 Jan 2000 00:00:01 GMT; path=/a" == header

    def test_delete_by_domain(self):
        """Check delete method by passing domain."""
        cookie = HTTPCookie.delete(
            "x", domain=".python.org", options=self.options
        )
        header = cookie.http_set_cookie("UTF-8")[1]
        assert (
            "x=; domain=.python.org; "
            "expires=Sat, 01 Jan 2000 00:00:01 GMT; path=/" == header
        )

    def test_delete_by_domain_from_options(self):
        """Check delete method by passing domain."""
        options = self.options
        options["HTTP_COOKIE_DOMAIN"] = ".python.org"
        cookie = HTTPCookie.delete("x", options=options)
        header = cookie.http_set_cookie("UTF-8")[1]
        assert (
            "x=; domain=.python.org; "
            "expires=Sat, 01 Jan 2000 00:00:01 GMT; path=/" == header
        )
