from pathlib import Path

from PIL import Image

from cartoon_ePiframe._plugin import Plugin, cartoon_arguments
from epiframe.plugins.testing import MakePhoto, MakePlugin, MakeTile, check_plugin


def test_plugin(make_plugin: MakePlugin, make_tile: MakeTile) -> None:
    plugin = make_plugin()

    check_plugin(plugin, make_tile)
    assert isinstance(plugin, Plugin)
    assert plugin.implements("preprocess_photo")


def test_arguments(tmp_path: Path) -> None:
    photo = tmp_path / "photo.jpg"

    arguments = cartoon_arguments(photo, 800, 480, 5, 8)

    assert arguments[:3] == [str(photo), "-resize", "800x480"]
    assert arguments[-1] == str(photo)  # in place
    assert "0x5" in arguments  # the edges width
    assert arguments[arguments.index("multiply") + 1] == "8"  # the edges strength
    assert arguments.count("(") == arguments.count(")")


def test_cartoon(make_plugin: MakePlugin, make_photo: MakePhoto) -> None:
    photo = make_photo("hdmi")
    with Image.open(photo.path) as image:
        before = image.convert("RGB")
    big = before.resize((2048, 1200))
    big.save(photo.path)

    make_plugin(edges_width="3", edges_strength="10").preprocess_photo(photo)

    with Image.open(photo.path) as image:
        assert image.size == (1024, 600)  # scaled to the display first
        assert image.convert("RGB").tobytes() != before.tobytes()
