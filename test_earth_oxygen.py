import os
import re
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


def test_earth_oxygen_percentage_present():
    headless = os.getenv("HEADLESS", "1") != "0"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless, slow_mo=200)
        context = browser.new_context(locale="ru-RU")
        page = context.new_page()

        page.goto("https://ru.wikipedia.org/")
        page.wait_for_timeout(500)
        page.locator('input[name="search"]').fill("Земля")
        try:
            page.wait_for_selector(".suggestions-results a", timeout=5000)
            page.locator('.suggestions-results a:has-text("Земля")').first.click()
        except PlaywrightTimeoutError:
            page.keyboard.press("Enter")
        page.wait_for_url("**/wiki/%D0%97%D0%B5%D0%BC%D0%BB%D1%8F*")
        page.wait_for_timeout(500)
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_selector("h1#firstHeading")
        page.wait_for_timeout(300)
        assert "Земля" in page.inner_text("h1#firstHeading")

        section_headline = page.locator('span.mw-headline:has-text("Химический состав атмосферы")')
        toc_link = page.locator('#toc a:has-text("Химический состав атмосферы")')
        if toc_link.count() > 0:
            toc_link.first.click()
        else:
            section_headline.wait_for(state="visible")
            section_headline.scroll_into_view_if_needed()
        page.wait_for_timeout(800)

        content_text = page.inner_text("#mw-content-text")
        assert re.search(r"20(?:\.|,)95\s*(?:%|\u00A0%|\u202F%)\s*кислорода", content_text), "Ожидалась фраза '20,95 % кислорода' в тексте статьи"

        highlighted = page.evaluate(
            """
            (() => {
              const container = document.querySelector('#mw-content-text');
              if (!container) return false;

              const re = /20(?:[\.,])95[\s\u00A0\u202F]*%[\s\u00A0\u202F]*кислорода/i;

              const walker = document.createTreeWalker(container, NodeFilter.SHOW_TEXT, {
                acceptNode(node) {
                  return node.nodeValue && re.test(node.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP;
                }
              });

              // First try: exact match within a single text node
              let node = walker.nextNode();
              if (node) {
                const m = node.nodeValue.match(re);
                if (m) {
                  const range = document.createRange();
                  const start = node.nodeValue.indexOf(m[0]);
                  range.setStart(node, start);
                  range.setEnd(node, start + m[0].length);
                  const mark = document.createElement('mark');
                  mark.style.background = 'yellow';
                  mark.style.color = 'inherit';
                  mark.style.padding = '0 2px';
                  range.surroundContents(mark);
                  return true;
                }
              }

              // Fallback: search in concatenated text and highlight via Range across nodes
              const text = container.textContent || '';
              const match = text.match(re);
              if (!match) return false;
              const target = match[0];
              const startOffsetInAll = text.indexOf(target);
              const endOffsetInAll = startOffsetInAll + target.length;

              let startNode = null, endNode = null, acc = 0;
              const treeWalker = document.createTreeWalker(container, NodeFilter.SHOW_TEXT, null);
              while (true) {
                const t = treeWalker.nextNode();
                if (!t) break;
                const len = t.nodeValue.length;
                const from = acc;
                const to = acc + len;
                if (startNode === null && startOffsetInAll >= from && startOffsetInAll <= to) {
                  startNode = { node: t, offset: startOffsetInAll - from };
                }
                if (endNode === null && endOffsetInAll >= from && endOffsetInAll <= to) {
                  endNode = { node: t, offset: endOffsetInAll - from };
                }
                acc = to;
                if (startNode && endNode) break;
              }
              if (!startNode || !endNode) return false;

              const range = document.createRange();
              range.setStart(startNode.node, startNode.offset);
              range.setEnd(endNode.node, endNode.offset);
              const mark = document.createElement('mark');
              mark.style.background = 'yellow';
              mark.style.color = 'inherit';
              mark.style.padding = '0 2px';
              try {
                range.surroundContents(mark);
              } catch (e) {
                // If surroundContents fails due to partial node selections, do manual wrap
                const frag = range.extractContents();
                mark.appendChild(frag);
                range.insertNode(mark);
              }
              return true;
            })()
            """
        )
        assert highlighted, "Фраза найдена, но не получилось выделить её в DOM"
        page.locator('mark').first.scroll_into_view_if_needed()
        page.wait_for_timeout(1000)

        context.close()
        browser.close()


def test_earth_oxygen_incorrect_percentage_absent():
    headless = os.getenv("HEADLESS", "1") != "0"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless, slow_mo=200)
        context = browser.new_context(locale="ru-RU")
        page = context.new_page()

        page.goto("https://ru.wikipedia.org/")
        page.wait_for_timeout(500)
        page.locator('input[name="search"]').fill("Земля")
        try:
            page.wait_for_selector(".suggestions-results a", timeout=5000)
            page.locator('.suggestions-results a:has-text("Земля")').first.click()
        except PlaywrightTimeoutError:
            page.keyboard.press("Enter")
        page.wait_for_url("**/wiki/%D0%97%D0%B5%D0%BC%D0%BB%D1%8F*")
        page.wait_for_timeout(500)
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_selector("h1#firstHeading")
        page.wait_for_timeout(300)
        assert "Земля" in page.inner_text("h1#firstHeading")

        section_headline = page.locator('span.mw-headline:has-text("Химический состав атмосферы")')
        toc_link = page.locator('#toc a:has-text("Химический состав атмосферы")')
        if toc_link.count() > 0:
            toc_link.first.click()
        else:
            section_headline.wait_for(state="visible")
            section_headline.scroll_into_view_if_needed()
        page.wait_for_timeout(800)

        content_text = page.inner_text("#mw-content-text")
        assert not re.search(r"\b25(?:[\.,]\d{1,2})?\s*(?:%|\u00A0%|\u202F%)\s*кислорода", content_text, flags=re.IGNORECASE), "Неожиданно найдена неверная фраза про 25% кислорода"

        context.close()
        browser.close()