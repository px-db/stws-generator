# stws-generator
Streamlit Workspace Generator

```teks
streamlit-workspace/        # Layer 1 : Mengelola konfigurasi, dependency bersama, standar pengembangan, dan dokumentasi keseluruhan.
│
├── README.md
├── CHANGELOG.md
├── LICENSE
├── .gitignore
├── .editorconfig
│
├── pyproject.toml
├── requirements.txt
├── environment.yml
│
├── .env.example
│
├── .streamlit/
│   └── config.toml
│
├── docs/
│   ├── README.md
│   ├── architecture/
│   │   ├── overview.md
│   │   ├── system-architecture.md
│   │   └── folder-structure.md
│   │
│   ├── standards/
│   │   ├── coding-standard.md
│   │   ├── naming-convention.md
│   │   └── documentation-standard.md
│   │
│   ├── guides/
│   │   ├── installation.md
│   │   ├── development.md
│   │   └── deployment.md
│   │
│   └── adr/
│       └── README.md
│
├── projects/        # Layer 2 : Setiap aplikasi Streamlit berdiri sendiri, memiliki app.py, src/, docs/, tests/, dan kebutuhan datanya sendiri.
│   │
│   ├── project1/
│   │   ├── README.md
│   │   ├── app.py
│   │   ├── requirements.txt
│   │   │
│   │   ├── docs/
│   │   │   ├── architecture/
│   │   │   ├── application/
│   │   │   ├── concepts/
│   │   │   ├── conventions/
│   │   │   ├── data-models/
│   │   │   ├── decisions/
│   │   │   ├── interfaces/
│   │   │   ├── prompt/
│   │   │   ├── providers/
│   │   │   ├── repositories/
│   │   │   ├── roadmap/
│   │   │   ├── services/
│   │   │   ├── streamlit/
│   │   │   ├── testing/
│   │   │   ├── workflows/
│   │   │   ├── implementation-status.md
│   │   │   ├── index.md
│   │   │   ├── log.md
│   │   │   ├── project-structure.md
│   │   │   ├── overview.md
│   │   │   ├── methodology.md
│   │   │   └── user-guide.md
│   │   │
│   │   ├── src/
│   │   │   ├── __init__.py
│   │   │   ├── application/
│   │   │   ├── components/
│   │   │   ├── config/
│   │   │   ├── core/
│   │   │   ├── data/
│   │   │   ├── providers/
│   │   │   ├── repositories/
│   │   │   ├── services/
│   │   │   ├── features/
│   │   │   ├── indicators/
│   │   │   ├── analytics/
│   │   │   ├── visualization/
│   │   │   └── utils/
│   │   │
│   │   ├── tests/
│   │   ├── data/
│   │   │   ├── raw/
│   │   │   ├── processed/
│   │   │   └── external/
│   │   │
│   │   ├── models/
│   │   ├── notebooks/
│   │   ├── assets/
│   │   └── .streamlit/
│   │       └── config.toml
│   │
│   ├── project2/
│   │
│   └── project3/
│
├── shared/  # Layer 3 : Menyimpan komponen yang dapat digunakan lintas project, seperti database connection, logging, configuration, dan utilities.
│   ├── README.md
│   └── src/
│       └── common/
│           ├── __init__.py
│           ├── database/
│           ├── logging/
│           ├── configuration/
│           ├── exceptions/
│           └── utilities/
│
├── scripts/  # Layer 4 : Menangani instalasi, menjalankan aplikasi, maintenance, dan otomatisasi.
│   ├── setup.sh
│   ├── setup.bat
│   ├── run-project.sh
│   └── run-project.bat
│
├── tests/
│   └── shared/
│
├── tools/ 
│
└── .github/
    └── workflows/
        └── tests.yml
```

# Detail dari folder /projects/project1/docs/

Struktur `/projects/project1/docs/` merepresentasikan:

- konsep teknis;
- arsitektur;
- kontrak interface;
- implementasi komponen;
- workflow;
- keputusan dan roadmap;
- status implementasi.

## `docs/architecture/`

Dokumentasi struktur sistem: system architecture, layered architecture, Dependency Injection, dan application lifecycle.

## `docs/application/`

Dokumentasi ApplicationContainer, konfigurasi, halaman Office Area, registrasi page, dan arsitektur Streamlit.

## `docs/concepts/`

Konsep lintas implementasi, misalnya Clean Architecture, Repository Pattern, Factory Pattern, OOP, SOLID, dan Data Provider Pattern.

## `docs/conventions/`

Standar coding, nama, error handling, logging, dan testing.

## `docs/data-models/`

Deskripsi model atau skema domain, termasuk CentralDB RTS, production, dan historian.

## `docs/decisions/`

Architecture Decision Records. Setiap keputusan menjelaskan konteks, alternatif, keputusan, dan konsekuensi.

## `docs/interfaces/`

Kontrak IDataProvider, IQueryProvider, IRepository, Service, dan interface provider lain.

## `docs/prompt/`

Spesifikasi kebutuhan proyek dan source prompt yang menjadi dasar implementasi.

## `docs/providers/`

Dokumentasi factory serta implementasi provider SQLite, CSV, SQL Server, dan PostgreSQL.

## `docs/repositories/`

Dokumentasi Repository production, historian, dan Office Area beserta responsibility-nya.

## `docs/services/`

Dokumentasi service production, historian, quality, dan Office Area.

## `docs/streamlit/`

Panduan khusus penggunaan Streamlit yang mendukung implementasi halaman dan widget.

## `docs/testing/`

Standar unit, integration, dan provider testing.

## `docs/workflows/`

Alur operasional dan pengembangan, seperti startup aplikasi, switch database, penambahan provider, penambahan aplikasi, dan data access default.

## `docs/roadmap/`

Rencana integrasi industri masa depan dan peningkatan arsitektur.

## `docs/implementation-status.md`

Status implementasi, fitur selesai, pendukung yang tersedia, dan pekerjaan yang masih perlu dilengkapi.

## `docs/index.md`

Indeks utama knowledge base. File ini adalah frontmatter root OKF dan navigasi utama seluruh konsep.[^docs-index]

## `docs/log.md`

Riwayat perubahan knowledge base. Entri disusun menurut tanggal dan memuat ringkasan penambahan atau perubahan dokumentasi.

## `docs/project-structure.md`

Dokumen ini. Digunakan untuk memahami struktur repository dan tempat menambah source code maupun dokumentasi.

# Detail dari /projects/project1/src/

```teks
projects/project1/src/ 
│
├── config/
│   ├── settings.py
│   ├── database.py
│   └── logging.py
│
├── core/
│   ├── interfaces/
│   │   ├── data_provider.py
│   │   ├── repository.py
│   │   └── service.py
│   │
│   ├── exceptions/
│   │   └── database_exception.py
│   │
│   └── models/
│       ├── database.py
│       └── historian.py
│
├── providers/
│   ├── base/
│   │   └── sqlalchemy_provider.py
│   │
│   ├── sqlserver/
│   │   └── sqlserver_provider.py
│   │
│   ├── postgresql/
│   │   └── postgresql_provider.py
│   │
│   ├── sqlite/
│   │   └── sqlite_provider.py
│   │
│   ├── csv/
│   │   └── csv_provider.py
│   │
│   └── factory.py
│
├── repositories/
│   ├── interfaces/
│   │   ├── app1_repository.py
│   │   └── app2_repository.py
│   │
│   └── implementations/
│       ├── app1_repository.py
│       └── app2_repository.py
│
├── services/
│   ├── app1_service.py
│   ├── app2_service.py
│   └── historian_service.py
│
├── application/
│   ├── app1_sections/
│   ├── dashboard.py
│   ├── bootstrap.py
│   ├── container.py
│   ├── app1_mode.py
│   ├── app2_mode.py
│   └── database_settings.py
│
├── components/
│   ├── charts/
│   ├── tables/
│   ├── filters/
│   └── widgets/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── external/
│
├── models/
│
├── notebooks/
│
├── assets/
│   ├── images/
│   └── styles/
│
├── .streamlit/
│   └── config.toml
│
├── utils/
│   ├── dataframe_utils.py
│   ├── helpers.py
│   └── date_utils.py
│
└── tests/
    ├── test_providers.py
    ├── test_repositories.py
    └── test_services.py
```

| Direktori        | Tanggung jawab                     |
| ---------------- | ---------------------------------- |
| `config/`        | Konfigurasi aplikasi               |
| `data/`          | Loading, validation, repository    |
| `features/`      | Feature engineering                |
| `analytics/`     | Perhitungan dan algoritma analisis |
| `visualization/` | Plotly, Altair, tabel              |
| `services/`      | Business logic dan orkestrasi      |
| `utils/`         | Fungsi pendukung                   |

## `application/`

Lapisan Application dan Presentation. Folder ini berisi:

- `bootstrap.py` untuk membuat container dan cache resource;
- `container.py` sebagai composition root Dependency Injection;
- modul rendering halaman dan sidebar Streamlit; app1 memakai `app1_mode.py` sebagai dispatcher, skrip section di `app1_sections/`, dan helper bersama di `app1_helpers.py`.

Halaman dalam folder ini boleh memanggil Service melalui container, tetapi tidak boleh membuat koneksi database atau menulis SQL.

## `components/`

Komponen UI yang dapat dipakai ulang, misalnya chart, filter, tabel, dan widget. Komponen sebaiknya menerima data dan callback yang dibutuhkan, bukan mengelola provider atau Repository.

## `config/`

Pemuatan dan pengelolaan konfigurasi runtime.

- `settings.py` memuat `config.toml`, environment variable, database aktif, dan konfigurasi koneksi.
- `logging.py` mengatur format atau target logging.

## `core/`

Abstraction dan primitive yang menjadi dasar lapisan lain.

- `interfaces/` berisi kontrak provider, Repository, dan Service;
- `exceptions/` berisi exception domain atau koneksi;
- `models/` berisi model production dan historian.

Layer atas bergantung pada interface di folder ini, bukan pada implementasi vendor.

## `services/`

Use case dan aturan domain. Service menerima Repository interface melalui konstruktor dan tidak boleh mengimpor provider konkret atau membuat engine.

## `repositories/`

Akses data yang berorientasi pada kebutuhan domain.

- `interfaces/` berisi kontrak domain Repository;
- `implementations/` berisi implementasi yang memanggil `IDataProvider`.

Repository mengetahui kebutuhan query dan nama data domain, tetapi tidak merender Streamlit dan tidak mengelola lifecycle provider secara mandiri.

## `providers/`

Implementasi adapter terhadap sumber data.

- `base/` berisi implementasi bersama berbasis SQLAlchemy;
- `csv/`, `sqlite/`, `sqlserver/`, dan `postgresql/` berisi implementasi atau wrapper vendor;
- `factory.py` memilih provider berdasarkan konfigurasi.

Provider bertanggung jawab pada koneksi, pembacaan, eksekusi, dan pelepasan resource.

## `utils/`

Fungsi pembantu lintas aplikasi yang tidak memiliki responsibility sebagai domain Service, Repository, atau komponen UI. Contohnya helper DataFrame dan tanggal.

## `tests/`

Pengujian otomatis project.

Folder ini memuat pengujian application container, bootstrap, navigation provider, Repository, Service, schema conversion, dan batas arsitektur.

Urutan pengujian umum adalah:

- unit test memakai stub atau mock;
- integration test memakai SQLite atau temporary CSV;
- pengujian provider memakai konfigurasi test;
- pengujian arsitektur memeriksa larangan dependency antar lapisan.

# Folder data dan operasional

## `data/`

Database atau data lokal yang digunakan fallback atau pengujian.

File data runtime sebaiknya diperlakukan sebagai data environment, bukan sebagai source credential atau source code.

## `logs/`

Output logging aplikasi, misalnya `rsms.log`. Log merupakan data operasional dan tidak boleh dijadikan tempat menyimpan credential.

## `origin/`

Aset asal, dokumentasi legacy, schema, dan hasil decompile yang menjadi referensi atau bahan migrasi. Folder ini sebaiknya tidak diperlakukan sebagai source code runtime utama.

## `tools/`

Utilitas operasional, termasuk konversi schema dan browser SQLite. Tool dapat menjalankan proses terpisah tetapi tidak boleh menjadi jalur tersembunyi untuk mengakses database dari Presentation.
