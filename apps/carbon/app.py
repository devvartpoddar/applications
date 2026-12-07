# carbon: the carbon market tool (repository devvartpoddar/wbg_carbon_ai_tool). Everything is in that package:
# a Shiny Core app with its own page, so it uses kit only for the keys (kit.keys puts .secrets/env in the
# environment; the tool reads CARBON_OPENROUTER_KEY from there, and so does the run it starts).
import kit  # noqa: F401

from carbon.web import app  # noqa: F401
