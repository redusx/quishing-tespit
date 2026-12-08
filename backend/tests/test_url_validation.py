import pytest

from app.url_validation import validate_url


@pytest.mark.parametrize(
    "url",
    [
        "https://ornek.com.tr/giris",
        "http://192.168.1.10/login",
        "https://xn--trkiye-3ya.com/",
        "https://ornek.com:8443/a?b=c#d",
    ],
)
def test_gecerli_adresler(url):
    assert validate_url(url) == url


@pytest.mark.parametrize(
    "url, message",
    [
        ("", "boş"),
        ("javascript:alert(1)", "http"),
        ("ftp://ornek.com", "http"),
        ("https://ornek .com", "boşluk"),
        ("https://ornek.com/\u200bgiris", "görünmez"),
        ("https://localhost/x", "alan adı"),
        ("https://", "alan adı"),
        ("https://ornek.com:99999/", "ayrıştırılamadı"),
        ("https://" + "a" * 2050 + ".com", "2048"),
    ],
)
def test_gecersiz_adresler(url, message):
    with pytest.raises(ValueError, match=message):
        validate_url(url)
