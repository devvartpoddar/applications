# shiny_mode: core
# carbon: the World Bank carbon market tool. Its code and screens live in the
# carbon repo (/ygg/projects/wbg_carbon_ai_tool, app/app.py); this file only serves them.
from pathlib import Path

import carbon
from shiny.express import wrap_express_app

app = wrap_express_app(Path(carbon.__file__).resolve().parents[2] / "app" / "app.py")
