"""Step 2: load the documents and split them into chunks.

file -> text (page by page for PDFs) -> sentences -> chunks of up to ~500 characters.
Each chunk remembers where it came from (file name and page), so answers can cite it.
"""
import re
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

DATA_DIR = Path("data")
CHUNK_SIZE = 500          # maximum characters per chunk
OVERLAP_SENTENCES = 1     # sentences repeated at the start of the next chunk
SUPPORTED = {".pdf", ".md", ".txt"}


@dataclass
class Chunk:
    """One piece of a document, plus where it came from."""
    text: str
    source: str            # file name, e.g. "returns_and_refunds.pdf"
    page: int | None       # page number for PDFs; None for text files
    chunk_index: int       # 0, 1, 2... within that page or file

    @property
    def id(self) -> str:
        """A unique name for this chunk, e.g. 'returns_and_refunds.pdf|p2|c0'."""
        return f"{self.source}|p{self.page or 0}|c{self.chunk_index}"


def load_pages(path: Path) -> list[tuple[int | None, str]]:
    """Read a file. PDFs give one (page number, text) pair per page; text files give one pair."""
    if path.suffix == ".pdf":
        reader = PdfReader(path)
        return [(number, page.extract_text() or "")
                for number, page in enumerate(reader.pages, start=1)]
    return [(None, path.read_text(encoding="utf-8"))]


def split_into_sentences(text: str) -> list[str]:
    """Tidy the text, then cut it after every . ! or ?"""
    text = text.replace("*", "").replace("#", "")     # remove Markdown symbols (bold, headings)
    text = re.sub(r"\s+", " ", text).strip()          # all line breaks and spaces -> one space
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if s]


def make_chunks(sentences: list[str]) -> list[str]:
    """Pack sentences into chunks of up to CHUNK_SIZE characters, with overlap."""
    chunks, current = [], []
    for sentence in sentences:
        # If adding this sentence would make the chunk too long, close the chunk...
        if current and len(" ".join(current + [sentence])) > CHUNK_SIZE:
            chunks.append(" ".join(current))
            # ...and start the next one with the last sentence(s) of this one (the overlap).
            current = current[-OVERLAP_SENTENCES:] if OVERLAP_SENTENCES else []
        current.append(sentence)
    if current:
        chunks.append(" ".join(current))
    return chunks


def load_and_chunk(data_dir: Path = DATA_DIR) -> list[Chunk]:
    """Turn every supported file in data/ into a list of Chunks."""
    all_chunks = []
    for path in sorted(data_dir.iterdir()):
        if path.suffix.lower() not in SUPPORTED:
            continue                                  # skips .gitkeep and anything else
        for page, text in load_pages(path):
            for index, chunk_text in enumerate(make_chunks(split_into_sentences(text))):
                all_chunks.append(Chunk(chunk_text, path.name, page, index))
    return all_chunks


if __name__ == "__main__":
    chunks = load_and_chunk()
    print(f"{len(chunks)} chunks from {len({c.source for c in chunks})} documents\n")
    for source in sorted({c.source for c in chunks}):
        mine = [c for c in chunks if c.source == source]
        sizes = [len(c.text) for c in mine]
        print(f"  {source:32} {len(mine):3} chunks, {min(sizes)}-{max(sizes)} characters")
    print("\nThree example chunks:")
    for c in chunks[:1] + chunks[len(chunks) // 2:len(chunks) // 2 + 1] + chunks[-1:]:
        print(f"\n[{c.id}]\n{c.text}")