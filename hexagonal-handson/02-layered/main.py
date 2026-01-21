"""엔트리포인트"""

from db import init_db
from cli import run_cli


if __name__ == "__main__":
    init_db()
    run_cli()
