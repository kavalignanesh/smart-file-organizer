import tempfile
import unittest
from pathlib import Path

from organizer import organize_directory, plan_organization


class OrganizerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_preview_does_not_move_files(self):
        source = self.folder / "photo.JPG"
        source.write_text("image", encoding="utf-8")

        plans = organize_directory(self.folder)

        self.assertEqual(len(plans), 1)
        self.assertTrue(source.exists())
        self.assertFalse((self.folder / "Images" / source.name).exists())

    def test_apply_moves_supported_file_case_insensitively(self):
        source = self.folder / "notes.PDF"
        source.write_text("document", encoding="utf-8")

        plans = organize_directory(self.folder, apply=True)

        self.assertEqual(plans[0].destination, self.folder / "Documents" / "notes.PDF")
        self.assertFalse(source.exists())
        self.assertEqual(plans[0].destination.read_text(encoding="utf-8"), "document")

    def test_existing_destination_is_never_overwritten(self):
        source = self.folder / "photo.png"
        destination = self.folder / "Images" / source.name
        destination.parent.mkdir()
        destination.write_text("keep this", encoding="utf-8")
        source.write_text("new image", encoding="utf-8")

        plans = organize_directory(self.folder, apply=True)

        self.assertEqual(plans[0].destination.name, "photo (1).png")
        self.assertEqual(destination.read_text(encoding="utf-8"), "keep this")
        self.assertEqual(plans[0].destination.read_text(encoding="utf-8"), "new image")

    def test_planned_destinations_do_not_collide(self):
        existing = self.folder / "Images" / "photo.png"
        existing.parent.mkdir()
        existing.write_text("existing", encoding="utf-8")
        (self.folder / "photo.png").write_text("first", encoding="utf-8")
        (self.folder / "photo (1).png").write_text("second", encoding="utf-8")

        plans = organize_directory(self.folder, apply=True)

        self.assertEqual(len({plan.destination for plan in plans}), 2)
        self.assertEqual(existing.read_text(encoding="utf-8"), "existing")
        self.assertEqual(
            {plan.destination.read_text(encoding="utf-8") for plan in plans},
            {"first", "second"},
        )

    def test_unsupported_files_and_subfolders_are_ignored(self):
        unknown = self.folder / "notes.xyz"
        child = self.folder / "child"
        child.mkdir()
        nested = child / "nested.txt"
        unknown.write_text("unknown", encoding="utf-8")
        nested.write_text("nested", encoding="utf-8")

        self.assertEqual(plan_organization(self.folder), [])
        self.assertTrue(unknown.exists())
        self.assertTrue(nested.exists())

    def test_non_directory_path_raises_a_clear_error(self):
        file_path = self.folder / "file.txt"
        file_path.write_text("content", encoding="utf-8")
        with self.assertRaises(NotADirectoryError):
            plan_organization(file_path)


if __name__ == "__main__":
    unittest.main()
