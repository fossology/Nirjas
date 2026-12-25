import os

from nirjas.main import SOURCES, inputfile_runner


def test_text_language_registered_in_sources():
    assert "text" in SOURCES


def test_inputfile_runner_handles_txt_without_keyerror(tmp_path):
    lic = tmp_path / "license.txt"
    lic.write_text("MIT License\n\nPermission is hereby granted.\n", encoding="utf-8")
    out = tmp_path / "out.txt"

    result = inputfile_runner(str(lic), str(out))

    assert result == str(out)
    assert os.path.isfile(out)
    assert out.read_text(encoding="utf-8") == ""
