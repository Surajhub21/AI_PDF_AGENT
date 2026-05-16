import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
from jinja2 import Environment, BaseLoader

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

# Base CSS injected into every document
BASE_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Merriweather:wght@400;700&display=swap');

  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: 'Inter', system-ui, sans-serif;
    font-size: 11pt;
    line-height: 1.7;
    color: #1a1a1a;
    padding: 2cm;
  }

  h1 { font-size: 26pt; font-weight: 700; color: #111; margin-bottom: 0.4em; }
  h2 { font-size: 16pt; font-weight: 600; color: #222; margin: 1.5em 0 0.5em; border-bottom: 2px solid #e5e5e5; padding-bottom: 6px; }
  h3 { font-size: 13pt; font-weight: 600; color: #333; margin: 1em 0 0.3em; }

  p  { margin-bottom: 0.8em; }
  ul, ol { margin: 0.5em 0 0.8em 1.5em; }
  li { margin-bottom: 0.3em; }

  table { width: 100%; border-collapse: collapse; margin: 1em 0; font-size: 10pt; }
  th { background: #f0f0f0; font-weight: 600; text-align: left; padding: 10px 14px; border: 1px solid #ddd; }
  td { padding: 9px 14px; border: 1px solid #ddd; }
  tr:nth-child(even) td { background: #fafafa; }

  .page-break { page-break-before: always; }
  .badge { display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: 9pt; font-weight: 600; }
  .badge-blue  { background: #dbeafe; color: #1e40af; }
  .badge-green { background: #dcfce7; color: #166534; }
  .badge-red   { background: #fee2e2; color: #991b1b; }

  /* Flex and grid work perfectly in Playwright */
  .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5em; }
  .card { background: #f9f9f9; border: 1px solid #e5e5e5; border-radius: 8px; padding: 1em 1.2em; }
</style>
"""


class PDFGenerator:
    """
    Playwright-based HTML → PDF renderer.
    Uses a real Chromium browser — full CSS, JS, Google Fonts, charts all work.
    """

    async def _render(self, html: str, output_path: Path, options: dict) -> Path:
        """Core async render method."""
        # Inject base CSS if the HTML doesn't already have a <style> tag
        if BASE_CSS not in html and "<style>" not in html[:200]:
            html = html.replace("<head>", f"<head>{BASE_CSS}", 1)
            # Handle HTMLs with no <head> tag
            if BASE_CSS not in html:
                html = f"<html><head>{BASE_CSS}</head><body>{html}</body></html>"

        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()

            # Set content and wait for fonts/images to fully load
            await page.set_content(html, wait_until="networkidle")

            await page.pdf(
                path=str(output_path),
                format=options.get("format", "A4"),
                print_background=options.get("print_background", True),
                margin={
                    "top":    options.get("margin_top", "1.5cm"),
                    "bottom": options.get("margin_bottom", "1.5cm"),
                    "left":   options.get("margin_left", "1.5cm"),
                    "right":  options.get("margin_right", "1.5cm"),
                },
            )

            await browser.close()

        return output_path

    def from_html_string(
        self,
        html: str,
        filename: str = "output.pdf",
        **options,
    ) -> Path:
        """
        Sync wrapper — converts HTML string to PDF.
        Call this from your tools exactly as before.
        """
        output_path = OUTPUT_DIR / filename
        return asyncio.run(self._render(html, output_path, options))

    def from_template(
        self,
        template_html: str,
        context: dict,
        filename: str,
        **options,
    ) -> Path:
        """Render a Jinja2 template with context, then convert to PDF."""
        env = Environment(loader=BaseLoader())
        template = env.from_string(template_html)
        rendered_html = template.render(**context)
        return self.from_html_string(rendered_html, filename, **options)

    def from_url(self, url: str, filename: str = "output.pdf", **options) -> Path:
        """
        Bonus: print any live URL to PDF.
        e.g. pdf_gen.from_url("https://example.com", "example.pdf")
        """
        output_path = OUTPUT_DIR / filename

        async def _render_url():
            async with async_playwright() as p:
                browser = await p.chromium.launch()
                page = await browser.new_page()
                await page.goto(url, wait_until="networkidle")
                await page.pdf(
                    path=str(output_path),
                    format=options.get("format", "A4"),
                    print_background=True,
                    margin={"top": "1.5cm", "bottom": "1.5cm",
                            "left": "1.5cm", "right": "1.5cm"},
                )
                await browser.close()
            return output_path

        return asyncio.run(_render_url())