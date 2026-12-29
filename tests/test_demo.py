import json
import re
from pathlib import Path

from custom_components.firmament.const import DEFAULTS

ROOT = Path(__file__).parent.parent


def test_demo_uses_current_defaults():
    """The demo page carries a copy of the default settings."""
    html = (ROOT / "demo" / "index.html").read_text()
    assert json.loads(re.search(r"const settings = (.*);\n", html).group(1)) == json.loads(json.dumps(DEFAULTS))
