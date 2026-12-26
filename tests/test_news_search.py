"""Unit tests for Google News RSS search and HTML cleanup."""

import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

import requests

from tools.news_search import clean_html, search_news


def make_rss_feed(*items: str) -> bytes:
    """Build a minimal RSS feed from item XML fragments."""
    item_xml = "".join(f"<item>{item}</item>" for item in items)
    return f"<rss><channel>{item_xml}</channel></rss>".encode()


class CleanHtmlTests(unittest.TestCase):
    def test_removes_markup_and_trims_whitespace(self) -> None:
        self.assertEqual(clean_html("  <b>Market</b> news <i>today</i>  "), "Market news today")

    def test_preserves_html_entities(self) -> None:
        self.assertEqual(clean_html("<p>AT&amp;T &amp; Co.</p>"), "AT&amp;T &amp; Co.")

    def test_handles_empty_and_none_values(self) -> None:
        self.assertEqual(clean_html(""), "")
        self.assertEqual(clean_html(None), "")

    def test_removes_tags_with_attributes(self) -> None:
        self.assertEqual(
            clean_html('<a href="https://example.test" class="headline">News</a>'),
            "News",
        )


class SearchNewsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.get_patcher = patch("tools.news_search.requests.get")
        self.mock_get = self.get_patcher.start()
        self.addCleanup(self.get_patcher.stop)

    def set_response(self, content: bytes, status_code: int = 200) -> None:
        response = self.mock_get.return_value
        response.content = content
        response.status_code = status_code

    def test_returns_articles_and_passes_query_parameters(self) -> None:
        self.set_response(
            make_rss_feed(
                "<title>Company &amp; market</title><description><![CDATA[<b>Strong</b> outlook]]></description>",
                "<title>Second headline</title><description>More news</description>",
            )
        )

        articles = search_news("Example Corp")

        self.assertEqual(
            articles,
            [
                {"title": "Company & market", "description": "Strong outlook"},
                {"title": "Second headline", "description": "More news"},
            ],
        )
        self.mock_get.assert_called_once_with(
            "https://news.google.com/rss/search",
            params={"q": "Example Corp", "hl": "en-US", "gl": "US", "ceid": "US:en"},
        )

    def test_empty_feed_returns_empty_list(self) -> None:
        self.set_response(b"<rss><channel /></rss>")

        self.assertEqual(search_news("Example Corp"), [])

    def test_limits_results_to_first_five_items(self) -> None:
        items = tuple(
            f"<title>Headline {number}</title><description>Description {number}</description>"
            for number in range(1, 8)
        )
        self.set_response(make_rss_feed(*items))

        articles = search_news("Example Corp")

        self.assertEqual(len(articles), 5)
        self.assertEqual(articles[0]["title"], "Headline 1")
        self.assertEqual(articles[-1]["title"], "Headline 5")

    def test_missing_title_element_raises_attribute_error(self) -> None:
        self.set_response(make_rss_feed("<description>A description</description>"))

        with self.assertRaises(AttributeError):
            search_news("Example Corp")

    def test_missing_description_element_raises_attribute_error(self) -> None:
        self.set_response(make_rss_feed("<title>A headline</title>"))

        with self.assertRaises(AttributeError):
            search_news("Example Corp")

    def test_empty_title_and_description_elements_become_empty_strings(self) -> None:
        self.set_response(make_rss_feed("<title /><description />"))

        self.assertEqual(
            search_news("Example Corp"),
            [{"title": "", "description": ""}],
        )

    def test_malformed_xml_raises_parse_error(self) -> None:
        self.set_response(b"<rss><channel><item>")

        with self.assertRaises(ET.ParseError):
            search_news("Example Corp")

    @unittest.expectedFailure
    def test_http_error_status_should_raise_http_error(self) -> None:
        """Expose that the current implementation does not check HTTP status."""
        self.set_response(
            make_rss_feed("<title>Unexpected body</title><description>Server error</description>"),
            status_code=500,
        )

        with self.assertRaises(requests.HTTPError):
            search_news("Example Corp")

    def test_request_exception_is_propagated(self) -> None:
        self.mock_get.side_effect = requests.ConnectionError("network unavailable")

        with self.assertRaises(requests.ConnectionError):
            search_news("Example Corp")


if __name__ == "__main__":
    unittest.main()
