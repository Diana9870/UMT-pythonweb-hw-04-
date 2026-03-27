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
    """Копіює файл у папку відповідно до його розширення"""
    try:
        extension = file_path.suffix.lower().lstrip(".")
        if not extension:
            extension = "no_extension"

        target_dir = output_folder / extension
        target_dir.mkdir(parents=True, exist_ok=True)

        target_path = target_dir / file_path.name

        loop = asyncio.get_running_loop()
        await loop.run_in_executor(
            None,
            shutil.copy2,
            file_path,
            target_path
        )

        logger.info(f"[COPIED] {file_path} -> {target_path}")

    except Exception as e:
        logger.error(f"[ERROR COPY] {file_path}: {e}")

async def read_folder(source_folder: Path, output_folder: Path):
    """Рекурсивно читає папки і створює задачі"""
    tasks = []

    try:
        for item in source_folder.iterdir():
            if item.is_dir():
                tasks.append(asyncio.create_task(
                    read_folder(item, output_folder)
                ))

            elif item.is_file():
                tasks.append(asyncio.create_task(
                    copy_file(item, output_folder)
                ))

        if tasks:
            await asyncio.gather(*tasks)

    except Exception as e:
        logger.error(f"[ERROR READ] {source_folder}: {e}")

def validate_source(path_str: str) -> Path:
    path = Path(path_str)

    if not path.exists():
        raise argparse.ArgumentTypeError(f"Path does not exist: {path}")

    if not path.is_dir():
        raise argparse.ArgumentTypeError(f"Not a directory: {path}")

    return path

def main():
    parser = argparse.ArgumentParser(
        description="Async file sorter by extension"
    )

    parser.add_argument(
        "source",
        type=validate_source,
        help="Source folder path"
    )

    parser.add_argument(
        "output",
        type=Path,
        help="Output folder path"
    )

    args = parser.parse_args()

    source_folder = args.source
    output_folder = args.output

    output_folder.mkdir(parents=True, exist_ok=True)

    logger.info(f"[START] Source: {source_folder}")
    logger.info(f"[START] Output: {output_folder}")

    try:
        asyncio.run(read_folder(source_folder, output_folder))
    except Exception as e:
        logger.critical(f"[CRITICAL] {e}")

    logger.info("[DONE]")


if __name__ == "__main__":
    main()
