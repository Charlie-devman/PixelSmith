
import json
import sqlite3
import uuid
import zipfile

from datetime import datetime, timezone
from pathlib import Path

from PySide6.QtCore import QStandardPaths
from PySide6.QtGui import QImage


class GalleryStore:

    FORMAT_VERSION = 1
    MAX_ARCHIVE_SIZE = 500 * 1024 * 1024
    MAX_ARTWORKS = 10000

    def __init__(self, database_path=None):

        if database_path is None:
            app_data = Path(
                QStandardPaths.writableLocation(
                    QStandardPaths.StandardLocation.AppDataLocation
                )
            )

            storage_dir = app_data / "gallery"
            database_path = storage_dir / "gallery.db"

        self.database_path = Path(database_path)
        self.image_directory = self.database_path.parent / "images"

        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.image_directory.mkdir(parents=True, exist_ok=True)

        self.initialise_database()

    def connect(self):
        return sqlite3.connect(self.database_path)

    def initialise_database(self):

        with self.connect() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS artworks (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    image_filename TEXT NOT NULL,
                    algorithm TEXT NOT NULL,
                    seed INTEGER NOT NULL,
                    complexity INTEGER NOT NULL,
                    symmetry INTEGER NOT NULL,
                    palette TEXT NOT NULL
                )
            """)

    def save_artwork(
        self,
        name,
        image,
        algorithm,
        seed,
        complexity,
        symmetry,
        palette,
    ):

        name = name.strip()

        if not name:
            raise ValueError("Artwork name cannot be empty.")

        if image is None or image.isNull():
            raise ValueError("Cannot save an empty image.")

        artwork_id = uuid.uuid4().hex
        filename = f"{artwork_id}.png"
        image_path = self.image_directory / filename

        if not image.save(str(image_path), "PNG"):
            raise OSError("Could not save artwork image.")

        created_at = datetime.now(timezone.utc).isoformat()

        try:
            with self.connect() as connection:

                connection.execute(
                    """
                    INSERT INTO artworks (
                        id, name, created_at, image_filename,
                        algorithm, seed, complexity, symmetry, palette
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        artwork_id,
                        name,
                        created_at,
                        filename,
                        algorithm,
                        seed,
                        complexity,
                        symmetry,
                        palette,
                    ),
                )

        except Exception:
            image_path.unlink(missing_ok=True)
            raise

        return artwork_id

    def get_artworks(self):

        with self.connect() as connection:

            connection.row_factory = sqlite3.Row

            rows = connection.execute(
                """
                SELECT *
                FROM artworks
                ORDER BY created_at DESC
                """
            ).fetchall()

        return [dict(row) for row in rows]

    def load_image(self, artwork_id):

        with self.connect() as connection:

            row = connection.execute(
                """
                SELECT image_filename
                FROM artworks
                WHERE id = ?
                """,
                (artwork_id,),
            ).fetchone()

        if row is None:
            return None

        image_path = self.image_directory / row[0]

        if not image_path.is_file():
            return None

        image = QImage(str(image_path))

        return image if not image.isNull() else None

    def delete_artwork(self, artwork_id):

        with self.connect() as connection:

            row = connection.execute(
                """
                SELECT image_filename
                FROM artworks
                WHERE id = ?
                """,
                (artwork_id,),
            ).fetchone()

            if row is None:
                return False

            connection.execute(
                "DELETE FROM artworks WHERE id = ?",
                (artwork_id,),
            )

        image_path = self.image_directory / row[0]
        image_path.unlink(missing_ok=True)

        return True

    # GALLERY EXPORT

    def export_gallery(self, archive_path):

        archive_path = Path(archive_path)
        artworks = self.get_artworks()

        manifest = {
            "format_version": self.FORMAT_VERSION,
            "application": "PixelSmith",
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "artworks": [],
        }

        images = []

        for artwork in artworks:

            image = self.load_image(artwork["id"])

            if image is None:
                raise ValueError(
                    f'Artwork image is missing: {artwork["name"]}'
                )

            filename = f'{artwork["id"]}.png'
            image_path = self.image_directory / artwork["image_filename"]

            manifest["artworks"].append({
                "id": artwork["id"],
                "name": artwork["name"],
                "created_at": artwork["created_at"],
                "algorithm": artwork["algorithm"],
                "seed": artwork["seed"],
                "complexity": artwork["complexity"],
                "symmetry": artwork["symmetry"],
                "palette": artwork["palette"],
                "image": filename,
            })

            images.append((filename, image_path))

        archive_path.parent.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(
            archive_path,
            "w",
            compression=zipfile.ZIP_DEFLATED,
        ) as archive:

            archive.writestr(
                "manifest.json",
                json.dumps(manifest, indent=2),
            )

            for filename, image_path in images:
                archive.write(image_path, f"images/{filename}")

        return len(artworks)

    # SHARED IMPORT VALIDATION

    def _validate_gallery_archive(self, archive_path):

        archive_path = Path(archive_path)

        if not archive_path.is_file():
            raise FileNotFoundError("Gallery archive does not exist.")

        if archive_path.stat().st_size > self.MAX_ARCHIVE_SIZE:
            raise ValueError("Gallery archive is too large.")

        try:
            with zipfile.ZipFile(archive_path, "r") as archive:

                entries = archive.infolist()

                if len(entries) > self.MAX_ARTWORKS + 1:
                    raise ValueError(
                        "Gallery archive contains too many files."
                    )

                if any(
                    info.file_size > self.MAX_ARCHIVE_SIZE
                    for info in entries
                ):
                    raise ValueError(
                        "Gallery archive contains an oversized file."
                    )

                total_size = sum(info.file_size for info in entries)

                if total_size > self.MAX_ARCHIVE_SIZE:
                    raise ValueError(
                        "Gallery archive expands beyond the size limit."
                    )

                if any(
                    info.filename.startswith("/")
                    or ".." in Path(info.filename).parts
                    or "\\" in info.filename
                    or info.is_dir()
                    for info in entries
                ):
                    raise ValueError(
                        "Gallery archive contains invalid file paths."
                    )

                names = [info.filename for info in entries]

                if len(names) != len(set(names)):
                    raise ValueError(
                        "Gallery archive contains duplicate filenames."
                    )

                if "manifest.json" not in names:
                    raise ValueError("Gallery archive has no manifest.")

                manifest = json.loads(archive.read("manifest.json"))

                if not isinstance(manifest, dict):
                    raise ValueError("Invalid gallery manifest.")

                if manifest.get("format_version") != self.FORMAT_VERSION:
                    raise ValueError(
                        "Unsupported gallery archive version."
                    )

                artworks = manifest.get("artworks")

                if not isinstance(artworks, list):
                    raise ValueError(
                        "Invalid artwork list in manifest."
                    )

                if len(artworks) > self.MAX_ARTWORKS:
                    raise ValueError("Gallery contains too many artworks.")

                validated = []
                seen_ids = set()

                required_fields = {
                    "id", "name", "created_at", "algorithm",
                    "seed", "complexity", "symmetry", "palette", "image",
                }

                expected_files = {"manifest.json"}

                for artwork in artworks:

                    if not isinstance(artwork, dict):
                        raise ValueError("Invalid artwork entry.")

                    if not required_fields.issubset(artwork):
                        raise ValueError("Artwork metadata is incomplete.")

                    artwork_id = artwork["id"]

                    if (
                        not isinstance(artwork_id, str)
                        or len(artwork_id) != 32
                        or any(
                            char not in "0123456789abcdef"
                            for char in artwork_id
                        )
                    ):
                        raise ValueError("Invalid artwork ID.")

                    if artwork_id in seen_ids:
                        raise ValueError("Duplicate artwork IDs in archive.")

                    seen_ids.add(artwork_id)

                    if (
                        not isinstance(artwork["name"], str)
                        or not artwork["name"].strip()
                        or not isinstance(artwork["algorithm"], str)
                        or not isinstance(artwork["palette"], str)
                        or not isinstance(artwork["created_at"], str)
                    ):
                        raise ValueError("Invalid artwork metadata.")

                    for field in ("seed", "complexity", "symmetry"):
                        if (
                            isinstance(artwork[field], bool)
                            or not isinstance(artwork[field], int)
                        ):
                            raise ValueError(
                                f"Invalid artwork setting: {field}"
                            )

                    if not 1 <= artwork["complexity"] <= 10:
                        raise ValueError("Invalid complexity value.")

                    if not 1 <= artwork["symmetry"] <= 12:
                        raise ValueError("Invalid symmetry value.")

                    try:
                        datetime.fromisoformat(artwork["created_at"])
                    except ValueError:
                        raise ValueError(
                            "Invalid artwork creation date."
                        )

                    expected_image = f"{artwork_id}.png"

                    if artwork["image"] != expected_image:
                        raise ValueError(
                            "Invalid artwork image reference."
                        )

                    image_member = f"images/{expected_image}"
                    expected_files.add(image_member)

                    if image_member not in names:
                        raise ValueError(
                            f"Missing image for {artwork['name']}."
                        )

                    image_data = archive.read(image_member)

                    if (
                        not image_data
                        or len(image_data) > self.MAX_ARCHIVE_SIZE
                    ):
                        raise ValueError("Invalid image file.")

                    image = QImage.fromData(image_data)

                    if image.isNull():
                        raise ValueError(
                            f"Invalid image: {artwork['name']}"
                        )

                    validated.append((artwork, image_data))

                if set(names) != expected_files:
                    raise ValueError(
                        "Gallery archive contains unexpected files."
                    )

                return validated

        except zipfile.BadZipFile:
            raise ValueError(
                "This is not a valid gallery ZIP archive."
            )

        except json.JSONDecodeError:
            raise ValueError("Gallery manifest is damaged.")

    # IMPORT PREVIEW

    def preview_import(self, archive_path):

        validated = self._validate_gallery_archive(archive_path)

        with self.connect() as connection:

            existing_ids = {
                row[0]
                for row in connection.execute(
                    "SELECT id FROM artworks"
                ).fetchall()
            }

        imported = sum(
            1 for artwork, _ in validated
            if artwork["id"] not in existing_ids
        )

        skipped = len(validated) - imported

        return {
            "total": len(validated),
            "imported": imported,
            "skipped": skipped,
            "artworks": [
                {
                    "id": artwork["id"],
                    "name": artwork["name"],
                    "algorithm": artwork["algorithm"],
                    "palette": artwork["palette"],
                    "already_exists": artwork["id"] in existing_ids,
                }
                for artwork, _ in validated
            ],
        }

    # GALLERY IMPORT

    def import_gallery(self, archive_path):

        validated = self._validate_gallery_archive(archive_path)

        imported = 0
        skipped = 0
        created_files = []

        try:
            with self.connect() as connection:

                for artwork, image_data in validated:

                    artwork_id = artwork["id"]
                    filename = f"{artwork_id}.png"
                    image_path = self.image_directory / filename

                    exists = connection.execute(
                        "SELECT 1 FROM artworks WHERE id = ?",
                        (artwork_id,),
                    ).fetchone()

                    if exists:
                        skipped += 1
                        continue

                    if image_path.exists():
                        raise ValueError(
                            "An unexpected image file already exists."
                        )

                    image_path.write_bytes(image_data)
                    created_files.append(image_path)

                    connection.execute(
                        """
                        INSERT INTO artworks (
                            id, name, created_at, image_filename,
                            algorithm, seed, complexity, symmetry, palette
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            artwork_id,
                            artwork["name"],
                            artwork["created_at"],
                            filename,
                            artwork["algorithm"],
                            artwork["seed"],
                            artwork["complexity"],
                            artwork["symmetry"],
                            artwork["palette"],
                        ),
                    )

                    imported += 1

        except Exception:
            for image_path in created_files:
                image_path.unlink(missing_ok=True)
            raise

        return {
            "imported": imported,
            "skipped": skipped,
        }
