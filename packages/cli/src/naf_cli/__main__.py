"""Module entry point for `python -m naf_cli`.

Responsibility: forward module execution to the argparse CLI implementation.
"""

from naf_cli.main import main

raise SystemExit(main())
