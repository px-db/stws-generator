"""
Streamlit Workspace Generator
=============================
Generator struktur monorepo Streamlit 4 layer:
  Layer 1: root workspace (konfigurasi, docs, standar)
  Layer 2: projects/<nama> (aplikasi Streamlit mandiri)
  Layer 3: shared/ (komponen lintas project)
  Layer 4: scripts/ (instalasi & otomatisasi)

Cara menjalankan:
    pip install "streamlit>=1.49"
    streamlit run workspace_generator.py

Perilaku:
- Tidak pernah menimpa file yang sudah ada.
- Jika workspace sudah ada, struktur dipertahankan; hanya menambah yang belum ada.
- Project dengan nama yang sama dilewati (tidak diubah).
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

import streamlit as st

APP_VERSION = "1.0.0"
NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")


# =============================================================================
# HELPERS TEMPLATE
# =============================================================================
def _md(title: str, body: str) -> str:
    return f"# {title}\n\n{body.strip()}\n"


def _init(doc: str) -> str:
    return f'"""{doc}"""\n'


def _tokens(text: str, **kw) -> str:
    for key, value in kw.items():
        text = text.replace("{{" + key + "}}", str(value))
    return text


# =============================================================================
# LAYER 1 + 3 + 4 : TEMPLATE WORKSPACE
# =============================================================================
def workspace_files() -> dict[str, str]:
    files: dict[str, str] = {}

    files["README.md"] = _md("{{WORKSPACE_NAME}}", """
Monorepo aplikasi Streamlit dengan arsitektur 4 layer.

| Layer | Lokasi | Tanggung jawab |
| ----- | ------ | -------------- |
| 1 | root (`docs/`, konfigurasi) | Konfigurasi, dependency bersama, standar pengembangan, dokumentasi |
| 2 | `projects/` | Aplikasi Streamlit mandiri (`app.py`, `src/`, `docs/`, `tests/`, `data/`) |
| 3 | `shared/` | Komponen lintas project: database, logging, configuration, utilities |
| 4 | `scripts/` | Instalasi, menjalankan aplikasi, maintenance, otomatisasi |

## Quickstart

```bash
# Windows
scripts\\setup.bat
scripts\\run-project.bat project1

# Linux / macOS
bash scripts/setup.sh
bash scripts/run-project.sh project1
```

## Struktur Ringkas

```text
{{WORKSPACE_NAME}}/
├── docs/          # dokumentasi workspace (architecture, standards, guides, adr)
├── projects/      # aplikasi Streamlit per project
├── shared/        # komponen bersama (src/common)
├── scripts/       # setup & run
├── tests/shared/  # test komponen bersama
├── tools/         # utilitas operasional
└── .github/       # CI
```

## Dokumentasi

Mulai dari `docs/README.md`. Setiap project memiliki knowledge base sendiri di
`projects/<nama>/docs/index.md`.
""")

    files["CHANGELOG.md"] = _md("Changelog", """
Format mengikuti *Keep a Changelog* dan *Semantic Versioning*.

## [0.1.0] - {{DATE}}

### Added
- Struktur workspace awal (Layer 1–4) dibuat oleh Streamlit Workspace Generator.
""")

    files["LICENSE"] = r'''MIT License

Copyright (c) {{YEAR}} <nama pemilik>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
'''

    files[".gitignore"] = r'''# Python
__pycache__/
*.py[cod]
*.egg-info/
build/
dist/

# Virtual environment
.venv/
venv/
env/

# Environment & secrets
.env
**/.streamlit/secrets.toml

# Data runtime & logs (bukan source code)
**/data/raw/*
**/data/processed/*
**/data/external/*
!**/.gitkeep
*.db
*.sqlite
*.sqlite3
logs/
*.log

# Model & notebook
models/*.pkl
models/*.joblib
.ipynb_checkpoints/

# IDE & OS
.idea/
.vscode/
.DS_Store
Thumbs.db

# Tooling
.pytest_cache/
.ruff_cache/
.coverage
htmlcov/
'''

    files[".editorconfig"] = r'''root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true
indent_style = space
indent_size = 4

[*.{yml,yaml,toml,json,md}]
indent_size = 2

[*.bat]
end_of_line = crlf
'''

    files["pyproject.toml"] = r'''[project]
name = "{{WORKSPACE_NAME}}"
version = "0.1.0"
description = "Monorepo aplikasi Streamlit (workspace 4 layer)"
requires-python = ">=3.10"

[tool.pytest.ini_options]
# Default hanya test shared. Test project dijalankan per project:
#   cd projects/<nama-project>
#   pytest tests -q
testpaths = ["tests"]
addopts = "-q"

[tool.ruff]
line-length = 100
target-version = "py310"

[tool.black]
line-length = 100
'''

    files["requirements.txt"] = r'''# Dependency bersama seluruh workspace (Layer 1)
streamlit>=1.36
pandas>=2.0
sqlalchemy>=2.0
python-dotenv>=1.0
plotly>=5.20
altair>=5.0

# Development
pytest>=8.0
ruff>=0.4
'''

    files["environment.yml"] = r'''name: {{WORKSPACE_NAME}}
channels:
  - conda-forge
dependencies:
  - python=3.11
  - pip
  - pip:
      - -r requirements.txt
'''

    files[".env.example"] = r'''# Salin menjadi .env pada root project (projects/<nama>/.env)
# Jangan commit file .env yang berisi credential.
DB_TYPE=sqlite            # sqlite | csv | sqlserver | postgresql
SQLITE_PATH=data/processed/app.db
CSV_DIR=data/raw
DB_HOST=localhost
DB_PORT=1433
DB_NAME=
DB_USER=
DB_PASSWORD=
LOG_LEVEL=INFO
'''

    files[".streamlit/config.toml"] = r'''[theme]
base = "light"
primaryColor = "#2563EB"

[server]
headless = true
runOnSave = true

[browser]
gatherUsageStats = false
'''

    # ---- docs/ (Layer 1) ----
    files["docs/README.md"] = _md("Dokumentasi Workspace", """
Indeks dokumentasi tingkat workspace.

- `architecture/` — overview, system architecture, folder structure.
- `standards/` — coding standard, naming convention, documentation standard.
- `guides/` — installation, development, deployment.
- `adr/` — Architecture Decision Records tingkat workspace.

Dokumentasi per aplikasi berada di `projects/<nama>/docs/`.
""")
    files["docs/architecture/overview.md"] = _md("Overview Arsitektur", """
Workspace dibagi menjadi 4 layer:

1. **Workspace (root)** — konfigurasi, dependency bersama, standar, dokumentasi.
2. **Projects** — aplikasi Streamlit mandiri dengan `app.py`, `src/`, `docs/`, `tests/`, `data/`.
3. **Shared** — komponen lintas project (database, logging, configuration, utilities).
4. **Scripts** — instalasi, run, maintenance, otomatisasi.

Arah dependency di dalam project: `application → services → repositories → providers`,
dengan kontrak di `core/interfaces`.
""")
    files["docs/architecture/system-architecture.md"] = _md("System Architecture", """
## Arah Dependency

```text
application (Streamlit UI)
    ↓
services (use case / business logic)
    ↓
repositories (interfaces + implementations)
    ↓
providers (adapter sumber data: SQLite, CSV, SQL Server, PostgreSQL)
```

- Presentation tidak boleh menulis SQL atau membuat koneksi database.
- Service hanya bergantung pada interface repository.
- Pemilihan provider konkret hanya terjadi di `providers/factory.py` dan
  composition root `application/container.py` (Dependency Injection).
""")
    files["docs/architecture/folder-structure.md"] = _md("Folder Structure", """
```text
{{WORKSPACE_NAME}}/
├── docs/            # Layer 1: dokumentasi workspace
├── projects/        # Layer 2: aplikasi mandiri
│   └── <project>/
│       ├── app.py
│       ├── docs/
│       ├── src/     # config, core, providers, repositories, services,
│       │            # application, components, utils, data, features,
│       │            # indicators, analytics, visualization
│       ├── tests/
│       ├── data/    # raw, processed, external
│       ├── models/  ├── notebooks/  ├── assets/
│       └── .streamlit/
├── shared/src/common/   # Layer 3
├── scripts/             # Layer 4
├── tests/shared/
├── tools/
└── .github/workflows/
```
""")
    files["docs/standards/coding-standard.md"] = _md("Coding Standard", """
- Ikuti PEP 8; format dengan `black` / `ruff` (line length 100).
- Gunakan type hints dan docstring singkat pada modul, kelas, dan fungsi publik.
- Dilarang: SQL di layer presentation, import provider konkret di service,
  credential di source code / log.
- Konfigurasi melalui environment variable (`.env`) atau `config.toml`.
""")
    files["docs/standards/naming-convention.md"] = _md("Naming Convention", """
- Modul / file: `snake_case.py`.
- Kelas: `PascalCase`; interface diberi prefix `I` (contoh: `IDataProvider`).
- Fungsi / variabel: `snake_case`; konstanta: `UPPER_SNAKE_CASE`.
- Folder project: huruf/angka dengan `-` atau `_`, tanpa spasi.
- File dokumentasi: `kebab-case.md`.
""")
    files["docs/standards/documentation-standard.md"] = _md("Documentation Standard", """
- Setiap project memiliki knowledge base di `docs/` dengan `index.md` sebagai navigasi.
- Keputusan arsitektur ditulis sebagai ADR (konteks, alternatif, keputusan, konsekuensi).
- Setiap perubahan dokumentasi dicatat di `docs/log.md` per project.
- Status pekerjaan diperbarui di `docs/implementation-status.md`.
""")
    files["docs/guides/installation.md"] = _md("Installation", """
## Menggunakan script

```bash
# Windows
scripts\\setup.bat

# Linux / macOS
bash scripts/setup.sh
```

## Manual

```bash
python -m venv .venv
# aktivasi: .venv\\Scripts\\activate (Windows) / source .venv/bin/activate
pip install -r requirements.txt
```

Alternatif conda: `conda env create -f environment.yml`.
""")
    files["docs/guides/development.md"] = _md("Development", """
1. Tambah project baru melalui Workspace Generator (atau salin pola project yang ada).
2. Jalankan aplikasi: `scripts/run-project.sh <nama>` atau dari folder project:
   `streamlit run app.py`.
3. Jalankan test per project dari folder project: `pytest tests -q`.
4. Test komponen bersama: `pytest tests/shared -q` dari root workspace.
5. Perbarui `docs/` dan `implementation-status.md` setiap menambah fitur.
""")
    files["docs/guides/deployment.md"] = _md("Deployment", """
- Jalankan headless: `streamlit run app.py --server.headless true --server.port 8501`.
- Simpan credential di `.streamlit/secrets.toml` atau environment variable,
  jangan di repository.
- Untuk container: base image Python 3.11, install `requirements.txt` project,
  expose port 8501.
- Gunakan reverse proxy (nginx) untuk TLS dan domain.
""")
    files["docs/adr/README.md"] = _md("Architecture Decision Records", """
Simpan satu file per keputusan: `NNNN-judul-keputusan.md`.

Template:

```markdown
# ADR-NNNN: <judul>
- Status: proposed | accepted | deprecated
- Tanggal: YYYY-MM-DD

## Konteks
## Alternatif yang Dipertimbangkan
## Keputusan
## Konsekuensi
```
""")

    # ---- shared/ (Layer 3) ----
    files["shared/README.md"] = _md("Shared Components (Layer 3)", """
Komponen yang dapat digunakan lintas project: database connection, logging,
configuration, exceptions, dan utilities.

## Cara Pakai dari Project

Tambahkan path `shared/src` ke `sys.path` (mis. di `conftest.py` / bootstrap),
atau jadikan paket ter-install (`pip install -e shared` bila sudah diberi
`pyproject.toml`).

```python
from common.logging import ...
from common.database import ...
```

Aturan: `shared` tidak boleh bergantung pada project mana pun (arah dependency
satu arah: project → shared).
""")
    files["shared/src/common/__init__.py"] = _init("Paket komponen bersama lintas project (Layer 3).")
    files["shared/src/common/database/__init__.py"] = _init("Koneksi database bersama (engine factory, session helper).")
    files["shared/src/common/logging/__init__.py"] = _init("Konfigurasi logging bersama.")
    files["shared/src/common/configuration/__init__.py"] = _init("Pemuatan konfigurasi bersama (env, toml).")
    files["shared/src/common/exceptions/__init__.py"] = _init("Exception dasar lintas project.")
    files["shared/src/common/utilities/__init__.py"] = _init("Utilitas umum lintas project.")

    # ---- scripts/ (Layer 4) ----
    files["scripts/setup.sh"] = r'''#!/usr/bin/env bash
# Setup environment workspace (Linux / macOS)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
for req in projects/*/requirements.txt; do
    if [ -f "$req" ]; then pip install -r "$req"; fi
done
echo "Setup selesai."
'''
    files["scripts/setup.bat"] = r'''@echo off
REM Setup environment workspace (Windows)
setlocal
cd /d "%~dp0.."
py -m venv .venv || python -m venv .venv
call .venv\Scripts\activate.bat
pip install -r requirements.txt
for /d %%P in (projects\*) do (
    if exist "%%P\requirements.txt" pip install -r "%%P\requirements.txt"
)
echo Setup selesai.
endlocal
'''
    files["scripts/run-project.sh"] = r'''#!/usr/bin/env bash
# Usage: bash scripts/run-project.sh <nama-project> [port]
set -euo pipefail
PROJECT="${1:?Usage: run-project.sh <nama-project> [port]}"
PORT="${2:-8501}"
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [ ! -d "projects/$PROJECT" ]; then
    echo "Project tidak ditemukan: $PROJECT"; exit 1
fi
cd "projects/$PROJECT"
exec streamlit run app.py --server.port "$PORT"
'''
    files["scripts/run-project.bat"] = r'''@echo off
REM Usage: scripts\run-project.bat <nama-project> [port]
setlocal
if "%~1"=="" (
    echo Usage: run-project.bat ^<nama-project^> [port]
    exit /b 1
)
set PROJECT=%~1
set PORT=%~2
if "%PORT%"=="" set PORT=8501
cd /d "%~dp0..\projects\%PROJECT%"
streamlit run app.py --server.port %PORT%
endlocal
'''

    # ---- tests/shared & CI ----
    files["tests/shared/__init__.py"] = _init("Test komponen bersama (Layer 3).")
    files["tests/shared/test_smoke.py"] = r'''"""Smoke test workspace."""


def test_workspace_smoke():
    assert True
'''
    files[".github/workflows/tests.yml"] = r'''name: tests

on:
  push:
    branches: [main]
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Test shared (workspace)
        run: pytest tests/shared -q
      # Test project dijalankan per project untuk menghindari konflik nama paket `src`:
      #   cd projects/<nama-project> && pytest tests -q
'''
    return files


WORKSPACE_KEEP_DIRS = ["tools", "projects"]


# =============================================================================
# LAYER 2 : TEMPLATE PROJECT
# =============================================================================
PROJECT_DOC_SECTIONS = {
    "architecture": ("Arsitektur", "Struktur sistem: system architecture, layered architecture, Dependency Injection, dan application lifecycle."),
    "application": ("Application", "ApplicationContainer, konfigurasi, registrasi page, arsitektur Streamlit, dan halaman Office Area."),
    "concepts": ("Konsep", "Clean Architecture, Repository Pattern, Factory Pattern, OOP, SOLID, dan Data Provider Pattern."),
    "conventions": ("Konvensi", "Standar coding, penamaan, error handling, logging, dan testing."),
    "data-models": ("Data Models", "Model/skema domain: CentralDB RTS, production, dan historian."),
    "decisions": ("Decisions (ADR)", "Architecture Decision Records: konteks, alternatif, keputusan, dan konsekuensi."),
    "interfaces": ("Interfaces", "Kontrak IDataProvider, IQueryProvider, IRepository, Service, dan interface provider lain."),
    "prompt": ("Prompt", "Spesifikasi kebutuhan proyek dan source prompt yang menjadi dasar implementasi."),
    "providers": ("Providers", "Factory serta implementasi provider SQLite, CSV, SQL Server, dan PostgreSQL."),
    "repositories": ("Repositories", "Repository production, historian, dan Office Area beserta responsibility-nya."),
    "roadmap": ("Roadmap", "Rencana integrasi industri masa depan dan peningkatan arsitektur."),
    "services": ("Services", "Service production, historian, quality, dan Office Area."),
    "streamlit": ("Streamlit", "Panduan khusus Streamlit untuk implementasi halaman dan widget."),
    "testing": ("Testing", "Standar unit, integration, dan provider testing."),
    "workflows": ("Workflows", "Startup aplikasi, switch database, penambahan provider, penambahan aplikasi, dan data access default."),
}


def project_empty_dirs(include_ops: bool) -> list[str]:
    dirs = [
        "data/raw", "data/processed", "data/external",
        "models", "notebooks",
        "assets/images", "assets/styles",
    ]
    if include_ops:
        dirs += ["logs", "origin", "tools"]
    return dirs


def project_files() -> dict[str, str]:
    files: dict[str, str] = {}

    # ---- root project ----
    files["README.md"] = _md("{{PROJECT_NAME}}", """
Aplikasi Streamlit mandiri (Layer 2).

## Menjalankan

Masuk ke folder project ini, lalu:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Atau dari root workspace: `scripts/run-project.sh {{PROJECT_NAME}}` /
`scripts\\run-project.bat {{PROJECT_NAME}}`.

## Arsitektur

`application → services → repositories → providers`, kontrak di `core/interfaces`.
Presentation tidak boleh menulis SQL; service tidak boleh impor provider konkret.

## Testing

```bash
pytest tests -q
```

## Dokumentasi

Mulai dari `docs/index.md`.
""")
    files["requirements.txt"] = r'''# Dependency aplikasi {{PROJECT_NAME}}
streamlit>=1.36
pandas>=2.0
sqlalchemy>=2.0
python-dotenv>=1.0
plotly>=5.20
altair>=5.0
pytest>=8.0

# Driver opsional (aktifkan sesuai DB_TYPE)
# pyodbc>=5.0            # SQL Server
# psycopg2-binary>=2.9   # PostgreSQL
'''
    files[".streamlit/config.toml"] = r'''[theme]
base = "light"
primaryColor = "#2563EB"

[server]
headless = true
runOnSave = true

[browser]
gatherUsageStats = false
'''
    files["app.py"] = r'''"""Entry point Streamlit untuk {{PROJECT_NAME}}.

Jalankan dari folder project:
    streamlit run app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from src.application.bootstrap import get_container
from src.application.dashboard import render_dashboard


def main() -> None:
    st.set_page_config(page_title="{{PROJECT_NAME}}", page_icon="📊", layout="wide")
    container = get_container()
    render_dashboard(container)


if __name__ == "__main__":
    main()
'''

    # ---- docs project ----
    files["docs/index.md"] = _md("{{PROJECT_NAME}} — Knowledge Base", """
Indeks utama dokumentasi project (frontmatter root).

## Navigasi

- [Overview](overview.md)
- [Arsitektur](architecture/README.md)
- [Application](application/README.md)
- [Konsep](concepts/README.md)
- [Konvensi](conventions/README.md)
- [Data Models](data-models/README.md)
- [Decisions (ADR)](decisions/README.md)
- [Interfaces](interfaces/README.md)
- [Prompt](prompt/README.md)
- [Providers](providers/README.md)
- [Repositories](repositories/README.md)
- [Services](services/README.md)
- [Streamlit](streamlit/README.md)
- [Testing](testing/README.md)
- [Workflows](workflows/README.md)
- [Roadmap](roadmap/README.md)
- [Status Implementasi](implementation-status.md)
- [Struktur Project](project-structure.md)
- [Metodologi](methodology.md)
- [User Guide](user-guide.md)
- [Log Perubahan](log.md)
""")
    files["docs/overview.md"] = _md("Overview — {{PROJECT_NAME}}", """
Deskripsikan tujuan aplikasi, pengguna sasaran, dan sumber data di sini.

- App1: mode production.
- App2: mode historian.
- Sumber data default: SQLite (fallback), dapat diganti CSV / SQL Server / PostgreSQL
  melalui konfigurasi `DB_TYPE`.
""")
    files["docs/implementation-status.md"] = _md("Status Implementasi", """
## Selesai
- [x] Skeleton struktur & lapisan arsitektur
- [x] ApplicationContainer (DI) + bootstrap + factory provider
- [x] Provider SQLite & CSV (dasar), SQL Server & PostgreSQL (wrapper)
- [x] Placeholder repository & service + test awal

## Perlu Dilengkapi
- [ ] Query repository sesuai skema aktual (lihat `docs/data-models/`)
- [ ] Implementasi section App1 & App2
- [ ] Komponen chart / filter / tabel
- [ ] Integration test terhadap provider nyata
""")
    files["docs/log.md"] = _md("Log Knowledge Base", """
## {{DATE}}
- Inisialisasi knowledge base dan skeleton project oleh Workspace Generator.
""")
    files["docs/project-structure.md"] = _md("Struktur Project", """
```text
{{PROJECT_NAME}}/
├── app.py                  # entry point Streamlit
├── requirements.txt
├── .streamlit/config.toml
├── docs/                   # knowledge base (index.md sebagai navigasi)
├── src/
│   ├── config/             # settings, database, logging
│   ├── core/               # interfaces, exceptions, models
│   ├── providers/          # base, sqlite, csv, sqlserver, postgresql, factory
│   ├── repositories/       # interfaces + implementations
│   ├── services/           # use case / business logic
│   ├── application/        # container, bootstrap, dashboard, mode, sections
│   ├── components/         # charts, tables, filters, widgets
│   ├── data/               # loading & validasi data (kode)
│   ├── features/           # feature engineering
│   ├── indicators/         # indikator domain
│   ├── analytics/          # perhitungan & algoritma analisis
│   ├── visualization/      # Plotly, Altair, tabel
│   └── utils/              # helper DataFrame, tanggal, umum
├── tests/
├── data/                   # raw, processed, external (data runtime)
├── models/  ├── notebooks/  ├── assets/
├── logs/  ├── origin/  └── tools/
```

Aturan penempatan: UI hanya di `application/` + `components/`; SQL hanya di
`providers/`; kebutuhan query domain di `repositories/`; use case di `services/`.
""")
    files["docs/methodology.md"] = _md("Metodologi", """
- Clean Architecture dengan Dependency Injection (composition root di `container.py`).
- Repository Pattern: domain berbicara melalui interface, bukan vendor.
- Factory Pattern untuk pemilihan provider berdasarkan konfigurasi.
- Pengembangan bertahap: skeleton → placeholder → implementasi query → UI lengkap.
""")
    files["docs/user-guide.md"] = _md("User Guide", """
1. Jalankan `streamlit run app.py` dari folder project.
2. Pilih mode aplikasi (App1 Production / App2 Historian) di sidebar.
3. Informasi database aktif tampil pada expander sidebar.
4. Ganti sumber data melalui `.env` (`DB_TYPE`), lalu restart aplikasi.
""")
    for folder, (title, body) in PROJECT_DOC_SECTIONS.items():
        files[f"docs/{folder}/README.md"] = _md(
            f"{title} — {{{{PROJECT_NAME}}}}",
            body + "\n\n> Tambahkan dokumen detail pada folder ini.",
        )

    # ---- src/config ----
    files["src/__init__.py"] = _init("Paket sumber aplikasi {{PROJECT_NAME}}.")
    files["src/config/__init__.py"] = _init("Konfigurasi aplikasi.")
    files["src/config/settings.py"] = r'''"""Konfigurasi runtime aplikasi (environment variable + default)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

try:  # muat .env bila python-dotenv tersedia
    from dotenv import load_dotenv

    load_dotenv(PROJECT_ROOT / ".env")
except ImportError:
    pass


@dataclass(frozen=True)
class AppSettings:
    project_name: str = "{{PROJECT_NAME}}"
    db_type: str = "sqlite"  # sqlite | csv | sqlserver | postgresql
    sqlite_path: Path = PROJECT_ROOT / "data" / "processed" / "app.db"
    csv_dir: Path = PROJECT_ROOT / "data" / "raw"
    db_host: str = "localhost"
    db_port: int = 0
    db_name: str = ""
    db_user: str = ""
    db_password: str = ""
    log_level: str = "INFO"
    log_file: Path = PROJECT_ROOT / "logs" / "app.log"


def load_settings() -> AppSettings:
    """Muat konfigurasi dari environment variable (lihat .env.example)."""
    d = AppSettings()
    return AppSettings(
        db_type=os.getenv("DB_TYPE", d.db_type),
        sqlite_path=Path(os.getenv("SQLITE_PATH", str(d.sqlite_path))),
        csv_dir=Path(os.getenv("CSV_DIR", str(d.csv_dir))),
        db_host=os.getenv("DB_HOST", d.db_host),
        db_port=int(os.getenv("DB_PORT", "0") or 0),
        db_name=os.getenv("DB_NAME", d.db_name),
        db_user=os.getenv("DB_USER", d.db_user),
        db_password=os.getenv("DB_PASSWORD", d.db_password),
        log_level=os.getenv("LOG_LEVEL", d.log_level),
    )
'''
    files["src/config/database.py"] = r'''"""Informasi koneksi aktif (untuk sidebar / diagnostik, password disamarkan)."""
from __future__ import annotations

from src.config.settings import AppSettings


def connection_info(settings: AppSettings) -> dict:
    return {
        "db_type": settings.db_type,
        "host": settings.db_host,
        "port": settings.db_port,
        "database": settings.db_name,
        "user": settings.db_user,
        "password": "***" if settings.db_password else "",
    }
'''
    files["src/config/logging.py"] = r'''"""Setup logging aplikasi ke console dan file (logs/app.log)."""
from __future__ import annotations

import logging
from pathlib import Path


def setup_logging(level: str = "INFO", log_file: Path | None = None) -> None:
    handlers: list[logging.Handler] = [logging.StreamHandler()]
    if log_file is not None:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))
    logging.basicConfig(
        level=level.upper(),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=handlers,
        force=True,
    )
'''

    # ---- src/core ----
    files["src/core/__init__.py"] = _init("Abstraction dan primitive dasar lapisan lain.")
    files["src/core/interfaces/__init__.py"] = _init("Kontrak provider, repository, dan service.")
    files["src/core/interfaces/data_provider.py"] = r'''"""Kontrak IDataProvider — lihat docs/interfaces/."""
from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class IDataProvider(ABC):
    """Kontrak akses sumber data. Implementasi ada di src/providers/."""

    @abstractmethod
    def connect(self) -> None: ...

    @abstractmethod
    def disconnect(self) -> None: ...

    @abstractmethod
    def read_query(self, query: str, params: dict | None = None) -> pd.DataFrame: ...

    @abstractmethod
    def read_table(self, table: str) -> pd.DataFrame: ...

    @abstractmethod
    def execute(self, statement: str, params: dict | None = None) -> int: ...
'''
    files["src/core/interfaces/repository.py"] = r'''"""Kontrak dasar Repository domain."""
from abc import ABC


class IRepository(ABC):
    """Marker interface untuk repository domain."""
'''
    files["src/core/interfaces/service.py"] = r'''"""Kontrak dasar Service (use case)."""
from abc import ABC


class IService(ABC):
    """Marker interface untuk service."""
'''
    files["src/core/exceptions/__init__.py"] = _init("Exception domain dan koneksi.")
    files["src/core/exceptions/database_exception.py"] = r'''"""Exception domain untuk akses database."""


class DatabaseException(Exception):
    """Kesalahan umum database."""


class ConnectionException(DatabaseException):
    """Koneksi gagal atau provider belum connect()."""


class QueryException(DatabaseException):
    """Query gagal dieksekusi atau sumber data tidak ditemukan."""


class UnsupportedOperation(DatabaseException):
    """Operasi tidak didukung oleh provider (mis. SQL pada CSV)."""
'''
    files["src/core/models/__init__.py"] = _init("Model domain production dan historian.")
    files["src/core/models/database.py"] = r'''"""Model konfigurasi koneksi database."""
from dataclasses import dataclass


@dataclass(frozen=True)
class DatabaseConfig:
    db_type: str = "sqlite"
    host: str = "localhost"
    port: int = 0
    name: str = ""
    user: str = ""
    password: str = ""
'''
    files["src/core/models/historian.py"] = r'''"""Model data historian."""
from dataclasses import dataclass
from datetime import datetime


@dataclass
class HistorianRecord:
    tag: str
    timestamp: datetime
    value: float
    quality: str = "Good"
'''

    # ---- src/providers ----
    files["src/providers/__init__.py"] = _init("Adapter sumber data (SQLite, CSV, SQL Server, PostgreSQL).")
    files["src/providers/base/__init__.py"] = _init("Implementasi bersama berbasis SQLAlchemy.")
    files["src/providers/base/sqlalchemy_provider.py"] = r'''"""Base provider SQLAlchemy untuk sumber data relasional."""
from __future__ import annotations

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from src.core.exceptions.database_exception import ConnectionException, QueryException
from src.core.interfaces.data_provider import IDataProvider


class SQLAlchemyProvider(IDataProvider):
    def __init__(self, url: str, echo: bool = False) -> None:
        self._url = url
        self._echo = echo
        self._engine: Engine | None = None

    @property
    def engine(self) -> Engine:
        if self._engine is None:
            raise ConnectionException("Provider belum connect().")
        return self._engine

    def connect(self) -> None:
        if self._engine is None:
            self._engine = create_engine(self._url, echo=self._echo, future=True)

    def disconnect(self) -> None:
        if self._engine is not None:
            self._engine.dispose()
            self._engine = None

    def read_query(self, query: str, params: dict | None = None) -> pd.DataFrame:
        try:
            with self.engine.connect() as conn:
                return pd.read_sql_query(text(query), conn, params=params)
        except Exception as exc:
            raise QueryException(str(exc)) from exc

    def read_table(self, table: str) -> pd.DataFrame:
        return self.read_query(f"SELECT * FROM {table}")

    def execute(self, statement: str, params: dict | None = None) -> int:
        with self.engine.begin() as conn:
            result = conn.execute(text(statement), params or {})
            return result.rowcount or 0
'''
    files["src/providers/sqlite/__init__.py"] = _init("Provider SQLite.")
    files["src/providers/sqlite/sqlite_provider.py"] = r'''"""Provider SQLite (default / fallback / testing)."""
from __future__ import annotations

from pathlib import Path

from src.providers.base.sqlalchemy_provider import SQLAlchemyProvider


class SQLiteProvider(SQLAlchemyProvider):
    def __init__(self, path: Path | str) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        super().__init__(f"sqlite:///{path.as_posix()}")
'''
    files["src/providers/csv/__init__.py"] = _init("Provider CSV.")
    files["src/providers/csv/csv_provider.py"] = r'''"""Provider berbasis file CSV. read_table membaca <csv_dir>/<table>.csv."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.core.exceptions.database_exception import (
    ConnectionException,
    QueryException,
    UnsupportedOperation,
)
from src.core.interfaces.data_provider import IDataProvider


class CSVProvider(IDataProvider):
    def __init__(self, csv_dir: Path | str) -> None:
        self._dir = Path(csv_dir)
        self._connected = False

    def connect(self) -> None:
        if not self._dir.exists():
            raise ConnectionException(f"Folder CSV tidak ditemukan: {self._dir}")
        self._connected = True

    def disconnect(self) -> None:
        self._connected = False

    def read_table(self, table: str) -> pd.DataFrame:
        file = self._dir / f"{table}.csv"
        if not file.exists():
            raise QueryException(f"File tidak ditemukan: {file}")
        return pd.read_csv(file)

    def read_query(self, query: str, params: dict | None = None) -> pd.DataFrame:
        raise UnsupportedOperation("CSV tidak mendukung SQL; gunakan read_table().")

    def execute(self, statement: str, params: dict | None = None) -> int:
        raise UnsupportedOperation("CSV bersifat read-only.")
'''
    files["src/providers/sqlserver/__init__.py"] = _init("Provider SQL Server.")
    files["src/providers/sqlserver/sqlserver_provider.py"] = r'''"""Provider SQL Server (butuh pyodbc + ODBC Driver)."""
from __future__ import annotations

from urllib.parse import quote_plus

from src.providers.base.sqlalchemy_provider import SQLAlchemyProvider


class SQLServerProvider(SQLAlchemyProvider):
    def __init__(
        self,
        host: str,
        port: int,
        database: str,
        user: str,
        password: str,
        driver: str = "ODBC Driver 17 for SQL Server",
    ) -> None:
        odbc = quote_plus(
            f"DRIVER={{{driver}}};SERVER={host},{port or 1433};"
            f"DATABASE={database};UID={user};PWD={password}"
        )
        super().__init__(f"mssql+pyodbc:///?odbc_connect={odbc}")
'''
    files["src/providers/postgresql/__init__.py"] = _init("Provider PostgreSQL.")
    files["src/providers/postgresql/postgresql_provider.py"] = r'''"""Provider PostgreSQL (butuh psycopg2-binary)."""
from __future__ import annotations

from urllib.parse import quote_plus

from src.providers.base.sqlalchemy_provider import SQLAlchemyProvider


class PostgreSQLProvider(SQLAlchemyProvider):
    def __init__(self, host: str, port: int, database: str, user: str, password: str) -> None:
        url = (
            f"postgresql+psycopg2://{quote_plus(user)}:{quote_plus(password)}"
            f"@{host}:{port or 5432}/{database}"
        )
        super().__init__(url)
'''
    files["src/providers/factory.py"] = r'''"""Factory provider — satu-satunya tempat pemilihan implementasi konkret."""
from __future__ import annotations

from src.config.settings import AppSettings
from src.core.exceptions.database_exception import DatabaseException
from src.core.interfaces.data_provider import IDataProvider
from src.providers.csv.csv_provider import CSVProvider
from src.providers.sqlite.sqlite_provider import SQLiteProvider


def create_provider(settings: AppSettings) -> IDataProvider:
    db_type = settings.db_type.lower()
    if db_type == "sqlite":
        return SQLiteProvider(settings.sqlite_path)
    if db_type == "csv":
        return CSVProvider(settings.csv_dir)
    if db_type == "sqlserver":
        from src.providers.sqlserver.sqlserver_provider import SQLServerProvider

        return SQLServerProvider(
            settings.db_host, settings.db_port, settings.db_name,
            settings.db_user, settings.db_password,
        )
    if db_type == "postgresql":
        from src.providers.postgresql.postgresql_provider import PostgreSQLProvider

        return PostgreSQLProvider(
            settings.db_host, settings.db_port, settings.db_name,
            settings.db_user, settings.db_password,
        )
    raise DatabaseException(f"DB_TYPE tidak dikenal: {settings.db_type}")
'''

    # ---- src/repositories ----
    files["src/repositories/__init__.py"] = _init("Akses data berorientasi kebutuhan domain.")
    files["src/repositories/interfaces/__init__.py"] = _init("Kontrak repository domain.")
    files["src/repositories/interfaces/app1_repository.py"] = r'''"""Kontrak repository App1 (production)."""
from abc import ABC, abstractmethod

import pandas as pd

from src.core.interfaces.repository import IRepository


class IApp1Repository(IRepository):
    @abstractmethod
    def get_production_summary(self) -> pd.DataFrame: ...
'''
    files["src/repositories/interfaces/app2_repository.py"] = r'''"""Kontrak repository App2 (historian)."""
from abc import ABC, abstractmethod

import pandas as pd

from src.core.interfaces.repository import IRepository


class IApp2Repository(IRepository):
    @abstractmethod
    def get_historian_trend(self, tag: str) -> pd.DataFrame: ...
'''
    files["src/repositories/implementations/__init__.py"] = _init("Implementasi repository yang memanggil IDataProvider.")
    files["src/repositories/implementations/app1_repository.py"] = r'''"""Implementasi repository production (App1)."""
from __future__ import annotations

import pandas as pd

from src.core.interfaces.data_provider import IDataProvider
from src.repositories.interfaces.app1_repository import IApp1Repository


class App1Repository(IApp1Repository):
    def __init__(self, provider: IDataProvider) -> None:
        self._provider = provider

    def get_production_summary(self) -> pd.DataFrame:
        # TODO: sesuaikan query dengan skema aktual (docs/data-models/).
        # Contoh: return self._provider.read_query("SELECT ... FROM production")
        return pd.DataFrame(columns=["tanggal", "total"])
'''
    files["src/repositories/implementations/app2_repository.py"] = r'''"""Implementasi repository historian (App2)."""
from __future__ import annotations

import pandas as pd

from src.core.interfaces.data_provider import IDataProvider
from src.repositories.interfaces.app2_repository import IApp2Repository


class App2Repository(IApp2Repository):
    def __init__(self, provider: IDataProvider) -> None:
        self._provider = provider

    def get_historian_trend(self, tag: str) -> pd.DataFrame:
        # TODO: sesuaikan query dengan skema historian aktual.
        return pd.DataFrame(columns=["timestamp", "tag", "value"])
'''

    # ---- src/services ----
    files["src/services/__init__.py"] = _init("Use case dan aturan domain.")
    files["src/services/app1_service.py"] = r'''"""Use case production (App1). Hanya bergantung pada interface repository."""
from __future__ import annotations

import pandas as pd

from src.core.interfaces.service import IService
from src.repositories.interfaces.app1_repository import IApp1Repository


class App1Service(IService):
    def __init__(self, repository: IApp1Repository) -> None:
        self._repository = repository

    def production_summary(self) -> pd.DataFrame:
        return self._repository.get_production_summary()
'''
    files["src/services/app2_service.py"] = r'''"""Use case historian (App2)."""
from __future__ import annotations

import pandas as pd

from src.core.interfaces.service import IService
from src.repositories.interfaces.app2_repository import IApp2Repository


class App2Service(IService):
    def __init__(self, repository: IApp2Repository) -> None:
        self._repository = repository

    def historian_trend(self, tag: str) -> pd.DataFrame:
        return self._repository.get_historian_trend(tag)
'''
    files["src/services/historian_service.py"] = r'''"""Use case historian lintas mode (quality, trend, agregasi)."""
from __future__ import annotations

import pandas as pd

from src.core.interfaces.service import IService
from src.repositories.interfaces.app2_repository import IApp2Repository


class HistorianService(IService):
    def __init__(self, repository: IApp2Repository) -> None:
        self._repository = repository

    def trend(self, tag: str) -> pd.DataFrame:
        return self._repository.get_historian_trend(tag)
'''

    # ---- src/application ----
    files["src/application/__init__.py"] = _init("Lapisan Application & Presentation (Streamlit).")
    files["src/application/bootstrap.py"] = r'''"""Bootstrap: membuat container dan cache resource Streamlit."""
from __future__ import annotations

import streamlit as st

from src.application.container import ApplicationContainer
from src.config.logging import setup_logging
from src.config.settings import load_settings


@st.cache_resource(show_spinner="Menyiapkan container aplikasi...")
def get_container() -> ApplicationContainer:
    settings = load_settings()
    setup_logging(settings.log_level, settings.log_file)
    return ApplicationContainer.build(settings)
'''
    files["src/application/container.py"] = r'''"""Composition root Dependency Injection.

Hanya folder ini (dan bootstrap) yang boleh merakit implementasi konkret.
"""
from __future__ import annotations

from dataclasses import dataclass

from src.config.settings import AppSettings
from src.core.interfaces.data_provider import IDataProvider
from src.providers.factory import create_provider
from src.repositories.implementations.app1_repository import App1Repository
from src.repositories.implementations.app2_repository import App2Repository
from src.services.app1_service import App1Service
from src.services.app2_service import App2Service
from src.services.historian_service import HistorianService


@dataclass
class ApplicationContainer:
    settings: AppSettings
    provider: IDataProvider
    app1_service: App1Service
    app2_service: App2Service
    historian_service: HistorianService

    @classmethod
    def build(cls, settings: AppSettings) -> "ApplicationContainer":
        provider = create_provider(settings)
        provider.connect()
        app1_repo = App1Repository(provider)
        app2_repo = App2Repository(provider)
        return cls(
            settings=settings,
            provider=provider,
            app1_service=App1Service(app1_repo),
            app2_service=App2Service(app2_repo),
            historian_service=HistorianService(app2_repo),
        )
'''
    files["src/application/dashboard.py"] = r'''"""Halaman utama dashboard dan navigasi mode."""
from __future__ import annotations

import streamlit as st

from src.application.app1_mode import render_app1
from src.application.app2_mode import render_app2
from src.application.database_settings import render_database_info


def render_dashboard(container) -> None:
    st.title("📊 {{PROJECT_NAME}}")
    render_database_info(container.settings)
    mode = st.sidebar.radio(
        "Mode Aplikasi",
        ["App 1 — Production", "App 2 — Historian"],
        key="app_mode",
    )
    if mode.startswith("App 1"):
        render_app1(container)
    else:
        render_app2(container)
'''
    files["src/application/app1_mode.py"] = r'''"""Dispatcher mode App1 (production)."""
from __future__ import annotations

import streamlit as st

from src.application.app1_sections.overview import render_overview


def render_app1(container) -> None:
    st.header("App 1 — Production")
    render_overview(container)
'''
    files["src/application/app2_mode.py"] = r'''"""Mode App2 (historian)."""
from __future__ import annotations

import streamlit as st


def render_app2(container) -> None:
    st.header("App 2 — Historian")
    tag = st.text_input("Tag historian", value="TAG-001")
    df = container.historian_service.trend(tag)
    if df.empty:
        st.info("Belum ada data historian. Implementasikan query repository terlebih dahulu.")
    else:
        st.line_chart(df)
'''
    files["src/application/app1_helpers.py"] = r'''"""Helper bersama untuk section App1."""
from __future__ import annotations


def format_number(value: float) -> str:
    """Format angka gaya Indonesia: 1234567 -> 1.234.567."""
    return f"{value:,.0f}".replace(",", ".")
'''
    files["src/application/database_settings.py"] = r'''"""Informasi database aktif pada sidebar (read-only)."""
from __future__ import annotations

import streamlit as st

from src.config.settings import AppSettings


def render_database_info(settings: AppSettings) -> None:
    with st.sidebar.expander("🔌 Database aktif"):
        st.write(f"Tipe: `{settings.db_type}`")
        if settings.db_type == "sqlite":
            st.caption(str(settings.sqlite_path))
        elif settings.db_type == "csv":
            st.caption(str(settings.csv_dir))
        else:
            st.caption(f"{settings.db_host}:{settings.db_port}/{settings.db_name}")
        st.caption("Ganti sumber data melalui .env (DB_TYPE), lalu restart aplikasi.")
'''
    files["src/application/app1_sections/__init__.py"] = _init("Section halaman App1 (production).")
    files["src/application/app1_sections/overview.py"] = r'''"""Section overview production."""
from __future__ import annotations

import streamlit as st

from src.application.app1_helpers import format_number


def render_overview(container) -> None:
    df = container.app1_service.production_summary()
    if df.empty:
        st.info("Belum ada data. Konfigurasikan provider lalu implementasikan repository.")
    st.caption(f"Total baris: {format_number(len(df))}")
    st.dataframe(df)
'''

    # ---- src/components, data, features, indicators, analytics, visualization ----
    files["src/components/__init__.py"] = _init("Komponen UI reusable (menerima data & callback, bukan provider).")
    files["src/components/charts/__init__.py"] = _init("Komponen chart (Plotly / Altair).")
    files["src/components/tables/__init__.py"] = _init("Komponen tabel.")
    files["src/components/filters/__init__.py"] = _init("Komponen filter (tanggal, area, tag).")
    files["src/components/widgets/__init__.py"] = _init("Widget umum (metric card, dsb).")
    files["src/data/__init__.py"] = _init("Kode loading & validasi data (file data runtime ada di <project>/data/).")
    files["src/features/__init__.py"] = _init("Feature engineering.")
    files["src/indicators/__init__.py"] = _init("Indikator domain.")
    files["src/analytics/__init__.py"] = _init("Perhitungan dan algoritma analisis.")
    files["src/visualization/__init__.py"] = _init("Plotly, Altair, dan tabel visualisasi.")

    # ---- src/utils ----
    files["src/utils/__init__.py"] = _init("Fungsi pembantu lintas aplikasi.")
    files["src/utils/dataframe_utils.py"] = r'''"""Helper DataFrame."""
from __future__ import annotations

import pandas as pd


def ensure_dataframe(df) -> pd.DataFrame:
    return df if isinstance(df, pd.DataFrame) else pd.DataFrame(df)


def is_empty(df: pd.DataFrame | None) -> bool:
    return df is None or df.empty
'''
    files["src/utils/helpers.py"] = r'''"""Fungsi pembantu umum."""
from __future__ import annotations

import re


def slugify(text: str) -> str:
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower())
    return text.strip("-")
'''
    files["src/utils/date_utils.py"] = r'''"""Helper tanggal."""
from __future__ import annotations

from datetime import date, timedelta


def default_range(days: int = 7) -> tuple[date, date]:
    end = date.today()
    return end - timedelta(days=days), end
'''

    # ---- tests project ----
    files["tests/conftest.py"] = r'''"""Menambahkan root project ke sys.path agar paket `src` dapat diimpor."""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
'''
    files["tests/test_providers.py"] = r'''"""Integration test provider memakai SQLite temporary."""
from src.providers.sqlite.sqlite_provider import SQLiteProvider


def test_sqlite_provider_roundtrip(tmp_path):
    provider = SQLiteProvider(tmp_path / "test.db")
    provider.connect()
    provider.execute("CREATE TABLE demo (id INTEGER, name TEXT)")
    provider.execute("INSERT INTO demo VALUES (1, 'a')")
    df = provider.read_table("demo")
    assert len(df) == 1
    provider.disconnect()
'''
    files["tests/test_repositories.py"] = r'''"""Unit test repository (placeholder belum memakai provider)."""
import pandas as pd

from src.repositories.implementations.app1_repository import App1Repository
from src.repositories.implementations.app2_repository import App2Repository


def test_app1_repository_placeholder():
    repo = App1Repository(provider=None)
    assert isinstance(repo.get_production_summary(), pd.DataFrame)


def test_app2_repository_placeholder():
    repo = App2Repository(provider=None)
    assert isinstance(repo.get_historian_trend("TAG-001"), pd.DataFrame)
'''
    files["tests/test_services.py"] = r'''"""Unit test service dengan fake repository (stub)."""
import pandas as pd

from src.services.app1_service import App1Service


class _FakeRepo:
    def get_production_summary(self):
        return pd.DataFrame({"total": [10]})


def test_app1_service_meneruskan_data():
    service = App1Service(_FakeRepo())
    assert service.production_summary()["total"].iloc[0] == 10
'''
    files["tests/test_container.py"] = r'''"""Test composition root / bootstrap container."""
from src.application.container import ApplicationContainer
from src.config.settings import AppSettings


def test_container_build(tmp_path):
    settings = AppSettings(sqlite_path=tmp_path / "x.db")
    container = ApplicationContainer.build(settings)
    assert container.app1_service is not None
    assert container.app2_service is not None
    assert container.historian_service is not None
    container.provider.disconnect()
'''
    files["tests/test_architecture.py"] = r'''"""Menjaga batas arsitektur antar lapisan."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_services_tidak_impor_provider():
    for file in (PROJECT_ROOT / "src" / "services").glob("*.py"):
        assert "src.providers" not in file.read_text(encoding="utf-8"), file.name


def test_application_tidak_menulis_sql():
    for file in (PROJECT_ROOT / "src" / "application").rglob("*.py"):
        text = file.read_text(encoding="utf-8").lower()
        assert "select * from" not in text, file.name
'''
    return files


# =============================================================================
# PLAN & EKSEKUSI
# =============================================================================
@dataclass
class Plan:
    files: dict[Path, str]
    keep_dirs: list[Path]
    new_projects: list[str]
    skipped_projects: list[str]


def build_plan(root: Path, ws_name: str, project_names: list[str],
               fill_templates: bool, include_ops: bool) -> Plan:
    today = date.today().isoformat()
    year = date.today().year
    files: dict[Path, str] = {}

    for rel, content in workspace_files().items():
        files[root / rel] = (
            _tokens(content, WORKSPACE_NAME=ws_name, DATE=today, YEAR=year)
            if fill_templates else ""
        )
    keep_dirs = [root / d for d in WORKSPACE_KEEP_DIRS]

    new_projects: list[str] = []
    skipped_projects: list[str] = []
    for name in project_names:
        pdir = root / "projects" / name
        if pdir.exists():
            skipped_projects.append(name)
            continue
        new_projects.append(name)
        for rel, content in project_files().items():
            files[pdir / rel] = (
                _tokens(content, PROJECT_NAME=name, WORKSPACE_NAME=ws_name,
                        DATE=today, YEAR=year)
                if fill_templates else ""
            )
        keep_dirs.extend(pdir / d for d in project_empty_dirs(include_ops))

    return Plan(files, keep_dirs, new_projects, skipped_projects)


def _ensure_dir(path: Path, created: list[Path]) -> None:
    missing: list[Path] = []
    cur = path
    while not cur.exists():
        missing.append(cur)
        cur = cur.parent
    for d in reversed(missing):
        d.mkdir(exist_ok=True)
        created.append(d)


def execute_plan(plan: Plan, root: Path, make_gitkeep: bool, on_progress) -> dict:
    created_files: list[str] = []
    skipped_files: list[str] = []
    created_dirs: list[str] = []
    errors: list[str] = []
    dirs: list[Path] = []

    root_pre_exists = root.exists()
    root.mkdir(parents=True, exist_ok=True)
    if not root_pre_exists:
        created_dirs.append(".")

    tasks = list(plan.files.items())
    total = len(tasks) + len(plan.keep_dirs)
    done = 0

    for path, content in tasks:
        rel = path.relative_to(root).as_posix()
        try:
            if path.exists():
                skipped_files.append(rel)
            else:
                _ensure_dir(path.parent, dirs)
                path.write_text(content, encoding="utf-8")
                created_files.append(rel)
        except OSError as exc:
            errors.append(f"{rel}: {exc}")
        done += 1
        on_progress(done / total, f"Menulis file… {done}/{total}")

    for d in plan.keep_dirs:
        rel = d.relative_to(root).as_posix()
        try:
            _ensure_dir(d, dirs)
            if make_gitkeep and not any(d.iterdir()):
                gk = d / ".gitkeep"
                gk.write_text("", encoding="utf-8")
                created_files.append(gk.relative_to(root).as_posix())
        except OSError as exc:
            errors.append(f"{rel}: {exc}")
        done += 1
        on_progress(done / total, f"Menyiapkan folder… {done}/{total}")

    created_dirs.extend(p.relative_to(root).as_posix() for p in dirs)
    return {
        "root": str(root),
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "created_dirs": sorted(set(created_dirs)),
        "created_files": sorted(created_files),
        "skipped_files": sorted(skipped_files),
        "new_projects": plan.new_projects,
        "skipped_projects": plan.skipped_projects,
        "errors": errors,
    }


# =============================================================================
# PREVIEW TREE
# =============================================================================
def build_tree_text(root_label: str, file_rels: list[str], dir_rels: list[str]) -> str:
    tree: dict = {}

    def insert(parts, is_dir: bool) -> None:
        node = tree
        for i, part in enumerate(parts):
            if not is_dir and i == len(parts) - 1:
                node.setdefault(part, None)
            else:
                if not isinstance(node.get(part), dict):
                    node[part] = {}
                node = node[part]

    for d in dir_rels:
        insert(Path(d).parts, True)
    for f in file_rels:
        insert(Path(f).parts, False)

    lines = [f"{root_label}/"]

    def walk(node: dict, prefix: str) -> None:
        items = sorted(node.items(),
                       key=lambda kv: (0 if isinstance(kv[1], dict) else 1, kv[0].lower()))
        for idx, (name, child) in enumerate(items):
            last = idx == len(items) - 1
            suffix = "/" if isinstance(child, dict) else ""
            lines.append(prefix + ("└── " if last else "├── ") + name + suffix)
            if isinstance(child, dict):
                walk(child, prefix + ("    " if last else "│   "))

    walk(tree, "")
    return "\n".join(lines)


def preview_tree(ws_name: str, sample: str, show_files: bool, include_ops: bool) -> str:
    all_files = list(workspace_files().keys())
    all_files += [f"projects/{sample}/{k}" for k in project_files().keys()]
    dirs = list(WORKSPACE_KEEP_DIRS)
    dirs += [f"projects/{sample}/{d}" for d in project_empty_dirs(include_ops)]
    if show_files:
        return build_tree_text(ws_name, all_files, dirs)
    dirset = set(dirs)
    for f in all_files:
        parts = Path(f).parts
        for i in range(1, len(parts)):
            dirset.add("/".join(parts[:i]))
    return build_tree_text(ws_name, [], sorted(dirset))


# =============================================================================
# UTILITAS UI
# =============================================================================
def suggest_names(existing: set[str], count: int) -> list[str]:
    taken = {n.lower() for n in existing}
    out: list[str] = []
    i = 1
    while len(out) < count:
        cand = f"project{i}"
        if cand not in taken:
            out.append(cand)
            taken.add(cand)
        i += 1
    return out


def open_folder(path: str) -> None:
    try:
        if sys.platform == "win32":
            os.startfile(path)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
    except Exception as exc:
        st.error(f"Tidak dapat membuka folder: {exc}")


def render_report() -> None:
    rep = st.session_state.get("report")
    if not rep:
        return
    st.divider()
    st.subheader("📋 Hasil Generate")
    if rep["errors"]:
        st.warning(f"Selesai dengan {len(rep['errors'])} error — {rep['time']}")
    else:
        msg = (f"✅ Selesai — {len(rep['created_files'])} file baru, "
               f"{len(rep['skipped_files'])} file dipertahankan (tidak ditimpa).")
        if rep["new_projects"]:
            msg += " Project baru: " + ", ".join(rep["new_projects"])
        st.success(msg)
    st.markdown(f"**Lokasi:** `{rep['root']}` &nbsp;•&nbsp; {rep['time']}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Folder dibuat", len(rep["created_dirs"]))
    c2.metric("File dibuat", len(rep["created_files"]))
    c3.metric("File dipertahankan", len(rep["skipped_files"]))
    c4.metric("Project dilewati", len(rep["skipped_projects"]))

    with st.expander(f"📄 File baru ({len(rep['created_files'])})"):
        st.code("\n".join(rep["created_files"]) or "—", language="text")
    with st.expander(f"♻️ File dipertahankan / tidak ditimpa ({len(rep['skipped_files'])})"):
        st.code("\n".join(rep["skipped_files"]) or "—", language="text")
    if rep["skipped_projects"]:
        st.info("Project dilewati (sudah ada): " +
                ", ".join(f"`{n}`" for n in rep["skipped_projects"]))
    if rep["errors"]:
        with st.expander(f"❌ Error ({len(rep['errors'])})", expanded=True):
            for e in rep["errors"]:
                st.error(e)

    proj = rep["new_projects"][0] if rep["new_projects"] else "<nama-project>"
    st.markdown("**Langkah selanjutnya — jalankan aplikasi:**")
    tab_win, tab_nix = st.tabs(["Windows", "Linux / macOS"])
    with tab_win:
        st.code(
            f'cd /d "{rep["root"]}"\n'
            "python -m venv .venv\n"
            ".venv\\Scripts\\activate\n"
            "pip install -r requirements.txt\n"
            f"cd projects\\{proj}\n"
            "pip install -r requirements.txt\n"
            "streamlit run app.py",
            language="bat",
        )
    with tab_nix:
        st.code(
            f'cd "{rep["root"]}"\n'
            "python3 -m venv .venv\n"
            "source .venv/bin/activate\n"
            "pip install -r requirements.txt\n"
            f"cd projects/{proj}\n"
            "pip install -r requirements.txt\n"
            "streamlit run app.py",
            language="bash",
        )

    b1, b2 = st.columns([1, 1])
    if b1.button("📂 Buka folder workspace", help="Berfungsi jika Streamlit berjalan di komputer yang sama"):
        open_folder(rep["root"])
    if b2.button("🧹 Tutup laporan"):
        st.session_state.pop("report", None)
        st.rerun()


# =============================================================================
# APLIKASI STREAMLIT
# =============================================================================
def main() -> None:
    st.set_page_config(page_title="Streamlit Workspace Generator", page_icon="🏗️", layout="wide")
    st.title("🏗️ Streamlit Workspace Generator")
    st.caption("Generate monorepo Streamlit 4 layer: workspace → projects → shared → scripts. "
               "Aman dijalankan berulang — file yang sudah ada tidak ditimpa.")

    with st.sidebar:
        st.header("⚙️ Opsi")
        fill_templates = st.checkbox(
            "Isi file dengan template awal", value=True,
            help="Jika dimatikan, file dibuat kosong (struktur saja).",
        )
        make_gitkeep = st.checkbox("Buat .gitkeep untuk folder kosong", value=True)
        include_ops = st.checkbox(
            "Sertakan folder operasional project (logs/origin/tools)", value=True,
        )
        st.divider()
        st.markdown(
            "**Aturan generator**\n"
            "- ♻️ File yang sudah ada **tidak ditimpa**\n"
            "- 📦 Project bernama sama **dilewati**\n"
            "- ➕ Struktur utama yang hilang akan dilengkapi\n"
            "- 🧩 Setiap project: `app.py`, `src/`, `docs/`, `tests/`, `data/`"
        )
        st.caption(f"v{APP_VERSION} • dependency generator: hanya `streamlit`")

    # ---- 1. Lokasi workspace ----
    st.subheader("📍 Lokasi Workspace")
    c1, c2 = st.columns([3, 1])
    parent_str = c1.text_input(
        "Folder lokal tempat workspace disimpan",
        value=str(Path.cwd()),
        help=r"Contoh: D:\Workspace atau /home/user/dev atau ./output",
    )
    ws_name = c2.text_input("Nama workspace", value="streamlit-workspace").strip()

    errors: list[str] = []
    parent: Path | None = None
    if not parent_str.strip():
        errors.append("Lokasi folder lokal wajib diisi.")
    else:
        try:
            parent = Path(parent_str.strip()).expanduser().resolve()
            if parent.exists() and not parent.is_dir():
                errors.append("Lokasi yang diisi bukan folder.")
        except (OSError, ValueError) as exc:
            errors.append(f"Path tidak valid: {exc}")
    if not NAME_RE.fullmatch(ws_name):
        errors.append("Nama workspace tidak valid (huruf/angka, `-`, `_`, tanpa spasi).")

    root: Path | None = parent / ws_name if parent else None
    workspace_exists = False
    existing_projects: list[str] = []
    if root is not None:
        st.markdown(f"**Lokasi lengkap:** `{root}`")
        if root.exists() and root.is_dir():
            workspace_exists = any(root.iterdir())
            pdir = root / "projects"
            if pdir.is_dir():
                existing_projects = sorted(p.name for p in pdir.iterdir() if p.is_dir())
        if workspace_exists:
            st.info("♻️ **Workspace terdeteksi.** Struktur lama dipertahankan — file yang sudah "
                    "ada tidak ditimpa; hanya file/project yang belum ada yang ditambahkan "
                    "ke `projects/`.")
            if existing_projects:
                with st.expander(f"📦 Project yang sudah ada ({len(existing_projects)})"):
                    st.markdown(", ".join(f"`{n}`" for n in existing_projects))
        else:
            st.success("🆕 Workspace baru akan dibuat lengkap (Layer 1–4).")

    st.divider()

    # ---- 2. Jumlah & nama project ----
    st.subheader("📦 Konfigurasi Project")
    n = int(st.number_input(
        "Jumlah project", min_value=0, max_value=20, value=1, step=1,
        help="Isi 0 jika hanya ingin membuat/melengkapi struktur utama workspace.",
    ))
    names: list[str] = []
    if n > 0:
        st.markdown("**Nama project** — muncul otomatis sesuai jumlah di atas:")
        defaults = suggest_names(set(existing_projects), n)
        cols = st.columns(2)
        for i in range(n):
            with cols[i % 2]:
                name = st.text_input(
                    f"Nama project {i + 1}", value=defaults[i], key=f"proj_name_{i}"
                ).strip()
                names.append(name)
                if name and not NAME_RE.fullmatch(name):
                    st.caption("⚠️ Nama tidak valid (huruf/angka, `-`, `_`, tanpa spasi).")
                elif name and root is not None and (root / "projects" / name).exists():
                    st.caption("ℹ️ Sudah ada — akan dilewati (tidak diubah).")

    for i, name in enumerate(names):
        if not name:
            errors.append(f"Nama project {i + 1} masih kosong.")
        elif not NAME_RE.fullmatch(name):
            errors.append(f"Nama project {i + 1} ('{name}') tidak valid.")
    lowered = [x.lower() for x in names if x]
    dups = sorted({x for x in lowered if lowered.count(x) > 1})
    if dups:
        errors.append("Nama project duplikat: " + ", ".join(dups))

    # ---- 3. Rencana (live summary) ----
    plan: Plan | None = None
    valid_names = [x for x in names if x and NAME_RE.fullmatch(x)]
    if root is not None and not errors:
        plan = build_plan(root, ws_name, valid_names, fill_templates, include_ops)
        new_files = sum(1 for p in plan.files if not p.exists())
        kept_files = len(plan.files) - new_files
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("File akan dibuat", new_files)
        m2.metric("File dipertahankan", kept_files)
        m3.metric("Project baru", len(plan.new_projects))
        m4.metric("Project dilewati", len(plan.skipped_projects))

    with st.expander("🌳 Preview struktur"):
        show_files = st.toggle("Tampilkan file (selain folder)", value=False)
        sample = valid_names[0] if valid_names else (
            existing_projects[0] if existing_projects else "project1")
        st.code(preview_tree(ws_name or "streamlit-workspace", sample, show_files, include_ops),
                language="text")
        st.caption("Semua project baru mengikuti pola yang sama. "
                   "File yang sudah ada tidak akan diubah.")

    # ---- 4. Eksekusi ----
    for e in errors:
        st.error(e)
    label = "➕ Tambah / Lengkapi Struktur" if workspace_exists else "🚀 Generate Workspace"
    if st.button(label, type="primary", width="stretch",
                 disabled=bool(errors) or plan is None or root is None):
        try:
            bar = st.progress(0.0, text="Memulai…")
            if plan is None or root is None:
                st.error("Workspace belum siap untuk dibuat.")
                return
            report = execute_plan(
                plan, root, make_gitkeep,
                lambda frac, txt: bar.progress(min(frac, 1.0), text=txt),
            )
            st.session_state["report"] = report
            st.rerun()
        except OSError as exc:
            st.error(f"Gagal membuat workspace: {exc}")

    render_report()


if __name__ == "__main__":
    main()
