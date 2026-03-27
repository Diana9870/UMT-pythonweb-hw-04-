import argparse
import asyncio
import logging
from pathlib import Path
import shutil

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


async def copy_file(file_path: Path, output_folder: Path):
    """Асинхронне копіювання файлу у відповідну папку за розширенням"""
    try:
        extension = file_path.suffix.lower().lstrip('.')
        if not extension:
            extension = "no_extension"

        target_folder = output_folder / extension
        target_folder.mkdir(parents=True, exist_ok=True)

        target_path = target_folder / file_path.name

        loop = asyncio.get_running_loop()
        await loop.run_in_executor(
            None,
            shutil.copy2,
            file_path,
            target_path
        )

        logger.info(f"Скопійовано: {file_path} -> {target_path}")

    except Exception as e:
        logger.error(f"Помилка копіювання {file_path}: {e}")


async def read_folder(source_folder: Path, output_folder: Path):
    """Рекурсивне асинхронне читання папки"""
    tasks = []

    try:
        for item in source_folder.iterdir():
            if item.is_dir():
                tasks.append(read_folder(item, output_folder))
            elif item.is_file():
                tasks.append(copy_file(item, output_folder))

        await asyncio.gather(*tasks)

    except Exception as e:
        logger.error(f"Помилка читання папки {source_folder}: {e}")


def validate_path(path_str: str) -> Path:
    """Перевірка коректності шляху"""
    path = Path(path_str)

    if not path.exists():
        raise argparse.ArgumentTypeError(f"Шлях не існує: {path}")

    if not path.is_dir():
        raise argparse.ArgumentTypeError(f"Це не папка: {path}")

    return path


def main():
    parser = argparse.ArgumentParser(
        description="Асинхронне сортування файлів за розширенням"
    )

    parser.add_argument(
        "source",
        type=validate_path,
        help="Шлях до вихідної папки"
    )

    parser.add_argument(
        "output",
        type=str,
        help="Шлях до цільової папки"
    )

    args = parser.parse_args()

    source_folder = args.source
    output_folder = Path(args.output)

    output_folder.mkdir(parents=True, exist_ok=True)

    try:
        asyncio.run(read_folder(source_folder, output_folder))
    except Exception as e:
        logger.error(f"Критична помилка: {e}")


if __name__ == "__main__":
    main()
