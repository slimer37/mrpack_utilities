import json
import re
import requests
import zipfile
import os

from enum import StrEnum, auto
from tempfile import TemporaryDirectory
from dataclasses import dataclass

index_file = 'modrinth.index.json'

class Compatibility(StrEnum):
    Required = auto()
    Optional = auto()
    Unsupported = auto()
    Unknown = auto()

@dataclass
class ModInfo:
    sorting_key: str
    title: str
    server: Compatibility
    client: Compatibility
    url: str
    description: str
    error: bool = False


def extract_mrpack_mod_ids(mrpack_file: str | os.PathLike[str]) -> list[str]:
    mod_id_list: list[str] = []

    with TemporaryDirectory() as temp_dir:

        with zipfile.ZipFile(mrpack_file) as archive:
            archive.extract(index_file, temp_dir)

        with open(os.path.join(temp_dir, index_file)) as f:
            data = json.load(f)

            for mod_file in data['files']:
                path: str = mod_file['downloads'][0]
                match = re.search(
                    r'https://cdn\.modrinth\.com/data/(\w+)/.*', path, flags=re.IGNORECASE)
                if match:
                    mod_id = match.group(1)
                    mod_id_list.append(mod_id)

    return mod_id_list


def get_bulk_mod_info(mod_id_list: list[str]) -> list[ModInfo]:
    uri = f'https://api.modrinth.com/v2/projects?ids={json.dumps(mod_id_list)}'
    response = requests.get(uri).json()

    mod_infos: list[ModInfo] = []

    for mod_data in response:
        title: str = mod_data['title']
        sorting_key = title.lstrip('[({')
        url = f'https://modrinth.com/mod/{mod_data['slug']}'

        mod_infos.append(ModInfo(
            sorting_key=sorting_key,
            title=title,
            server=Compatibility[mod_data['server_side']],
            client=Compatibility[mod_data['client_side']],
            url=url,
            description=mod_data['description']
        ))

    mod_infos.sort(key=lambda mod: mod.sorting_key)

    return mod_infos


def extract_mrpack_mods(mrpack_file: str | os.PathLike[str]) -> list[ModInfo]:
    mod_id_list = extract_mrpack_mod_ids(mrpack_file)

    mod_infos = get_bulk_mod_info(mod_id_list)

    return mod_infos
