import json
from pathlib import Path

BASE_PATH = Path(__file__).parent


def clean_text(value: str):
    return "".join(
        "\uFFFD"
        if 0xD800 <= ord(char) <= 0xDFFF
        else char
        for char in value
    )


def clean_json_data(data):
    if isinstance(data, str):
        return clean_text(data)

    if isinstance(data, list):
        return [
            clean_json_data(item)
            for item in data
        ]

    if isinstance(data, dict):
        return {
            clean_json_data(key): clean_json_data(value)
            for key, value in data.items()
        }

    return data


def load_json(filename: str):
    path = BASE_PATH / filename

    if not path.exists():
        save_json(filename, [])

    with open(path, "r", encoding="utf-8", errors="replace") as file:
        return clean_json_data(json.load(file))


def save_json(filename: str, data):
    path = BASE_PATH / filename
    temp_path = path.with_suffix(path.suffix + ".tmp")
    data = clean_json_data(data)

    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")
    temp_path.replace(path)


def append_json_record(filename: str, record):
    data = load_json(filename)
    data.append(record)
    save_json(filename, data)
    return record


def clean_all_json_files():
    for path in BASE_PATH.glob("*.json"):
        data = load_json(path.name)
        save_json(path.name, data)
