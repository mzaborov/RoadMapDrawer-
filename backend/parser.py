"""
Парсер Excel (.xls) → JSON для RoadMap визуализации.

Извлекает 3-уровневую иерархию из BCM-записей:
  Тема (level=1) → Группа (прямой BCM-родитель листов) → Capability (листовой BCM)
"""

from __future__ import annotations

import json
import sys
import os
from typing import Optional

import xlrd


# Маппинг колонок бюджетов → кварталы
BUDGET_QUARTER_MAP = {
    "B_26.3": "Q3.26",
    "B_26.4": "Q4.26",
    "B_27.1": "Q1.27",
    "B_27.2": "Q2.27",
}

# Маппинг эмодзи сигналов → строковые значения цветов
SIGNAL_MAP = {
    "🟢": "green",
    "✅": "green",
    "🟡": "yellow",
    "🔴": "red",
    "❌": "red",
}

BCM_TASK_TYPE = "Бизнес-возможность BCM"


def read_excel(file_path: str) -> tuple:
    """Чтение .xls файла: заголовки + все строки как список словарей."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Файл не найден: {file_path}")

    wb = xlrd.open_workbook(file_path)
    ws = wb.sheet_by_index(0)

    headers = [str(ws.cell_value(0, c)).strip() for c in range(ws.ncols)]

    rows = []
    for r in range(1, ws.nrows):
        row = {}
        for c, header in enumerate(headers):
            row[header] = ws.cell_value(r, c)
        rows.append(row)

    return headers, rows


def extract_bcm_rows(rows: list[dict]) -> list[dict]:
    """Фильтрация: только записи с Тип задачи = 'Бизнес-возможность BCM'.
    Извлечение полей: code, name, status, signal, level, task_type.
    """
    bcm_rows = []
    for row in rows:
        task_type = str(row.get("Тип задачи", "")).strip()
        if task_type != BCM_TASK_TYPE:
            continue

        level_raw = str(row.get("level", "0")).strip()
        try:
            level = int(level_raw)
        except ValueError:
            continue

        signal_raw = str(row.get("Сигнал", "")).strip()
        signal = SIGNAL_MAP.get(signal_raw, "default")

        bcm_rows.append({
            "code": str(row.get("Код", "")).strip(),
            "name": str(row.get("Тема", "")).strip(),
            "status": str(row.get("Статус", "")).strip(),
            "signal": signal,
            "level": level,
            "children": [],
            "parent": None,
            "role": None,
            "quarters": [],
            "_raw": row,
        })

    return bcm_rows


def build_tree(bcm_rows: list[dict]) -> list[dict]:
    """Построение дерева стеком (depth-first).
    Для строки с level=N родитель — последняя BCM-строка с level=N-1.
    Возвращает корни (level=1).
    """
    stack = {}
    roots = []

    for item in bcm_rows:
        # Очищаем стек от записей с level >= текущего, чтобы не привязать
        # к родителю из предыдущей ветки при переходе между ветками
        for lvl in [k for k in stack if k >= item["level"]]:
            del stack[lvl]

        stack[item["level"]] = item

        if item["level"] == 1:
            roots.append(item)
        elif item["level"] > 1:
            parent_level = item["level"] - 1
            parent = stack.get(parent_level)
            if parent:
                parent["children"].append(item)
                item["parent"] = parent

    return roots


def assign_roles(bcm_rows: list[dict]) -> None:
    """Определение ролей:
    - Тема: level=1
    - Capability: листовой BCM (нет BCM-потомков)
    - Группа: прямой BCM-родитель хотя бы одного листового BCM
    """
    # Сначала определяем листья
    for item in bcm_rows:
        if len(item["children"]) == 0:
            item["role"] = "capability"

    # Прямые родители листьев = группы
    for item in bcm_rows:
        if item["role"] == "capability" and item["parent"]:
            item["parent"]["role"] = "group"

    # level=1 всегда тема
    for item in bcm_rows:
        if item["level"] == 1:
            item["role"] = "theme"


def find_theme(item: dict) -> Optional[dict]:
    """Восхождение по дереву до ближайшего предка с level=1 (Тема)."""
    current = item
    while current:
        if current["level"] == 1:
            return current
        current = current["parent"]
    return None


def determine_quarters(item: dict) -> list[str]:
    """Определение кварталов по колонкам бюджетов.
    Fallback: если бюджетов нет — квартал 'Не определён'.
    """
    raw = item["_raw"]
    quarters = []

    for col, quarter in BUDGET_QUARTER_MAP.items():
        val = raw.get(col, 0)
        try:
            if float(val) > 0:
                quarters.append(quarter)
        except (ValueError, TypeError):
            continue

    if not quarters:
        quarters.append("Не определён")

    return quarters


def build_json(bcm_rows: list[dict]) -> dict:
    """Сборка 3-уровневой структуры JSON: themes → groups → capabilities."""
    # Собираем все кварталы
    all_quarters = sorted(set(BUDGET_QUARTER_MAP.values()))
    all_quarters.append("Не определён")

    # Собираем темы (level=1)
    themes = [item for item in bcm_rows if item["role"] == "theme"]

    # Собираем группы и их capabilities
    groups_map = {}  # code группы → данные группы
    group_theme_map = {}  # code группы → code темы

    for item in bcm_rows:
        if item["role"] == "group":
            groups_map[item["code"]] = item
            theme = find_theme(item)
            if theme:
                group_theme_map[item["code"]] = theme["code"]

    # Собираем capabilities и привязываем к группам
    group_capabilities = {}  # code группы → список capabilities

    for item in bcm_rows:
        if item["role"] == "capability":
            item["quarters"] = determine_quarters(item)
            parent = item["parent"]
            if parent and parent["role"] == "group":
                group_code = parent["code"]
            else:
                # Ищем ближайшего предка-группу
                current = item["parent"]
                group_code = None
                while current:
                    if current["role"] == "group":
                        group_code = current["code"]
                        break
                    current = current["parent"]

            if group_code:
                group_capabilities.setdefault(group_code, []).append(item)

    # Обработка дуализма Тема-Группа:
    # если тема (level=1) одновременно является группой (имеет прямые листовые потомки),
    # создаём self-group
    for theme in themes:
        has_direct_leaf_children = any(
            child["role"] == "capability" for child in theme["children"]
        )
        if has_direct_leaf_children:
            # Тема выступает и как группа — создаём self-group
            if theme["code"] not in groups_map:
                groups_map[theme["code"]] = theme
                group_theme_map[theme["code"]] = theme["code"]
            # Привязываем прямые листовые потомки
            for child in theme["children"]:
                if child["role"] == "capability":
                    child["quarters"] = determine_quarters(child)
                    group_capabilities.setdefault(theme["code"], []).append(child)

    # Формируем JSON
    result = {
        "quarters": all_quarters,
        "themes": [],
    }

    for theme in themes:
        theme_data = {
            "code": theme["code"],
            "name": theme["name"],
            "signal": theme["signal"],
            "groups": [],
        }

        # Находим группы этой темы
        theme_group_codes = [
            code for code, t_code in group_theme_map.items()
            if t_code == theme["code"]
        ]

        for g_code in theme_group_codes:
            group = groups_map[g_code]
            caps = group_capabilities.get(g_code, [])

            group_data = {
                "code": group["code"],
                "name": group["name"],
                "signal": group["signal"],
                "capabilities": [
                    {
                        "code": cap["code"],
                        "name": cap["name"],
                        "status": cap["status"],
                        "signal": cap["signal"],
                        "quarters": cap["quarters"],
                    }
                    for cap in caps
                ],
            }
            theme_data["groups"].append(group_data)

        result["themes"].append(theme_data)

    return result


def main():
    if len(sys.argv) < 2:
        print("Использование: python parser.py <путь_к_файлу.xls> [путь_к_выходу.json]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
        os.path.dirname(__file__), "output", "roadmap.json"
    )

    print(f"Чтение файла: {input_path}")
    headers, rows = read_excel(input_path)
    print(f"  Всего строк: {len(rows)}, колонок: {len(headers)}")

    print("Фильтрация BCM-записей...")
    bcm_rows = extract_bcm_rows(rows)
    print(f"  BCM-записей: {len(bcm_rows)}")

    print("Построение дерева...")
    roots = build_tree(bcm_rows)
    print(f"  Корней (тем): {len(roots)}")

    print("Определение ролей...")
    assign_roles(bcm_rows)

    themes_count = sum(1 for r in bcm_rows if r["role"] == "theme")
    groups_count = sum(1 for r in bcm_rows if r["role"] == "group")
    caps_count = sum(1 for r in bcm_rows if r["role"] == "capability")
    print(f"  Тем: {themes_count}, Групп: {groups_count}, Capabilities: {caps_count}")

    print("Сборка JSON...")
    result = build_json(bcm_rows)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"Готово! Записано в: {output_path}")

    # Статистика
    total_caps = sum(
        len(g["capabilities"])
        for t in result["themes"]
        for g in t["groups"]
    )
    total_groups = sum(len(t["groups"]) for t in result["themes"])
    print(f"  Тем: {len(result['themes'])}, Групп: {total_groups}, Capabilities в JSON: {total_caps}")


if __name__ == "__main__":
    main()
