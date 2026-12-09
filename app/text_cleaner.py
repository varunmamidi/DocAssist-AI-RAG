import re
import unicodedata

from collections import Counter


class TextCleaner:

    def normalize_text(self, text: str) -> str:

        # Normalize Unicode characters
        text = unicodedata.normalize("NFC", text)

        # Remove invisible formatting characters
        text = text.replace("\u200b", "")
        text = text.replace("\ufeff", "")
        text = text.replace("\u00ad", "")

        # Normalize line endings
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        # Replace non-breaking spaces
        text = text.replace("\xa0", " ")

        # Remove excess horizontal whitespace
        text = re.sub(r"[ \t]+", " ", text)

        return text.strip()

    def is_page_number(self, line: str) -> bool:

        pattern = r"^page\s+\d+(?:\s+of\s+\d+)?$"

        return bool(
            re.fullmatch(
                pattern,
                line.strip(),
                flags=re.IGNORECASE
            )
        )

    def find_repeated_headers_footers(
        self,
        pages: list[dict]
    ) -> set[str]:

        if len(pages) < 3:
            return set()

        counter = Counter()

        for page in pages:

            lines = [
                line.strip()
                for line in page["text"].splitlines()
                if line.strip()
            ]

            if len(lines) < 5:
                continue

            # Consider only the first and last lines
            candidates = {lines[0], lines[-1]}

            for line in candidates:

                if (
                    0 < len(line) <= 100
                    and not self.is_page_number(line)
                ):
                    counter[line] += 1

        # Remove only lines appearing at the
        # boundaries of every extracted page
        return {
            line
            for line, count in counter.items()
            if count == len(pages)
        }

    def clean_page(
        self,
        text: str,
        repeated_lines: set[str]
    ) -> str:

        text = self.normalize_text(text)

        lines = [
            line.strip()
            for line in text.splitlines()
        ]

        non_empty_indexes = [
            index
            for index, line in enumerate(lines)
            if line
        ]

        boundary_indexes = set()

        if non_empty_indexes:

            boundary_indexes = {
                non_empty_indexes[0],
                non_empty_indexes[-1]
            }

        cleaned_lines = []

        for index, line in enumerate(lines):

            # Remove repeated boundary text
            if (
                index in boundary_indexes
                and line in repeated_lines
            ):
                continue

            # Remove explicit page labels at boundaries
            if (
                index in boundary_indexes
                and self.is_page_number(line)
            ):
                continue

            cleaned_lines.append(line)

        text = "\n".join(cleaned_lines)

        # Join likely wrapped prose sentences
        text = re.sub(
            r"(?<=[a-z,])\n(?=[a-z])",
            " ",
            text
        )

        # Reduce excessive blank lines
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    def clean_pages(
        self,
        pages: list[dict]
    ) -> list[dict]:

        normalized_pages = [
            {
                **page,
                "text": self.normalize_text(
                    page["text"]
                )
            }
            for page in pages
        ]

        repeated_lines = (
            self.find_repeated_headers_footers(
                normalized_pages
            )
        )

        cleaned_pages = []

        for page in normalized_pages:

            cleaned_text = self.clean_page(
                page["text"],
                repeated_lines
            )

            if cleaned_text:

                cleaned_pages.append({
                    **page,
                    "text": cleaned_text
                })

        return cleaned_pages


text_cleaner = TextCleaner()