from pathlib import Path
import tempfile
import unittest

from core.file_sorter import BatchSortResult, SortStatus, sort_existing_files, sort_file


class FileSorterTests(unittest.TestCase):
    def test_sort_file_moves_matching_extension_case_insensitively(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "report.PDF"
            src.write_text("content", encoding="utf-8")

            result = sort_file(src, root, {".pdf": "Documents"})

            self.assertEqual(result.status, SortStatus.SORTED)
            self.assertFalse(src.exists())
            self.assertEqual((root / "Documents" / "report.PDF").read_text(encoding="utf-8"), "content")

    def test_sort_file_skips_when_destination_exists(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "photo.png"
            src.write_text("new", encoding="utf-8")
            dest_dir = root / "Images"
            dest_dir.mkdir()
            (dest_dir / "photo.png").write_text("existing", encoding="utf-8")

            result = sort_file(src, root, {".png": "Images"})

            self.assertEqual(result.status, SortStatus.SKIPPED_EXISTS)
            self.assertTrue(src.exists())
            self.assertEqual((dest_dir / "photo.png").read_text(encoding="utf-8"), "existing")

    def test_sort_file_skips_unmapped_and_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unmapped = root / "notes.md"
            unmapped.write_text("hi", encoding="utf-8")
            subdir = root / "Subfolder"
            subdir.mkdir()

            self.assertEqual(sort_file(unmapped, root, {".txt": "Text"}).status, SortStatus.SKIPPED_UNMAPPED)
            self.assertEqual(sort_file(subdir, root, {".txt": "Text"}).status, SortStatus.SKIPPED_NOT_FILE)

    def test_sort_existing_files_returns_accurate_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.txt").write_text("a", encoding="utf-8")
            (root / "b.jpg").write_text("b", encoding="utf-8")
            (root / "c.unknown").write_text("c", encoding="utf-8")
            (root / "ExistingDir").mkdir()

            result = sort_existing_files(root, {".txt": "Docs", ".jpg": "Images"})

            self.assertEqual(result, BatchSortResult(sorted_count=2, skipped_count=1))
            self.assertTrue((root / "Docs" / "a.txt").exists())
            self.assertTrue((root / "Images" / "b.jpg").exists())
            self.assertTrue((root / "c.unknown").exists())

    def test_sort_existing_files_missing_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = sort_existing_files(Path(tmp) / "nonexistent", {".txt": "Docs"})
            self.assertEqual(result, BatchSortResult(sorted_count=0, skipped_count=0))


if __name__ == "__main__":
    unittest.main()
