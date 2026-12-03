import argparse
import json
from pathlib import Path
import sys


def load(path):
    if not path.exists():
        return {"next_id": 1, "tasks": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or type(data.get("next_id")) is not int or data["next_id"] < 1 or not isinstance(data.get("tasks"), list):
        raise ValueError("Некоректна структура JSON")
    ids = set()
    for task in data["tasks"]:
        if (not isinstance(task, dict) or type(task.get("id")) is not int
                or not 1 <= task["id"] < data["next_id"] or task["id"] in ids
                or not isinstance(task.get("title"), str) or not 1 <= len(task["title"].strip()) <= 120
                or type(task.get("done")) is not bool):
            raise ValueError("Некоректний запис завдання")
        ids.add(task["id"])
    return data


def save(path, data):
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def add_task(data, title):
    title = title.strip()
    if not 1 <= len(title) <= 120:
        raise ValueError("Назва має містити від 1 до 120 символів")
    task = {"id": data["next_id"], "title": title, "done": False}
    data["tasks"].append(task)
    data["next_id"] += 1
    return task


def format_tasks(data):
    if not data["tasks"]:
        return "Список порожній."
    return "\n".join(f"{t['id']}. [{'x' if t['done'] else ' '}] {t['title']}" for t in data["tasks"])


def find_task(data, task_id):
    for task in data["tasks"]:
        if task["id"] == task_id:
            return task
    raise ValueError(f"Завдання з ID {task_id} не знайдено")


def complete_task(data, task_id):
    find_task(data, task_id)["done"] = True


def delete_task(data, task_id):
    data["tasks"].remove(find_task(data, task_id))


def main(argv=None):
    parser = argparse.ArgumentParser(description="StudyTasks — менеджер завдань")
    parser.add_argument("--file", type=Path, default=Path("tasks.json"), help="JSON-файл даних")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="Додати завдання")
    add.add_argument("title")
    commands.add_parser("list", help="Переглянути список")
    for name in ("complete", "delete"):
        sub = commands.add_parser(name, help="Змінити статус" if name == "complete" else "Видалити завдання")
        sub.add_argument("id", type=int)
    args = parser.parse_args(argv)
    try:
        data = load(args.file)
        if args.command == "add":
            task = add_task(data, args.title)
            save(args.file, data)
            print(f"Додано завдання з ID {task['id']}.")
        elif args.command == "list":
            print(format_tasks(data))
        elif args.command == "complete":
            complete_task(data, args.id)
            save(args.file, data)
            print(f"Завдання {args.id} виконано.")
        elif args.command == "delete":
            delete_task(data, args.id)
            save(args.file, data)
            print(f"Завдання {args.id} видалено.")
    except (OSError, ValueError) as error:
        print(f"Помилка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
