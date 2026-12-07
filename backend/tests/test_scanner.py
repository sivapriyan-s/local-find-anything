import pytest

from app.scanner import scan_folder


def test_supported_files(tmp_path):
    (tmp_path / "notes.pdf").touch()
    (tmp_path / "resume.docx").touch()
    (tmp_path / "study.txt").touch()
    (tmp_path / "image.png").touch()

    result = scan_folder(tmp_path)

    assert len(result) == 3


def test_nested_folder(tmp_path):
    nested = tmp_path / "documents"
    nested.mkdir()

    (nested / "notes.txt").touch()

    result = scan_folder(tmp_path)

    assert len(result) == 1
    assert result[0].name == "notes.txt"


def test_uppercase_extension(tmp_path):
    (tmp_path / "NOTES.PDF").touch()

    assert len(scan_folder(tmp_path)) == 1


def test_empty_folder(tmp_path):
    assert scan_folder(tmp_path) == []


def test_missing_folder(tmp_path):
    with pytest.raises(FileNotFoundError):
        scan_folder(tmp_path / "missing")


def test_invalid_folder(tmp_path):
    file = tmp_path / "notes.txt"
    file.touch()

    with pytest.raises(NotADirectoryError):
        scan_folder(file)


def test_unsupported_files(tmp_path):
    (tmp_path / "photo.jpg").touch()
    (tmp_path / "video.mp4").touch()
    (tmp_path / "README.md").touch()

    assert scan_folder(tmp_path) == []


def test_ignore_temporary_word_file(tmp_path):
    (tmp_path / "~$resume.docx").touch()

    assert scan_folder(tmp_path) == []