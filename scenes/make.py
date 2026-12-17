#!/usr/bin/env python3
"""かんたん作成（7474/SRC の SRC#Studio。docs/tools/quick-create.md）の場面のカタログ（index.json）と
マップ（maps/*.map）を、場面ごとのディレクトリ（scenes/items/<id>/）から集約して作る。

場面を足す・直すときは scenes/items/<id>/scene.json と scenes/items/<id>/map.map を編集し
（マップは SRC#Studio のマップ作成ツールでそのまま描いて保存できる）、
並び順を変えるときは scenes/order.json を編集してから:
    python3 scenes/make.py
を実行する。
"""
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS_DIR = os.path.join(HERE, 'items')
MAPS_DIR = os.path.join(HERE, 'maps')
ORDER_PATH = os.path.join(HERE, 'order.json')
INDEX_PATH = os.path.join(HERE, 'index.json')


def load_order():
    if os.path.isfile(ORDER_PATH):
        with open(ORDER_PATH, encoding='utf-8') as f:
            return list(json.load(f).get('order', []))
    return []


def collect_item_ids():
    existing = sorted(
        d for d in os.listdir(ITEMS_DIR)
        if os.path.isdir(os.path.join(ITEMS_DIR, d))
        and os.path.isfile(os.path.join(ITEMS_DIR, d, 'scene.json'))
    )
    order = load_order()
    ordered = [sid for sid in order if sid in existing]
    rest = [sid for sid in existing if sid not in set(ordered)]
    return ordered + rest


def main():
    os.makedirs(MAPS_DIR, exist_ok=True)
    item_ids = collect_item_ids()
    scenes = []
    expected_maps = set()

    for sid in item_ids:
        item_dir = os.path.join(ITEMS_DIR, sid)
        scene_path = os.path.join(item_dir, 'scene.json')
        map_src = os.path.join(item_dir, 'map.map')
        with open(scene_path, encoding='utf-8') as f:
            scene = json.load(f)
        if scene.get('id') != sid:
            raise ValueError(f'{scene_path}: id ({scene.get("id")}) がフォルダ名 ({sid}) と一致しません')
        if not os.path.isfile(map_src):
            raise FileNotFoundError(f'{map_src} がありません')

        map_name = f'{sid}.map'
        map_dst = os.path.join(MAPS_DIR, map_name)
        shutil.copyfile(map_src, map_dst)
        expected_maps.add(map_name)

        entry = dict(scene)
        entry['map'] = f'maps/{map_name}'
        scenes.append(entry)

    # 削除された場面の古いマップを掃除
    for f in os.listdir(MAPS_DIR):
        if f.endswith('.map') and f not in expected_maps:
            os.remove(os.path.join(MAPS_DIR, f))

    with open(INDEX_PATH, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'format': 1, 'scenes': scenes}, f, ensure_ascii=False, indent=2)
        f.write('\n')

    print(f'{len(scenes)} 件の場面を集約しました（scenes/index.json・scenes/maps/）')


if __name__ == '__main__':
    main()
